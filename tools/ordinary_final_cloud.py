"""Operator-authorized one-instance execution of the sealed ordinary final run.

No runtime source modification, model acquisition outside the transfer allowlist,
second instance, or full-run retry. Provider diagnostics are allowlisted.

Every launch is a loop launch (IV.3): it needs a launch plan (LAUNCH, set by the bound
wrapper) naming the ledger, the purpose and the measured forecast basis. Before the launch
request the budget guard decides, and the instance name (always `shimmer-loop-`) and its
deadline are written to the ledger; launch and termination lines follow. The instance type
is chosen by the IV.3 type rule from the sealed candidates at the live price, and every cap,
rate cap and reserve is read from the sealed manifest. A sealed run (Annex B) prints counts
and timings only, never touches persistent cloud storage, and writes nothing in the
repository except ledger lines.
"""
import base64
from datetime import datetime, timezone
import inspect
import json
import math
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tarfile
import time

from ordinary_final_run import read, write, sha, require
import ordinary_final_run as runner
from cloud_run_common import InvalidPreparation, credential_locations, no_window
from lambda_experiment_provider import LambdaExperiment
from run_remote_experiment import poll_state, termination
import loop_budget_guard as guard

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/fix/ordinary_final_cloud_run'
REMOTE='/home/ubuntu/shimmer-ordinary-final'
MANIFEST='dcc3aa913b2e59ca2831bc92009b9f888ca0a23e617f4a8d02acb0761876f223'
SEAL='93d2c5b2fe371f19143abe536569fe7bf15bcf9307b3136826b6440e028a4916'
PREPARATION='776d8c131279c88798e4a27d6099c98e8d5d7643'
INSTANCE_NAME='shimmer-loop-ordinary-final-776d8c1'
# The launch plan (dict), set by the bound wrapper; execute() refuses without one.
LAUNCH=None
BATCH_ARMS=('B3','B1')


def stop_command(remote):
    """What stop_workload runs: the runner, then any process whose command line runs from the
    remote project (an arm L menu's bash and its Python children run there; the runner itself,
    and everything the other arms start, does not)."""
    return ("pkill -TERM -f '"+remote+"/[o]rdinary_final_run.py' || true; "
            "pkill -TERM -f '"+remote+"/[p]roject/' || true")


def single_bundle_arm(m,plan):
    """Arm L (D-S13 item 6d) runs as one bundle in its own session, never as a batch entry."""
    return runner.arm_of(m)!='L' or not plan['batch']


BUDGET_KEYS=('soft_budget_usd','hard_ceiling_usd','instance_candidates','a10_reference_rate',
             'workload_stop_reserve_seconds','termination_reserve_seconds')


def save(name,value):write(BASE/name,value)


def utc(epoch):
    return datetime.fromtimestamp(float(epoch),timezone.utc).isoformat()


def launch_plan():
    """The launch plan every loop launch needs, validated; a one-line refusal without it."""
    plan=LAUNCH
    require(isinstance(plan,dict) and plan.get('ledger') and isinstance(plan.get('purpose'),str)
            and plan.get('forecast_minutes') is not None and plan.get('storage_forecast_usd') is not None
            and type(plan.get('forecast_includes_upload')) is bool,
            'Loop launch plan required: ledger, purpose, forecast minutes, storage forecast, upload in forecast')
    # The purpose is a short identifier, refused here, before any provider call, rather than
    # at the intent line after the temporary key is registered.
    guard.require_purpose(plan['purpose'])
    value=dict(read_ledgers=[],r_inputs=None,test_manifest=None,frozen_tag=None,batch=None,batch_form='paired',report={},
               poll_seconds=guard.POLL_LIMIT_SECONDS,reaped=None,bundle_folder=None,upload_reason=None)
    value.update(plan)
    return value


FROZEN_TAG=re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,99}')


def frozen_commit(tag):
    """The commit a frozen tag names, from git at the repository root.

    Only a tag resolves: refs/tags/<name>, annotated or lightweight, peeled to its commit.
    A branch, a commit id, HEAD or any other revision expression is refused, so a sealed
    run is never admitted on a revision that can move or that names no frozen tag."""
    import subprocess as process
    require(isinstance(tag,str) and FROZEN_TAG.fullmatch(tag) is not None and '..' not in tag
            and not tag.endswith(('.','.lock')),'Frozen tag not found')
    result=process.run(['git','rev-parse','--verify','--quiet','refs/tags/'+tag+'^{commit}'],cwd=ROOT,
                       capture_output=True,timeout=30,creationflags=no_window())
    require(result.returncode==0,'Frozen tag not found')
    return result.stdout.decode().strip()


def case_documents(archive):
    """The bundled context documents by id, loaded by the bound pipeline's own corpus rules."""
    with tarfile.open(archive) as tar:
        members={m.name[len('input/context/'):]:tar.extractfile(m).read() for m in tar.getmembers()
                 if m.isfile() and m.name.startswith('input/context/')}
        source=tar.extractfile('scripts/pipeline.py').read()
    return runner.case_corpus_documents(members,source)


def admit(m,seal,plan,base):
    """Declared, sealed and valid, or refused: the workload, the case manifest and (sealed runs
    only) the test manifest, the bundle hash and the frozen tag's commit."""
    workload=runner.admit_workload(m,seal,base)
    if m['multi_round']:
        runner.validate_live_case_manifest(read(base/runner.CASE_MANIFEST),case_documents(base/'project.tar.gz'))
    if workload['exposure']=='sealed':
        require(plan['test_manifest'] and plan['frozen_tag'],'A sealed run needs the test manifest and the frozen tag')
        require(sha(plan['test_manifest'])==seal['test_manifest_sha256'],'Test manifest differs from the seal')
        test=read(plan['test_manifest'])
        require(test.get('archive_sha256')==seal['test_archive_sha256']==m['test_archive_sha256'],'Bundle hash differs from the seal')
        require(frozen_commit(plan['frozen_tag'])==m['source_commit']==test.get('code_commit'),
                'Code commit differs from the frozen tag')
        require(not Path(base).resolve().is_relative_to(Path(ROOT).resolve()),'A sealed run folder must sit outside the repository')
    else:
        require(plan['test_manifest'] is None,'An exposed run takes no test manifest')
    return workload


def consumed(bundle):
    """A bundle launched once, in place (LAUNCH_INTENT.json) or in a run folder (RUN_FOLDER.json)."""
    return (Path(bundle)/'LAUNCH_INTENT.json').exists() or (Path(bundle)/'RUN_FOLDER.json').exists()


BATCH_FORMS=('paired','b3_only')


def batch_schedule(entries,form='paired',sealed=False):
    """B3 and B1 on the same items, item by item: (i1,B3),(i1,B1),(i2,B3),(i2,B1)... so a stop
    at any point leaves every finished item paired except, at most, the one in progress.

    The `b3_only` form (S5 item 0.4, DS5-2) carries exposed development bundles that have no
    B1 arm (regression bundles, multi-round cases, the development suite): every entry is B3,
    each item once, run in the order given, paired with nothing. It is refused for a sealed run,
    whose comparison needs both arms."""
    require(form in BATCH_FORMS,'Unknown batch form')
    require(isinstance(entries,list) and entries,'Batch entries required')
    items=[]
    for e in entries:
        require(isinstance(e,dict) and set(e)=={'item','arm','bundle'} and e['arm'] in BATCH_ARMS
                and isinstance(e['item'],str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',e['item']),
                'Batch entry needs item, arm (B3 or B1) and bundle')
        if e['item'] not in items:items.append(e['item'])
    if form=='b3_only':
        require(not sealed,'A B3-only batch is for exposed bundles only')
        require(all(e['arm']=='B3' for e in entries),'A B3-only batch carries B3 entries only')
        require(len(items)==len(entries),'Every B3-only batch item runs once')
        require(len({str(Path(e['bundle']).resolve()) for e in entries})==len(entries),'Each batch entry has its own bundle')
        return [dict(e,index=k,paired_with=None) for k,e in enumerate(entries)]
    schedule=[e for item in items for arm in BATCH_ARMS for e in entries if e['item']==item and e['arm']==arm]
    require(len(schedule)==len(entries)==len(BATCH_ARMS)*len(items),'Every batch item runs B3 and B1 exactly once')
    require(len({str(Path(e['bundle']).resolve()) for e in entries})==len(entries),'Each batch entry has its own bundle')
    return [dict(e,index=k,paired_with=k+1 if e['arm']==BATCH_ARMS[0] else k-1) for k,e in enumerate(schedule)]


def batch_entries(plan,m,assets,sealed=False):
    """Each batch bundle verified locally as the session bundle is, sharing one environment
    and one sealed budget; [] without a batch. Each entry's plan arm must equal the arm its
    bundle was sealed with (S5 R19 (i)); the instance's runner checks it again."""
    if not plan['batch']:return []
    schedule=batch_schedule(plan['batch'],plan['batch_form'],sealed)
    require(Path(schedule[0]['bundle']).resolve()==Path(BASE).resolve(),'The first batch entry is the session bundle')
    for e in schedule:
        b=Path(e['bundle']).resolve()
        em=read(b/'execution_manifest.json');es=read(b/'seal.json')
        # D-675 condition 2: a seal request's launch record is never a batch entry.
        require(em.get('kind') not in RECORD_KINDS,'A seal request launch record is not a sealed bundle: refused as a batch entry')
        require(es['execution_manifest_sha256']==sha(b/'execution_manifest.json'),'Batch manifest seal mismatch')
        require(read(b/'AUTHORIZED_LOCAL_REVERIFICATION.json')['passed'],'Batch local reverification missing')
        for name,digest in em['support_files'].items():require(sha(b/name)==digest,'Batch support source changed')
        stored=runner.project_held(b,em['source_archive_sha256'])
        require(em['assets_archive']['sha256']==assets['sha256'] and em['image']==m['image']
                and em['support_files'].get('install.lock')==m['support_files'].get('install.lock')
                and em['local_control_hashes']==m['local_control_hashes'],'Batch bundles share one environment')
        require(all(em[k]==m[k] for k in BUDGET_KEYS),'Batch bundles share the session sealed budget')
        require(em['max_runs']==1 and em['model_mode']=='final','Ordinary final run only')
        admit(em,es,plan,b)
        require(em.get('arm')==e['arm'],'Batch arm differs from the sealed arm')
        # Every entry, the session bundle among them: launched once in place (LAUNCH_INTENT.json)
        # or in a run folder with --output-dir (RUN_FOLDER.json) is consumed either way.
        require(not consumed(b),'Batch bundle already consumed')
        e.update(base=b,manifest=em,seal=es,manifest_sha256=sha(b/'execution_manifest.json'),seal_sha256=sha(b/'seal.json'),stored=stored,
                 runner=em.get('runner','ordinary_final_run.py'),
                 folder=Path(BASE)/'batch'/('%02d_%s_%s'%(e['index'],e['item'],e['arm'])))
        require(e['runner'] in em['support_files'],'Batch runner is not a sealed support file')
    return schedule


# The session's shared environment, kept in place between batch entries: the model cache, the pinned wheels and
# venv, the asset archive and, for a sealed auxiliary environment (#217, D-630), venv_aux and its wheels, which
# every entry of a vLLM-routed batch runs its server from.
PARKED_KEEP=('hf_cache','wheels','venv','assets.tar','venv_aux','wheels_aux')


def park_command(remote,index):
    """Move one finished batch entry aside on the instance, keeping only the shared environment."""
    target=remote.rstrip('/')+'-batch/'+str(index)
    return ('cd '+shlex.quote(remote)+' && mkdir -p '+shlex.quote(target)+' && for f in *; do case "$f" in '
            +'|'.join(PARKED_KEEP)+') ;; *) mv -- "$f" '+shlex.quote(target+'/')+' ;; esac; done && mkdir project')


# Past the soft budget the controller issues no new remote work except stopping the workload
# and collecting evidence: the session's own collection and, since S5 R18, a batch entry's
# collection into its own run folder (its pack and hash; the download is a transfer, which the
# soft budget never refused), so an entry finishing past the soft budget keeps its own evidence.
SOFT_BUDGET_EXEMPT=frozenset({'stop_workload','pack_evidence','evidence_hash','final_gpu_state',
                              'batch_pack_evidence','batch_evidence_hash',
                              # v105:A1 rank 2: the pack and the hash as one step.
                              'evidence_pack_hash','batch_evidence_pack_hash'})


# v105:A1, SPEED_PLAN_V1 rank 2: less controller time between entries, off unless the sealed manifest
# carries speed.controller_overlap (the sealer writes it from config/speed_switches.json). On, the next
# batch entry's sealed files are sent into its stage folder while the current workload runs (its upload
# is a transfer started right after the workload's detached start, before its first poll); the entry is
# then parked, placed, checked and extracted in one remote step (batch_place), and the evidence packed
# and hashed in one (evidence_pack_hash) before its download. An entry whose upload failed, or whose
# project archive is held in the store, takes the steps it took before. Off, every phase is as before.
def controller_overlap(manifest):
    return bool((manifest.get('speed') or {}).get('controller_overlap'))


def stage_dir(remote,index):
    """Batch entry `index`'s stage folder: a sibling of the run root, never inside it."""
    return remote.rstrip('/')+'-stage/'+str(index)


def place_command(remote,index,source_sha256):
    """Entry `index` in one remote step: park entry index-1, move the staged files into the run root,
    check the project archive against its sealed digest and extract it."""
    return (park_command(remote,index-1)+' && mv -- '+shlex.quote(stage_dir(remote,index))+'/* '
            +shlex.quote(remote.rstrip('/')+'/')+' && cd '+shlex.quote(remote)+" && printf '%s\\n' "
            +shlex.quote(source_sha256+'  project.tar.gz')+' | sha256sum -c - && tar -xzf project.tar.gz -C project')


def packed_digest(stdout):
    """The digest sha256sum printed last for the collected archive in a pack-and-hash step's output."""
    lines=[x.split() for x in stdout.decode('utf8',errors='replace').splitlines()]
    found=[x[0] for x in lines if len(x)==2 and x[1].endswith('/collected_evidence.tar.gz')]
    require(found,'No evidence digest in the pack-and-hash output')
    return found[-1]


def soft_budget_exempt(label):
    return label in SOFT_BUDGET_EXEMPT


# D-S84: salvage, then stop. When a trigger fires the reaper (tools/loop/instance_reaper.py, no
# Claude involved) writes a request for every running loop instance; the controller polls it.
# The phase in hand (the workload's item) is given SALVAGE_ITEM_SECONDS from the moment the
# request is first seen, no new phase starts, and the stop and collection phases (the ones the
# soft budget exempts) run as at any stop: the workload stopped, its evidence packed, hashed and
# copied to the run folder, the instance terminated and verified gone, the ledger closed. Then
# the controller answers with a done file the reaper reads for its report.
def salvage_requested(name):
    return guard.instance_reaper.salvage_request(name)


def salvage_pending(seen,name):
    """D-619: a salvage request already seen, or one on the folder now (read only, so an exempt final
    collection phase, which salvage_stop never reads for, still sees it); no record is changed."""
    return seen.get('epoch') is not None or salvage_requested(name) is not None


def salvage_stop(label,name,seen,now,starting):
    """True when phase `label` must stop for the reaper's salvage request: at once for a phase
    about to start, after SALVAGE_ITEM_SECONDS for a phase in hand. Records when the request was
    first seen in `seen`."""
    if soft_budget_exempt(label):return False
    if seen.get('epoch') is None:
        request=salvage_requested(name)
        if request is None:return False
        seen.update(epoch=now,request=request,phase=label)
    return starting or now-seen['epoch']>=guard.instance_reaper.SALVAGE_ITEM_SECONDS


def salvage_record(base,batch,seen,request,iid,start,rate):
    """The controller's answer to a salvage request (D-S84 item 2), read from its run folder."""
    base=Path(base)
    folders=[(e,Path(e['folder'])) for e in batch]
    packs=[p for p in [base/'collected_evidence.tar.gz',*[f/'collected_evidence.tar.gz' for _,f in folders]] if p.exists()]
    if batch:
        name=lambda e:'entry %d (item %s, arm %s)'%(e['index'],e['item'],e['arm'])
        finished=[name(e) for e,f in folders if (f/'collection_integrity.json').exists()]
        unfinished=[name(e) for e,f in folders if not (f/'collection_integrity.json').exists()]
    else:
        ended=(base/'workload_return.json').exists()
        finished,unfinished=(['workload'],[]) if ended else ([],['workload'])
    verified=base/'TERMINATION_VERIFIED.json'
    minutes=cost=None
    if iid and verified.exists():
        minutes=max(0,math.ceil((termination_epoch(verified)-start)/60));cost=round(rate*minutes/60,4)
    return dict(answered_epoch=time.time(),episode=(request or {}).get('episode'),run_folder=base.resolve().as_posix(),
                evidence=[p.resolve().as_posix() for p in packs],finished=finished,unfinished=unfinished,
                stopped_by=seen.get('phase'),request_seen_epoch=seen.get('epoch'),instance_id=iid,
                terminated=verified.exists(),actual_minutes=minutes,actual_cost=cost)


CREDENTIAL_REFUSAL='No provider credential file found; set SHIMMER_CONFIG_PATH to the operator credential file'


def credential_path():
    """The provider credential file, resolved at the moment of use and never at import.

    It is the repository's one resolver, agent_wrapper.resolve_config_path(): first
    $SHIMMER_CONFIG_PATH, then the sibling ../api_keys/config.py, then the repo-root
    .env_path pointer. No path is written in this file and nothing is read here; the
    file is only located. With none found the caller is refused in one line that
    names SHIMMER_CONFIG_PATH."""
    scripts=str(Path(__file__).resolve().parents[1]/'scripts')
    if scripts not in sys.path:sys.path.append(scripts)
    import agent_wrapper
    path=agent_wrapper.resolve_config_path()
    require(path is not None,CREDENTIAL_REFUSAL)
    return Path(path)


# A remote phase runs detached from any one connection. Run v3 (2026-09-18) lost a
# phase whose remote work had finished because the single connection carrying it
# stopped delivering and the client never noticed; the workload phase has the same
# shape with the remaining budget as its deadline. So every phase's work now runs
# under setsid/nohup on the instance, writing its output and exit code to files in
# this directory, and completion is polled over fresh short connections until the
# phase's own deadline. An unreachable poll is recorded and retried; it is never a
# phase result. Remote liveness and connection health are two separate facts.
FIRST_POLL=2
POLL_INTERVAL=10
PROGRESS_MARKER='---PROGRESS---'


def phases_dir(remote):
    """The phase bookkeeping directory: a SIBLING of the remote root, never inside it.

    The controller's own fresh_directory phase requires the remote root to be absent.
    Run v4 (2026-09-18) failed at that phase because the launcher created the root
    two seconds earlier by keeping the phase files under it."""
    return remote.rstrip('/')+'-phases'


def detached_launch_command(remote,label,command):
    """One short remote command: store `command` as a script, start it detached, print its pid.

    Two guards close the launch race in which the session's hang-up reaches the child
    between fork and exec, before setsid and nohup have taken effect (seen on a real
    Linux shell one launch in four): the launching shell ignores HUP before forking,
    which the child inherits across fork and exec, and the launcher does not return
    until the detached wrapper has written its started marker. A wrapper that never
    starts fails the launch itself, at once, instead of surfacing later as DEAD."""
    base=phases_dir(remote)
    script,out,err,rc,pid,started=(base+'/'+label+ext for ext in ('.sh','.out','.err','.rc','.pid','.started'))
    encoded=base64.b64encode(command.encode('utf8')).decode('ascii')
    wrapper=('echo started > '+shlex.quote(started)+'; sh '+shlex.quote(script)+' > '+shlex.quote(out)
             +' 2> '+shlex.quote(err)+'; echo $? > '+shlex.quote(rc))
    return ('mkdir -p '+shlex.quote(base)+' && printf %s '+shlex.quote(encoded)+' | base64 -d > '+shlex.quote(script)
            +" && trap '' HUP && (setsid nohup sh -c "+shlex.quote(wrapper)+' > /dev/null 2>&1 < /dev/null & echo $! > '
            +shlex.quote(pid)+'); i=0; while [ ! -f '+shlex.quote(started)+' ] && [ $i -lt 100 ]; do sleep 0.1; i=$((i+1)); done; '
            +'test -f '+shlex.quote(started)+' && cat '+shlex.quote(pid))


# Beta item 28 (OPEN_ITEMS 181): a one-shot ssh or scp call that loses its connection is tried again, a bounded
# number of times with a growing wait, inside the phase's own deadline; QUICK_READ_ALPHA lost nine entries to one
# "Connection timed out" at batch_project_from_store_start (20 Nov 2026). Only a transport failure is retried: ssh's
# own exit 255, or scp at exit 255 or with a connect-stage message; a remote command's own non-zero exit and a call that hangs
# to its timeout are unchanged. A detached phase's start is retried with the same attempt nonce, so a start whose
# connection dropped after the remote wrapper began returns that wrapper's pid and never starts the work twice.
TRANSPORT_RETRY_WAITS=(5,15,45)
# scp's connect stage only: 'lost connection', 'Connection closed' and 'Broken pipe' are also printed when the remote
# side of a real copy fails, so they are not read as a lost connection (review of 23 Nov 2026, point 4).
CONNECTION_FAILURE=re.compile(rb'Connection (?:timed out|refused)|kex_exchange_identification|'
                              rb'Network is unreachable|No route to host|Could not resolve hostname',re.I)


class TransportFailure(RuntimeError):
    """A required one-shot transport still failing after every retry (a batch ends that entry and goes on).
    `phase_key` names the detached phase when the failed call was that phase's start."""
    phase_key=None


def transport_failed(argv,returncode,output):
    """True when a finished ssh or scp call failed for its connection, not for the remote command."""
    if returncode==0 or not argv:return False
    tool=Path(str(argv[0])).name.lower()
    if tool in ('ssh','ssh.exe'):return returncode==255
    if tool in ('scp','scp.exe'):return returncode==255 or bool(CONNECTION_FAILURE.search(output or b''))
    return False


def retry_wait(attempt,remaining=None):
    """Seconds to wait before try attempt+2 (attempt counts from 0), or None when no retry is left or it does not fit."""
    if attempt>=len(TRANSPORT_RETRY_WAITS):return None
    wait=TRANSPORT_RETRY_WAITS[attempt]
    return wait if remaining is None or wait<remaining else None


def run_with_retry(argv,timeout,required,run,sleep=time.sleep,clock=time.time,on_retry=None):
    """(result, attempts, exhausted) of `run(argv, seconds)`: a required call that failed for its connection is tried
    again after each of TRANSPORT_RETRY_WAITS while the wait fits in what is left of `timeout`; the first try gets
    the whole timeout, as before. A TimeoutExpired from `run` is raised unchanged (a hang is not retried)."""
    begin=clock();attempt=0
    while True:
        r=run(argv,timeout if attempt==0 else max(1,int(begin+timeout-clock())))
        if not (required and transport_failed(argv,r.returncode,r.stderr)):return r,attempt+1,False
        wait=retry_wait(attempt,begin+timeout-clock())
        if wait is None:return r,attempt+1,True
        if on_retry:on_retry(attempt+1,r.returncode,wait)
        sleep(wait);attempt+=1


def run_batch(batch,run_one,entry_failed,start_dead=None):
    """Run every entry in order; an entry whose transport failed after its retries (TransportFailure) is passed to
    `entry_failed(entry, exc, failed indices)` and the next entry runs; any other failure stops the batch as before.
    Two more cases stop it (review of 23 Nov 2026, points 1 and 4): a failed phase start (exc.phase_key) unless
    `start_dead(phase_key)` reads the phase dead on the instance (the work may still run, and the next entry's park
    would move a live workload), and a second entry in a row failing so (the instance is likely unreachable)."""
    failed=[];previous=False
    for entry in batch:
        try:run_one(entry)
        except TransportFailure as exc:
            if exc.phase_key and not (start_dead and start_dead(exc.phase_key)):raise
            if previous:raise
            failed.append(entry['index']);previous=True
            entry_failed(entry,exc,failed)
            continue
        previous=False
    return failed


def retried_launch_command(remote,label,command,nonce):
    """detached_launch_command made safe to send again: the first try writes `nonce` beside the phase files (with
    echo, so the command's one `printf %s` stays the script's, as every reader of it expects) after clearing the
    phase's started and rc markers; a later try that finds the same nonce and the started marker
    prints the running wrapper's pid instead of starting the work again."""
    base=phases_dir(remote)
    marker,started,pid,rc=(base+'/'+label+ext for ext in ('.nonce','.started','.pid','.rc'))
    return ('mkdir -p '+shlex.quote(base)+' && if [ "$(cat '+shlex.quote(marker)+' 2>/dev/null)" = '+shlex.quote(nonce)
            +' ] && [ -f '+shlex.quote(started)+' ]; then cat '+shlex.quote(pid)+'; else rm -f '+shlex.quote(started)+' '
            +shlex.quote(rc)+' && echo '+shlex.quote(nonce)+' > '+shlex.quote(marker)+' && '
            +detached_launch_command(remote,label,command)+'; fi')


def detached_poll_command(remote,label,progress=None):
    """One short remote command reporting RC=<code>, RUNNING or DEAD, then an optional progress tail.

    D-990: the exit-code file is read again after the liveness test. A wrapper that writes its
    exit code and exits between the first test and `kill -0` was read DEAD although the phase
    ended well (attempt 3's seal lost create_environment so; a tight local poll of the old command
    read DEAD for a phase that ended well in 23 of 40 trials). DEAD now means the wrapper is gone
    and no exit code was written, as the docstring of poll_outcome says."""
    base=phases_dir(remote)+'/'+label
    rc=shlex.quote(base+'.rc')
    line=('if [ -f '+rc+' ]; then printf "RC=%s\\n" "$(cat '+rc+')"; '
          'elif kill -0 "$(cat '+shlex.quote(base+'.pid')+' 2>/dev/null)" 2>/dev/null; then echo RUNNING; '
          'elif [ -f '+rc+' ]; then printf "RC=%s\\n" "$(cat '+rc+')"; else echo DEAD; fi')
    if progress:
        # The tail is informational: a progress file not yet written must not turn
        # a successful status poll into an unreachable one.
        line+='; echo '+PROGRESS_MARKER+'; tail -n 12 '+shlex.quote(progress)+' 2>/dev/null || true'
    return line


# A phase's output is read back over the ssh pipe, and an answer over about 32 KB read through a pipe
# never completed on this machine (LIVE-VIEW-A); M1 (11 November 2026) lost its run to a 5.4 MB
# image_build output that hung the collect to its deadline. So each of the phase's two files is
# read whole only up to PHASE_COLLECT_CAP_BYTES (the largest collect of every earlier launch, the
# wheel install, was 12,266 bytes); a larger one is read as its last PHASE_COLLECT_CAP_BYTES after a
# marker line naming it and its size, and the timing record lists it under output_capped.
PHASE_COLLECT_CAP_BYTES=14000
PHASE_OUTPUT_CAPPED='PHASE_OUTPUT_CAPPED'


def phase_files(remote,label):
    """The phase's two output files on the instance: its stdout and its stderr."""
    base=phases_dir(remote)+'/'+label
    return (base+'.out',base+'.err')


def phase_collect_command(remote,label):
    """Print the phase's stdout then its stderr, each at most PHASE_COLLECT_CAP_BYTES (dash-safe)."""
    parts=[]
    for f in phase_files(remote,label):
        q=shlex.quote(f)
        parts.append('s=$(stat -c %%s %s 2>/dev/null || echo 0); if [ "$s" -gt %d ]; then echo; echo "%s %s $s"; '
                     'tail -c %d %s; else cat %s; fi'%(q,PHASE_COLLECT_CAP_BYTES,PHASE_OUTPUT_CAPPED,q,
                                                      PHASE_COLLECT_CAP_BYTES,q,q))
    return '; '.join(parts)


def output_capped(stdout,files):
    """[{file, bytes}] for each of the phase's own two files (`files`, phase_files) the collect read
    only in part, at most one each; a marker naming any other path is not the collect's."""
    out,seen=[],set()
    for line in stdout.decode('utf8',errors='replace').splitlines():
        words=line.split()
        if (len(words)==3 and words[0]==PHASE_OUTPUT_CAPPED and words[1] in files and words[1] not in seen
                and words[2].isdigit()):
            seen.add(words[1])
            out.append(dict(file=words[1],bytes=int(words[2])))
    return out


# A PROVIDER-SIDE ASSET COPY, declared by the operator and off by default. The
# asset archive (13 GB, unchanged since v5) is uploaded on every run and is about
# 70 percent of billed time. With a declaration (asset_copy_declaration.json in
# the bundle: filesystem_name, mount, operator_authorized), the instance is
# launched with that filesystem attached, a probe hashes the copy under its
# hash-keyed name and compares it to the sealed manifest's digest, a MATCH is
# copied into place and the upload skipped, and every other state (MISSING,
# MISMATCH, UNREACHABLE, or a copy that fails) falls back to the upload exactly
# as it runs today. archive_integrity then hashes whatever is on the instance,
# as it always has. A MISSING copy is seeded only after that integrity phase has
# passed, under the hash-keyed name, with no-clobber, so a stale or corrupt file
# is never overwritten; a MISMATCH is recorded as suspect for the operator and
# never replaced by a run. Without a declaration none of this runs and the launch
# body and transfer argv are byte-identical to the v9 path.
ASSET_COPY_STATES=('MATCH','MISSING','MISMATCH','UNREACHABLE')


# D-S108, D-S109: the ready-to-run image (tools/image_layers.py, sealed as a support file with its
# spec). The check reads every layer file once; its deadline scales with what it reads, at the
# slowest single-stream rate measured on the mount (13.15 GB in 259 s) with a margin, never below
# 300 s. The env layer is about a quarter of the archive's size (5.70 GB of 92 wheels unpacked).
IMAGE_ENV='venv'
IMAGE_STATES=('MATCH','MISSING','MISMATCH','UNREACHABLE','UNSEALED')
IMAGE_READ_BYTES_PER_SECOND=13.15e9/259
IMAGE_BUILD_SECONDS=5400
IMAGE_MEASURE_SECONDS=5400
# #217: the auxiliary environment's phases (a vLLM measurement): the fetch of every locked wheel onto
# the instance, held to the lock's hashes, and its install into venv_aux, offline from that folder.
AUX_FETCH_SECONDS=1800
AUX_INSTALL_SECONDS=1800
AUX_REFUSAL='An auxiliary environment is an exposed measurement from its sealed lock'
# D-619 (#264, #217): a phase whose status already reads completed with exit code 0 has its output
# collect retried, up to COLLECT_ATTEMPTS times, each under the collect's own 120 s deadline; if every
# attempt hangs, the phase is recorded output_collect_timed_out with its exit code and the run goes on,
# except for a phase whose output the controller reads to decide what follows (OUTPUT_READ_PHASES),
# which stops as before (pack_evidence's output only feeds save_disk_after_evidence, which swallows every
# error, and asset_copy_use reads only its return code, so neither is listed). A phase whose exit code is
# unread or nonzero is collected once, as before. Once a salvage request is seen, no collect is retried, so
# the salvage answer stays inside SALVAGE_ANSWER_SECONDS.
COLLECT_ATTEMPTS=3
TRANSPORT_DEADLINE='Transport deadline exceeded'
OUTPUT_READ_PHASES=('evidence_hash','evidence_pack_hash','asset_copy_probe','asset_copy_seed',
                    'image_check','image_build','image_recheck','image_bind','image_release','image_measure',
                    'stop_image_phase')


def output_read(label):
    """True for a phase whose collected output the controller parses (a batch entry's prefixed label included)."""
    return any(label==name or label.endswith('_'+name) for name in OUTPUT_READ_PHASES)


def collect_completed(collect,status,label,salvaging=False):
    """D-619: (the collect's result, attempts made, timed out). Retries a hanging collect only after the
    remote work completed with exit code 0; then, if every attempt hung, an empty result marked timed out,
    unless the controller reads the phase's output. Anything else raises exactly as one collect did."""
    completed=status.get('remote_work')=='completed' and status.get('exit_code')==0
    attempts=COLLECT_ATTEMPTS if completed and not salvaging else 1
    for n in range(attempts):
        try:
            return collect(),n+1,False
        except RuntimeError as exc:
            if str(exc)!=TRANSPORT_DEADLINE or n+1<attempts:
                if str(exc)!=TRANSPORT_DEADLINE:raise
                continue
            if completed and not output_read(label):
                return subprocess.CompletedProcess(args=[label],returncode=0,stdout=b'',stderr=b''),attempts,True
            raise


def aux_env_block(manifest):
    """#217: the sealed auxiliary environment block, or None: no block, no auxiliary phase."""
    return manifest.get('aux_env') or None


def aux_env_admitted(manifest,sealed):
    """#217: an auxiliary environment only for an exposed run, from a lock the seal carries as a
    support file with the digest the manifest's block names."""
    aux=aux_env_block(manifest) or {}
    lock=aux.get('lock')
    return (not sealed and isinstance(lock,str) and lock in manifest.get('support_files',{})
            and manifest['support_files'][lock]==aux.get('lock_sha256'))


def aux_env_commands(aux,exe,remote_root):
    """#217: the auxiliary environment's three phases, each a (label, command, deadline): every
    locked wheel fetched by pip onto the instance and held to the lock's sha256 (--require-hashes,
    wheels only, no dependency pip chooses), a venv beside the run's own, and the install offline
    from that folder alone, again held to the hashes."""
    lock=shlex.quote(aux['lock'])
    return [('aux_env_fetch',exe+' -m pip --disable-pip-version-check download --no-deps --only-binary=:all: '
             '--require-hashes -d wheels_aux -r '+lock,AUX_FETCH_SECONDS),
            ('aux_env_create','/usr/bin/python3.12 -m venv venv_aux',180),
            ('aux_env_install',remote_root+'/venv_aux/bin/python -m pip --disable-pip-version-check install --no-index '
             '--no-deps --find-links wheels_aux --require-hashes -r '+lock,AUX_INSTALL_SECONDS)]


def image_check_seconds(m):
    return max(300,math.ceil(m['assets_archive']['bytes']*1.3/IMAGE_READ_BYTES_PER_SECOND*1.5))


def image_command(action,remote,mount,out=None,local_assets=False,bind=None,checked='image_check.json'):
    """One call of the sealed image tool on the instance, by the system Python in isolated mode."""
    out=out or 'image_'+action+'.json'
    argv=['/usr/bin/python3.12','-I','image_layers.py',action,'--spec','image_spec.json','--mount',mount,'--out',out]
    if action=='build':
        argv+=['--states','image_check.json','--lock','install.lock','--hub',remote+'/hf_cache/hub']
        if local_assets:argv+=['--wheels',remote+'/wheels']
    if action=='bind':
        argv+=['--states',checked,'--remote',remote,'--only',','.join(bind)]
    if action=='release':
        argv+=['--remote',remote]
    return 'cd '+shlex.quote(remote)+' && '+' '.join(shlex.quote(a) for a in argv)


def image_states(returncode,stdout,layers):
    """{layer: state} from the tool's IMAGE_LAYER lines; a layer it did not name is UNREACHABLE."""
    seen={}
    if returncode==0:
        for line in stdout.decode('utf8',errors='replace').splitlines():
            words=line.split()
            if len(words)==3 and words[0]=='IMAGE_LAYER' and words[2] in IMAGE_STATES:seen[words[1]]=words[2]
    return {name:seen.get(name,'UNREACHABLE') for name in layers['keys']}


def image_result(stdout):
    """The tool's one IMAGE_RESULT line, or None."""
    for line in reversed(stdout.decode('utf8',errors='replace').splitlines()):
        if line.startswith('IMAGE_RESULT '):
            try:return json.loads(line[len('IMAGE_RESULT '):])
            except ValueError:return None
    return None


def image_build_needed(states):
    """A layer is built only when it is MISSING; an unsealed env present is read again for its record."""
    return any(v=='MISSING' for v in states.values()) or states.get(IMAGE_ENV)=='UNSEALED'


# Open item 37: one disk reading of the run root's filesystem taken after the evidence archive
# is written (so it counts the archive), by the runner's own disk_reading carried in the packer
# and printed on one marked line; the controller saves it beside the collected evidence. A
# missing or unreadable reading is saved as unavailable with its reason and never fails a run.
DISK_AFTER_EVIDENCE='disk_after_evidence.json'
DISK_MARK='SHIMMER_DISK_READING '
DISK_AFTER_PACK=(inspect.getsource(runner.disk_reading)
                 +"print('"+DISK_MARK+"'+json.dumps(disk_reading(str(pathlib.Path('.').resolve()))))\n")


def disk_after_evidence(stdout):
    """The packer's disk reading, or why there is none; never raises."""
    try:
        marked=[x for x in bytes(stdout or b'').decode('utf8',errors='replace').splitlines() if x.startswith(DISK_MARK)]
        value=json.loads(marked[-1][len(DISK_MARK):]) if marked else None
        if isinstance(value,dict):return value
        return dict(unavailable='no disk reading in the evidence packer output')
    except Exception as exc:
        return dict(unavailable='unreadable disk reading in the evidence packer output: '+type(exc).__name__)


def save_disk_after_evidence(folder,stdout):
    try:write(Path(folder)/DISK_AFTER_EVIDENCE,disk_after_evidence(stdout))
    except Exception:pass


# D-675: a seal request's launch record (tools/seal_route.py) carries no asset archive.
LAUNCH_RECORD_KIND='seal_request_launch_record'
# D-736, D-739: a one-off asset build's launch record (tools/asset_build.py): no project, no laptop archive either.
ASSET_BUILD_KIND='asset_build_launch_record'
RECORD_KINDS=(LAUNCH_RECORD_KIND,ASSET_BUILD_KIND)
# D-739 (Seckin 15:22): an archive HELD ON THE FILESYSTEM ONLY. The laptop keeps its manifest (file list and
# SHA-256) and never the bytes; the instance takes the provider-side copy whose name is that digest, hashes it
# there against the laptop-held digest (the probe) and again after it is in place (archive_integrity), and stops on
# a mismatch or an absence: never an upload, never a seed, never a silent re-download.
HELD_ON_FILESYSTEM='filesystem'
HELD_COPY_REFUSAL='An archive held on the filesystem only is taken from the provider-side copy, checked against the laptop-held SHA-256, and the copy was not used'
HELD_NO_COPY_REFUSAL='An archive held on the filesystem only needs the declared provider-side copy in its region: no laptop archive exists'


def held_on_filesystem(manifest):
    """True when the sealed manifest declares its asset archive held on the filesystem only (D-739)."""
    return (manifest.get('assets_archive') or {}).get('held_on')==HELD_ON_FILESYSTEM


RECORD_COPY_REFUSAL='A seal request takes the asset archive from the provider-side copy only, and the copy was not used'
RECORD_NO_COPY_REFUSAL='A seal request launch record needs the declared provider-side copy in its region: no laptop archive exists'


def image_region_refusal(image,region):
    """None when the sealed image is the selected launch region's, else the refusal. Image ids on Lambda are per
    region (the sealer's region_image picks the launch region's); a sealed image of another region is refused here,
    before any provider launch call, instead of reaching the provider as an opaque transport failure."""
    sealed=image.get('region') if isinstance(image,dict) else None
    if sealed==region:return None
    return ('The sealed image is the %s region\'s, but the launch region selected is %s: image ids are per region, '
            'so the provider would refuse it; reseal for %s'%(sealed,region,region))


def bundle_seal_place(record,base):
    """Where the launched bundle was sealed (order 85, the checker's item 12): 'instance' for a seal request's launch
    record, or for a bundle a seal job sealed on the instance, which admission listed under its own name and manifest
    digest in the admission.json beside it (seal_route_driver.admit); else 'laptop'."""
    if record:
        return seal_place(record)
    base=Path(base)
    try:
        admission=json.loads((base.parent/'admission.json').read_text(encoding='utf-8'))
    except (OSError,ValueError):
        return 'laptop'
    digest=sha(base/'execution_manifest.json')
    listed=any(r.get('name')==base.name and r.get('binding')==digest and r.get('admitted') for r in admission.get('rows') or [])
    return 'instance' if listed else 'laptop'


# Item 16: the failure messages a failure record keeps: the controller's own, and the metadata boundary's, which
# names a field only (cloud_run_common.field_message), never a value.
KEPT_MESSAGES=(RuntimeError,InvalidPreparation)


def seal_place(record):
    """Where a seal job's own job was sealed: 'instance' for a seal request's launch record, else 'laptop'."""
    return 'instance' if record else 'laptop'


def payload_extract_command(manifest):
    """What a launch record unpacks from the verified assets.tar. An asset build (D-736) needs only the wheels
    (its pinned runtime): it copies assets.tar byte for byte into the new archive and never reads the models, so
    the model cache (about 18 GB of the reuse archive) is left packed; a seal request unpacks everything."""
    return 'tar -xf assets.tar wheels' if manifest.get('kind')==ASSET_BUILD_KIND else 'tar -xf assets.tar'


def transferred_support(m,no_project):
    """The files support_transfer sends to the instance: the project archive (unless held in the store or a launch
    record), the manifest, its seal, the authorization and every sealed support file; nothing else reaches it."""
    support=['project.tar.gz','execution_manifest.json','seal.json','operator_authorization.json',*m['support_files']]
    if no_project:support.remove('project.tar.gz')
    return support


def record_upload_refusal(record,used,state,held=False):
    """D-675: None when the assets may come as they do, else why not: a launch record takes the provider-side
    copy or nothing (no laptop archive exists to upload). D-739: so does a bundle whose archive is held on the
    filesystem only; its MISSING, MISMATCH, UNREACHABLE or failed copy stops the run."""
    if held and not used:
        return HELD_COPY_REFUSAL+': '+str(state)
    if record and not used:
        return RECORD_COPY_REFUSAL+': '+str(state)
    return None


def asset_copy_declaration(base, digest):
    """The operator's declaration of a provider-side asset copy for THIS bundle, or None
    without one. A declaration is tied to the archive digest it was written from
    (tools/declare_asset_copy.py); one naming another archive is refused, never reused.
    The controller only reads it; it never writes one."""
    path=Path(base)/'asset_copy_declaration.json'
    if not path.exists():return None
    d=read(path)
    require(isinstance(d,dict) and d.get('operator_authorized') is True and isinstance(d.get('filesystem_name'),str)
            and d['filesystem_name'] and isinstance(d.get('mount'),str) and d['mount'].startswith('/'),
            'Asset copy declaration incomplete')
    require(d.get('assets_sha256')==digest,'Asset copy declaration is for another bundle')
    return dict(filesystem_name=d['filesystem_name'],mount=d['mount'].rstrip('/'))


def asset_copy_path(mount,digest):
    """The copy is keyed by the sealed archive's own digest, so a bundle naming a
    different archive can never match an earlier copy."""
    return mount.rstrip('/')+'/assets-'+digest+'.tar'


def asset_copy_probe_command(mount,digest):
    """One remote command printing exactly one of ASSET_COPY_STATES. It computes the
    copy's digest on the instance and compares it to the sealed manifest's value;
    the sidecar this machine could write is never the proof."""
    path=asset_copy_path(mount,digest)
    return ('if ! [ -d '+shlex.quote(mount)+' ] || ! [ -r '+shlex.quote(mount)+' ]; then echo UNREACHABLE; '
            'elif ! [ -f '+shlex.quote(path)+' ]; then echo MISSING; '
            'elif [ "$(sha256sum '+shlex.quote(path)+' | cut -d\' \' -f1)" = '+shlex.quote(digest)+' ]; then echo MATCH; '
            'else echo MISMATCH; fi')


def asset_copy_use_command(mount,digest,remote):
    return 'cp '+shlex.quote(asset_copy_path(mount,digest))+' '+shlex.quote(remote.rstrip('/')+'/assets.tar')


def asset_copy_seed_command(mount,digest,remote):
    """Seed the copy from the archive the instance has ALREADY verified: write beside
    the final name, then move into place with no-clobber, so nothing there is
    ever overwritten by a run."""
    path=asset_copy_path(mount,digest)
    # D-S107 item 5: first name every archive the filesystem holds now, so the receipt and the
    # history record the old digest before the new archive joins it (nothing is deleted).
    listing=('for f in '+shlex.quote(mount.rstrip('/'))+'/assets-*.tar; do [ -f "$f" ] && echo "PRESENT ${f##*/}"; done; ')
    return (listing+'cp '+shlex.quote(remote.rstrip('/')+'/assets.tar')+' '+shlex.quote(path+'.partial')
            +' && mv -n '+shlex.quote(path+'.partial')+' '+shlex.quote(path)+' && test -f '+shlex.quote(path))


ASSET_COPY_HISTORY_NAME='asset_copy_history.jsonl'
# D-S107 item 1: a us-east-1 loop launch carries the asset copy declaration, or one of these reasons.
ASSET_COPY_ABSENCE='asset_copy_absent.json'
ASSET_COPY_ABSENCE_REASONS=('another region','sealed run')
# Always on for a launch; the controller checks' fixtures, which test the upload path on purpose,
# turn it off for their own run only (patched in tools/ordinary_final_controller_checks.py).
ASSET_COPY_REQUIRED=True


def seed_old_digests(stdout,new_digest):
    """The archives the filesystem held before a seed, from its PRESENT lines (D-S107 item 5)."""
    names=[l.split(' ',1)[1].strip() for l in (stdout or b'').decode('utf8','replace').splitlines() if l.startswith('PRESENT ')]
    return sorted({n[len('assets-'):-len('.tar')] for n in names if n.startswith('assets-') and n.endswith('.tar')}-{new_digest})


def record_asset_copy_history(old_digests,new_digest,launch,run_folder,now_epoch):
    """D-S107 item 5: one line per seed, beside the private ledger: the time, the old digests the
    filesystem held, the new digest and the launch that seeded it."""
    path=guard.spend_store_path().parent/ASSET_COPY_HISTORY_NAME   # D-436 item 2: the main checkout's
    path.parent.mkdir(parents=True,exist_ok=True)
    line=dict(time_utc=utc(now_epoch),old_digests=old_digests,new_digest=new_digest,launch=launch,
              run_folder=Path(run_folder).resolve().as_posix())
    with path.open('a',encoding='utf8') as handle:
        handle.write(json.dumps(line,sort_keys=True)+'\n')
    return line


def asset_copy_absence(base):
    """The reason a bundle records for launching with no asset copy declaration, or None."""
    path=Path(base)/ASSET_COPY_ABSENCE
    if not path.is_file():return None
    reason=read(path).get('reason')
    return reason if reason in ASSET_COPY_ABSENCE_REASONS else None


# D-421 (F7): in us-east-1 an upload in the forecast needs one of these reasons, each checked.
UPLOAD_REASONS=('another region','sealed run','seed of a missing digest')


def seeded_digests():
    """Every archive digest a launch has seeded onto the filesystem (asset_copy_history.jsonl)."""
    path=guard.spend_store_path().parent/ASSET_COPY_HISTORY_NAME
    if not path.is_file():return set()
    return {json.loads(l).get('new_digest') for l in path.read_text(encoding='utf8').splitlines() if l.strip()}


def probe_timed_out(exc):
    """D-421 (F7): the copy probe ran past its deadline (and only that falls back to the upload)."""
    return str(exc).startswith('Phase deadline exceeded: asset_copy_probe')


def phase_timed_out(exc,label):
    """An image phase ran past its deadline: read as no answer, recorded, the asset path taken. Any
    other refusal (the budget, a salvage request, the termination reserve) stops the run as before."""
    return str(exc)=='Phase deadline exceeded: '+label


def image_assets_needed(states,layers):
    """The asset archive is fetched unless every model and the wheels read MATCH (the env aside)."""
    return not layers or any(states.get(n)!='MATCH' for n in layers['keys'] if n!=IMAGE_ENV)


def image_released(returncode,stdout):
    """After a failed or overrun bind: true only when the tool read the mount table again and found
    nothing left mounted under the run root."""
    result=image_result(stdout) if returncode==0 else None
    return isinstance(result,dict) and result.get('left')==[]


IMAGE_STOP_TERM_SECONDS=60
IMAGE_STOP_KILL_SECONDS=15
IMAGE_STOPPED_MARKER='IMAGE_PHASE_STOPPED'


def stop_phase_command(remote,label):
    """Stop a detached phase's remote work (its process group, set up by setsid) after its deadline,
    and WAIT until no process of the group is left: TERM (the image tool then removes its own build,
    partial and bind), up to IMAGE_STOP_TERM_SECONDS, then KILL, up to IMAGE_STOP_KILL_SECONDS. It
    prints IMAGE_STOPPED_MARKER only once `kill -0` finds the group gone. No `--` before the group:
    dash (Ubuntu's /bin/sh, which runs every detached phase) rejects it ("Illegal number: -")."""
    pid=phases_dir(remote)+'/'+label+'.pid'
    gone='! kill -0 -"$g" 2>/dev/null'
    wait=lambda n:'i=0; while [ $i -lt %d ] && ! { %s; }; do sleep 1; i=$((i+1)); done; '%(n,gone)
    return ('g="$(cat '+shlex.quote(pid)+' 2>/dev/null)"; [ -n "$g" ] || exit 2; '
            'kill -TERM -"$g" 2>/dev/null; '+wait(IMAGE_STOP_TERM_SECONDS)+
            'if ! { '+gone+'; }; then kill -KILL -"$g" 2>/dev/null; '+wait(IMAGE_STOP_KILL_SECONDS)+'fi; '
            'if '+gone+'; then echo '+IMAGE_STOPPED_MARKER+'; else exit 3; fi')


def phase_stopped(returncode,stdout):
    """The stop command found the phase's process group gone (and said so)."""
    return returncode==0 and IMAGE_STOPPED_MARKER in stdout.decode('utf8',errors='replace').split()


def upload_reason_admitted(plan,copy,region,sealed,digest):
    """D-421 (F7): in us-east-1, --forecast-includes-upload is admitted only with a reason from the
    declared list, each checked, never free text: `sealed run` against the seal, `another region`
    against the selected region, `seed of a missing digest` against the declared copy and the
    filesystem's history (no launch has seeded this digest)."""
    if not plan['forecast_includes_upload'] or region!=guard.PREFERRED_REGION:return None
    reason=plan.get('upload_reason')
    require(reason in UPLOAD_REASONS,'In us-east-1 an upload in the forecast needs a reason: '+', '.join(UPLOAD_REASONS))
    checked={'sealed run':sealed,'another region':region!=guard.PREFERRED_REGION,
             'seed of a missing digest':copy is not None and digest not in seeded_digests()}[reason]
    require(checked,'The upload reason does not hold for this launch: '+reason)
    return reason


def require_asset_copy_or_reason(copy,region,base,sealed):
    """D-S107 item 1: a loop launch in us-east-1 uses the asset copy, or its bundle records why not
    (another region, a sealed run); refused otherwise, before any key, intent or instance."""
    if region!=guard.PREFERRED_REGION or copy is not None:return None
    reason=asset_copy_absence(base)
    require(reason is not None and (reason!='sealed run' or sealed),
            'A us-east-1 loop launch carries the asset copy declaration, or a recorded reason (another region, a sealed run)')
    return reason


# D-398 (open item 94, #203): the probe hashes the copy on the instance, so its deadline scales with
# the sealed archive's size. Measured: 3.1 to 4.1 minutes for 13.15 GB (L12, C1), so the slowest
# measured rate is 13.15 GB in 246 s; the deadline is that rate's time with a margin, and never
# below the 300 s every probe had before. A 22.25 GB archive gets 625 s (it needs 5.2 to 6.9 min).
ASSET_PROBE_BYTES_PER_SECOND=13.15e9/246
ASSET_PROBE_MARGIN=1.5
ASSET_PROBE_FLOOR_SECONDS=300


def asset_copy_probe_seconds(archive_bytes):
    """The asset copy probe's deadline for an archive of `archive_bytes` (D-398)."""
    require(type(archive_bytes) is int and archive_bytes>0,'The sealed asset archive names its size in bytes')
    return max(ASSET_PROBE_FLOOR_SECONDS,math.ceil(archive_bytes/ASSET_PROBE_BYTES_PER_SECOND*ASSET_PROBE_MARGIN))


def asset_copy_room(provider,filesystem_name,needed_bytes):
    """D-398, D-403: before seeding, the filesystem's free space from the provider's own inventory
    (the one read D-S50 admits: GET file-systems). With no capacity field, the documented case (D-306:
    no quota), there is room; with one capacity field in bytes, that less the bytes used must hold
    the whole archive. An unreadable inventory, an unlisted filesystem or a capacity it cannot read
    refuses the seed, never the run."""
    try:
        rows=provider.request('file-systems')['data']
    except Exception as exc:
        return dict(enough=False,reason='inventory unreadable ('+type(exc).__name__+')')
    row=next((r for r in rows if r.get('name')==filesystem_name),None)
    if row is None:
        return dict(enough=False,reason='filesystem not listed')
    capacity=[v for k,v in row.items() if 'capacity' in k and k.endswith('bytes') and type(v) in (int,float)]
    used=row.get('bytes_used')
    if not any('capacity' in k for k in row):
        # D-403: the documented case. The live read (D-306) returns no capacity field: no quota
        # (about 8 EB outside us-south-1, billed per GiB used), so the archive has room.
        return dict(enough=True,reason=None,free_bytes=None,needed_bytes=needed_bytes,basis='no capacity field: no quota (D-306)')
    if len(capacity)!=1 or type(used) is not int:
        return dict(enough=False,reason='free space not readable',fields=sorted(row))
    free=capacity[0]-used
    return dict(enough=free>=needed_bytes,free_bytes=free,needed_bytes=needed_bytes,
                reason=None if free>=needed_bytes else 'lacks room')


def asset_copy_state(returncode,stdout):
    """The probe's word, or UNREACHABLE for a probe that failed or said anything else."""
    if returncode!=0:return 'UNREACHABLE'
    words=stdout.decode('utf8',errors='replace').split()
    return words[0] if words and words[0] in ASSET_COPY_STATES else 'UNREACHABLE'


def ssh_probe_ready(transport,n,ssh):
    """One ssh-ready attempt (D-533): a probe that hangs past its deadline is an unreachable attempt, like a
    non-zero answer, so the 30-attempt loop goes on; it is never a transport failure at attempt 0."""
    return transport('ssh_ready_'+str(n),ssh+['true'],20,False,tolerate_timeout=True).returncode==0


def poll_outcome(returncode,stdout):
    """Classify one completion poll: (kind, exit_code, progress_lines).

    kind is one of unreachable (the connection failed or answered nonsense: retry),
    running, dead (the wrapper vanished without an exit code) or completed."""
    if returncode!=0:
        return 'unreachable',None,[]
    text=stdout.decode('utf8',errors='replace')
    head,_,tail=text.partition(PROGRESS_MARKER)
    lines=[l.strip() for l in head.splitlines() if l.strip()]
    progress=[l.rstrip() for l in tail.splitlines() if l.strip()]
    first=lines[0] if lines else ''
    if first.startswith('RC='):
        try:return 'completed',int(first[3:].strip()),progress
        except ValueError:return 'unreachable',None,progress
    if first=='RUNNING':return 'running',None,progress
    if first=='DEAD':return 'dead',None,progress
    return 'unreachable',None,progress


def project_from_store_command(mount,store_name,remote):
    """#252 item 3: the project archive copied from the store into the run root by its file name
    (project-<sha256>.tar.gz); the instance hashes it next, before anything is extracted."""
    require(re.fullmatch(r'project-[0-9a-f]{64}\.tar\.gz',store_name or '') is not None,'Not a stored project archive name')
    return ('cp -- '+shlex.quote(mount+'/'+runner.PROJECT_STORE_FOLDER+'/'+store_name)+' '
            +shlex.quote(remote+'/project.tar.gz'))


def execute():
    require(sha(BASE/'execution_manifest.json')==MANIFEST and sha(BASE/'seal.json')==SEAL,'Authorized seal changed')
    m=read(BASE/'execution_manifest.json')
    seal=read(BASE/'seal.json')
    require(read(BASE/'AUTHORIZED_LOCAL_REVERIFICATION.json')['passed'],'Local reverification missing')
    for name,digest in m['local_control_hashes'].items():require(sha(ROOT/name)==digest,'Controller source changed')
    for name,digest in m['support_files'].items():require(sha(BASE/name)==digest,'Support source changed')
    # D-675: a seal request's launch record carries no project archive and no asset archive; the instance seals
    # the job and takes the assets from the provider-side copy only.
    launch_record=m.get('kind') in RECORD_KINDS
    held_archive=held_on_filesystem(m)
    assets=read(BASE/'assets_transfer_archive.json')
    if launch_record:
        stored=None
        require(assets['manifest_sha256']==MANIFEST and assets['path'] is None,'Transfer archive changed')
    else:
        # #252 item 3: the project archive's bytes here, or held in the store by its fingerprint.
        stored=runner.project_held(BASE,m['source_archive_sha256'])
        if held_archive:
            # D-739: no laptop archive; the laptop holds the sealed digest, which the instance checks.
            require(assets['manifest_sha256']==MANIFEST and assets['path'] is None
                    and assets['sha256']==m['assets_archive']['sha256'],'Transfer archive changed')
        else:
            require(assets['manifest_sha256']==MANIFEST and sha(ROOT/assets['path'])==assets['sha256'],'Transfer archive changed')
    require(not (BASE/'LAUNCH_INTENT.json').exists(),'Authorization consumed; no launch retry')
    plan=launch_plan()
    workload=admit(m,seal,plan,BASE)
    sealed=workload['exposure']=='sealed'
    require(single_bundle_arm(m,plan),'Arm L runs as a single bundle, never in a batch')
    # #217: an auxiliary environment is refused here, before any provider call, unless it is an
    # exposed run's and its lock is the sealed support file the block names.
    require(not aux_env_block(m) or aux_env_admitted(m,sealed),AUX_REFUSAL)
    batch=batch_entries(plan,m,assets,sealed)
    # The arm the session bundle runs as: the first batch entry's, else its own sealed arm.
    session_arm=batch[0]['arm'] if batch else runner.arm_of(m)
    # v105:A1 rank 2: the session manifest's sealed speed block; staged[k] is True once entry k's files are staged.
    overlap=controller_overlap(m)
    staged={}
    soft,hard=m['soft_budget_usd'],m['hard_ceiling_usd']
    # The controller's own margins follow from the sealed reserves: it stops issuing remote
    # work a minute before the watchdog's termination reserve, and starts the workload only
    # with a minute more than the runner's own stop reserve.
    transport_reserve=m['termination_reserve_seconds']+60
    workload_reserve=m['workload_stop_reserve_seconds']-60
    # A sealed run never attaches persistent cloud storage, so it never reads or seeds a copy.
    copy=None if sealed else asset_copy_declaration(BASE,assets['sha256'])
    copy_state=None
    record=dict(purpose=plan['purpose'],exposure=workload['exposure'],
                test_manifest_sha256=seal.get('test_manifest_sha256',runner.EXPOSED_NO_MANIFEST),
                multi_round=m['multi_round'],protected_test=m['protected_test'],
                shimmer_inst_finder=m['environment'].get('SHIMMER_INST_FINDER'),
                frozen_tag=plan['frozen_tag'],batch_entries=len(batch),batch_form=plan['batch_form'] if batch else None,
                arm=session_arm,report=dict(plan['report']))
    save('run_record.json',record)
    CREDENTIAL=credential_path()
    provider=LambdaExperiment(CREDENTIAL)
    # Only loop instances may be listed, any number of them (D-S95 removed D-S17's count limit);
    # the guard decides under the lock below, over the ledgers as well.
    guard.refuse_foreign_inventory(provider.request('instances')['data'])
    types={}
    def list_types():
        rows=provider.request('instance-types')['data']
        types.update({x['metadata']['type']:x for x in rows})
        return rows
    candidate,region,rate,polls=guard.select_instance(list_types,m['instance_candidates'],m['a10_reference_rate'],
                                                     time,plan['poll_seconds'],type_rule=m.get('type_rule','a10_first'))
    current=types[candidate['type']]
    require(image_region_refusal(m['image'],region) is None,image_region_refusal(m['image'],region))
    if region!=guard.PREFERRED_REGION:copy=None  # the declared filesystem lives in us-east-1
    require(stored is None or copy is not None,'A project archive held in the store needs the declared filesystem')
    # D-675: a launch record has no laptop archive, so a record whose copy cannot be used (no declaration, or a
    # region where the declared filesystem is not) is refused here, before any instance exists; it carries no layers.
    require(not launch_record or copy is not None,RECORD_NO_COPY_REFUSAL)
    require(not (launch_record and m.get('layers')),'A seal request launch record carries no image layers')
    # D-739: the same before any instance exists for an archive held on the filesystem only; no layers either.
    require(not held_archive or copy is not None,HELD_NO_COPY_REFUSAL)
    require(not (held_archive and m.get('layers')),'An archive held on the filesystem only carries no image layers')
    copy_receipt=dict(declared=copy is not None,used=False,seeded=False,suspect=False,state=None,
                      filesystem_name=copy['filesystem_name'] if copy else None,
                      path=asset_copy_path(copy['mount'],assets['sha256']) if copy else None)
    save('asset_copy_receipt.json',copy_receipt)
    if ASSET_COPY_REQUIRED:
        copy_receipt['absence_reason']=require_asset_copy_or_reason(copy,region,BASE,sealed)
        copy_receipt['upload_reason']=upload_reason_admitted(plan,copy,region,sealed,assets['sha256'])
        save('asset_copy_receipt.json',copy_receipt)
    require(copy is not None or plan['forecast_includes_upload'],
            'No asset-copy declaration applies to this bundle: the forecast must include the upload')
    # The launch's own ledger must be one the reaper reads (a mocked launch names its own).
    guard.require_reaped(plan['ledger'],plan['reaped'])
    reserve_minutes=m['workload_stop_reserve_seconds']/60
    # One decision at a time: the lock is held from here through the intent line, and the
    # inventory is read again now, since the type poll above can last 30 minutes (A12).
    lock=guard.acquire_lock(plan['ledger'])
    try:
        inventory=provider.request('instances')['data']
        decision=guard.check(ledgers=[plan['ledger'],*plan['read_ledgers']],forecast_minutes=plan['forecast_minutes'],
                             hourly_rate=rate,storage_forecast_usd=plan['storage_forecast_usd'],now_epoch=time.time(),
                             reserve_minutes=reserve_minutes,provider_names=guard.loop_inventory(inventory),
                             instance_type=candidate['type'],r_inputs=plan['r_inputs'],reaped=plan['reaped'],
                             step_approval=m.get('step_approval'))   # D-708: the sealed approval of a step above 5 USD
        require(decision['cap_usd']+1e-9>=hard,'Loop cap at launch %.2f dollars is below the sealed hard cap %.2f dollars; reseal'
                %(decision['cap_usd'],hard))
        require(hard>=decision['forecast_usd'] and hard/rate*60>=plan['forecast_minutes']+reserve_minutes,
                'Sealed hard cap leaves less than the forecast at the live price')
        if m.get('comparison'):
            # D-S95 item 5, D-401 item 1 (d): one machine type per comparison, recorded here, after the
            # guard's decision and under the ledger lock, beside the private ledger.
            require(m['comparison'].get('type')==candidate['type'],'The sealed comparison type is not the selected type')
            save('comparison_claim.json',guard.claim_comparison(m['comparison']['name'],candidate['type'],time.time()))
        require(m['image'] in provider.request('images')['data'],'Prepared image unavailable')
        save('launch_preflight.json',dict(epoch=time.time(),instances=inventory,instance=current,image=m['image'],manifest_sha256=MANIFEST,
             selected=dict(type=candidate['type'],region=region,hourly_rate=rate,polls=polls),budget=decision))
        identity=BASE/'ssh_identity'
        require(not identity.exists() and not Path(str(identity)+'.pub').exists(),'Temporary key path occupied')
        name=INSTANCE_NAME
        require(name.startswith(guard.PREFIX),'Loop instance names start with '+guard.PREFIX)
    except BaseException:
        guard.release_lock(lock)
        raise
    registration=iid=ssh=host=None
    salvage={}
    launch_line=False
    options=[]
    start=time.time()
    intent=False
    held=False
    counter=[0]
    sealed_on=bundle_seal_place(launch_record,BASE)
    def ledger(event,**fields):
        # D-675 condition 3, order 85: a seal job's lines say where its job was sealed, so the order's check reads it.
        # (the checker's item 12) every launch names where its bundle was sealed, so a bundle sealed on the laptop after
        # the first instance seal breaks the order whatever its arm.
        fields=dict(fields,seal_on=sealed_on)
        guard.append(plan['ledger'],guard.ledger_line(event,instance_name=name,type=candidate['type'],region=region,
            price_usd_per_hour=rate,purpose=plan['purpose'],forecast_usd=decision['forecast_usd'],cap_usd=hard,**fields))
    def phase(label):
        counter[0]+=1
        save('CURRENT_PHASE.json',dict(phase=label,epoch=time.time(),instance_id=iid,
            estimated_infrastructure_usd=max(0,time.time()-start)*rate/3600 if iid else 0))
        # B.8: a sealed run's progress is counts and timings only.
        if sealed:print('phase %d at %.0f s'%(counter[0],max(0,time.time()-start)),flush=True)
        else:print(label,flush=True)
    def bounded(timeout):
        if iid:
            remaining=start+hard/rate*3600-transport_reserve-time.time()
            require(remaining>0,'Termination reserve reached')
            timeout=min(timeout,max(1,int(remaining)))
        return timeout
    def transport(label,argv,timeout=60,required=True,announce=True,record=True,tolerate_timeout=False,tag=None,into=None):
        if announce:phase(label)
        key=label if tag is None else label+'_'+tag
        folder=BASE if into is None else into
        timeout=bounded(timeout)
        begin=time.time()
        try:r,attempts,exhausted=run_with_retry(argv,timeout,required,
                lambda a,t:subprocess.run(a,capture_output=True,timeout=t,creationflags=no_window()),
                on_retry=lambda n,code,wait:write(folder/(key+'_retry_%d.json'%n),dict(epoch=time.time(),returncode=code,wait_seconds=wait)))
        except subprocess.TimeoutExpired:
            if tolerate_timeout:
                # A poll that hangs is an unreachable poll, not a phase result.
                return subprocess.CompletedProcess(args=argv,returncode=255,stdout=b'',stderr=b'')
            write(folder/(key+'_timing.json'),dict(start_epoch=begin,seconds=time.time()-begin,timeout=True))
            raise RuntimeError('Transport deadline exceeded') from None
        data=r.stdout+r.stderr
        hits=credential_locations(data,key)
        if hits:
            save('SECURITY_STOP.json',dict(file=key,line=hits[0]['line']))
            raise RuntimeError('Possible credential detected; diagnostics withheld')
        if record:
            (folder/(key+'.log')).write_bytes(data)
            timing=dict(start_epoch=begin,seconds=time.time()-begin,returncode=r.returncode)
            if attempts>1 or exhausted:timing.update(attempts=attempts,transport_failed=exhausted)
            write(folder/(key+'_timing.json'),timing)
        if exhausted:raise TransportFailure('Transport failed after %d attempts: %s'%(attempts,label))
        require(not required or r.returncode==0,'Execution phase failed: '+label)
        return r
    def salvage_check(label,starting):
        stop=salvage_stop(label,name,salvage,time.time(),starting)
        if salvage.get('epoch') is not None and not salvage.get('saved'):
            salvage['saved']=True
            save('salvage_request_seen.json',dict(epoch=salvage['epoch'],phase=salvage['phase'],request=salvage['request']))
        return stop
    def detached(label,command,timeout,required,tag=None,into=None,while_running=None):
        """Run a remote phase detached from any one connection and poll for its exit code.

        The work runs under setsid/nohup on the instance and writes its output and
        exit code to files; completion is polled over fresh short connections until
        the phase's deadline. An unreachable poll is recorded and retried, never
        counted as the phase's result, so a connection that dies after the remote
        work completed (the v3 failure) cannot consume the phase. The remote work's
        liveness and the connection's health are recorded as two separate facts."""
        phase(label)
        key=label if tag is None else label+'_'+tag
        folder=BASE if into is None else into
        remaining=start+hard/rate*3600-transport_reserve-time.time()
        require(remaining>0,'Termination reserve reached')
        timeout=min(timeout,max(1,int(remaining)))
        begin=time.time()
        deadline=begin+timeout
        progress=REMOTE+'/workload.stderr.log' if label in ('ordinary_workload','batch_workload') else None
        nonce='%d-%d'%(os.getpid(),int(begin*1000))   # one per phase call: a retried start never starts the work twice
        try:r=transport(label+'_start',ssh+[retried_launch_command(REMOTE,key,command,nonce)],60,True,announce=False,tag=tag,into=into)
        except TransportFailure as exc:
            exc.phase_key=key   # the work may have started: the batch goes on only if a poll reads it dead
            raise
        lines=r.stdout.decode('utf8',errors='replace').strip().splitlines()
        pid=lines[-1].strip() if lines else ''
        status=dict(phase=label,started_epoch=begin,deadline_epoch=deadline,remote_pid=pid,polls=0,unreachable_polls=0,
                    connection='ok',remote_work='running',last_poll_epoch=time.time(),exit_code=None)
        write(folder/(key+'_status.json'),status);save('phase_status.json',status)
        wait=FIRST_POLL
        if while_running is not None:
            # v105:A1 rank 2: laptop-side work while the remote work runs detached (the next entry's
            # upload); it never fails this phase, and the polls below keep this phase's own deadline.
            while_running()
        while True:
            now=time.time()
            if now>=deadline:
                status.update(remote_work='not finished by the phase deadline')
                write(folder/(key+'_status.json'),status);save('phase_status.json',status)
                raise RuntimeError('Phase deadline exceeded: '+label)
            time.sleep(min(wait,max(0,deadline-now)))
            wait=POLL_INTERVAL
            r=transport(label+'_poll',ssh+[detached_poll_command(REMOTE,key,progress)],30,False,
                        announce=False,record=False,tolerate_timeout=True)
            kind,code,progress_lines=poll_outcome(r.returncode,r.stdout)
            status['polls']+=1;status['last_poll_epoch']=time.time()
            if kind=='unreachable':
                status['unreachable_polls']+=1;status['connection']='unreachable'
                status['remote_work']='unknown (connection unreachable)'
            else:
                status['connection']='ok';status['remote_work']=kind
                if progress_lines:
                    (BASE/'workload_progress.log').write_text('\n'.join(progress_lines)+'\n',encoding='utf8')
            if kind=='completed':status['exit_code']=code
            write(folder/(key+'_status.json'),status);save('phase_status.json',status)
            if kind in ('completed','dead'):break
            if salvage_check(label,False):
                status.update(remote_work='stopped for salvage (D-S84)')
                write(folder/(key+'_status.json'),status);save('phase_status.json',status)
                raise RuntimeError('Salvage requested: the phase in hand was given %d s'%guard.instance_reaper.SALVAGE_ITEM_SECONDS)
        r,attempts,collect_timed_out=collect_completed(
            lambda:transport(label+'_collect',ssh+[phase_collect_command(REMOTE,key)],120,False,
                             announce=False,tag=tag,into=into),status,label,salvage_pending(salvage,name))
        (folder/(key+'.log')).write_bytes(r.stdout+r.stderr)
        code=status['exit_code']
        timing=dict(start_epoch=begin,seconds=time.time()-begin,returncode=code,detached=True,
            remote_pid=pid,polls=status['polls'],unreachable_polls=status['unreachable_polls'],remote_work=status['remote_work'],
            output_capped=output_capped(r.stdout,phase_files(REMOTE,key)),collect_attempts=attempts)
        if collect_timed_out:
            timing.update(output_collect_timed_out=True,exit_code=code)
        write(folder/(key+'_timing.json'),timing)
        require(not required or code==0,'Execution phase failed: '+label)
        return subprocess.CompletedProcess(args=[label],returncode=-1 if code is None else code,stdout=r.stdout,stderr=b'')
    def remote(label,command,timeout=60,required=True,tag=None,into=None,while_running=None):
        require(ssh is not None,'SSH unavailable')
        if time.time()>start+soft/rate*3600 and not soft_budget_exempt(label):
            save('soft_budget_assessment.json',dict(phase=label,epoch=time.time(),continued=False,
                reason='No justified remaining-work estimate; preserve evidence and terminate'))
            raise RuntimeError('Soft budget reached before next phase')
        if salvage_check(label,True):
            raise RuntimeError('Salvage requested: no new phase is started')
        return detached(label,command,timeout,required,tag,into,while_running)
    def send_receipt(tag=None):
        receipt=None
        for _ in range(5):
            try:receipt=read(BASE/'WATCHDOG_ARMED.json');break
            except json.JSONDecodeError:time.sleep(.1)
        require(receipt is not None and time.time()-receipt['heartbeat_epoch']<20,'Watchdog heartbeat stale')
        save('watchdog_transfer_receipt.json',receipt)
        transport('watchdog_receipt_transfer',['scp',*options,str(BASE/'watchdog_transfer_receipt.json'),host+':'+REMOTE+'/WATCHDOG_ARMED.json'],30,
                  tag=tag)
    pack="""import pathlib,tarfile,json,hashlib
b=pathlib.Path('.'); paths=[]
for root in ['evidence','project/durable','project/ontology','project/logs','project/output']:
 p=b/root
 if p.exists():paths.extend(x for x in p.rglob('*') if x.is_file())
paths.extend(p for p in b.iterdir() if p.is_file() and (p.suffix in ('.json','.log') or p.name=='RUN_CLAIMED'))
manifest={}
with tarfile.open('collected_evidence.tar.gz','w:gz') as archive:
 for p in sorted(set(paths)):
  h=hashlib.sha256(p.read_bytes()).hexdigest();manifest[p.as_posix()]={'sha256':h,'bytes':p.stat().st_size};archive.add(p,arcname=p.as_posix(),recursive=False)
pathlib.Path('remote_collection_manifest.json').write_text(json.dumps(manifest,indent=2))
"""+DISK_AFTER_PACK
    def collect(label_prefix,into,tag=None):
        """Pack, hash and download the instance's current evidence into `into`, verified."""
        if overlap:
            # v105:A1 rank 2: the pack and the hash in one remote step, the digest read from its last line.
            r=remote(label_prefix+'evidence_pack_hash','cd '+REMOTE+' && /usr/bin/python3.12 -c '+shlex.quote(pack)
                     +' && sha256sum '+REMOTE+'/collected_evidence.tar.gz',240,tag=tag,into=into)
            save_disk_after_evidence(into,r.stdout)
            digest=packed_digest(r.stdout)
        else:
            r=remote(label_prefix+'pack_evidence','cd '+REMOTE+' && /usr/bin/python3.12 -c '+shlex.quote(pack),180,tag=tag,into=into)
            save_disk_after_evidence(into,r.stdout)
            r=remote(label_prefix+'evidence_hash','sha256sum '+REMOTE+'/collected_evidence.tar.gz',60,tag=tag,into=into)
            digest=r.stdout.decode().split()[0]
        transport(label_prefix+'evidence_download',['scp',*options,host+':'+REMOTE+'/collected_evidence.tar.gz',
                  host+':'+REMOTE+'/remote_collection_manifest.json',str(into)+'/'],600,tag=tag,into=into)
        require(sha(into/'collected_evidence.tar.gz')==digest,'Collected archive hash mismatch')
        write(into/'collection_integrity.json',dict(sha256=digest,bytes=(into/'collected_evidence.tar.gz').stat().st_size,
              verified_epoch=time.time()))
    def entry_files(entry,b):
        """The entry's sealed files the instance needs (its authorization is sent apart)."""
        files=[str(b/'project.tar.gz'),str(b/'execution_manifest.json'),str(b/'seal.json'),
               *[str(b/n) for n in entry['manifest']['support_files']]]
        return files[1:] if entry['stored'] else files
    def prestage(nxt,folder):
        """v105:A1 rank 2: send entry `nxt`'s sealed files into its stage folder, recorded in `folder`.
        A failure is recorded and leaves the entry to the steps it took before; it never stops the run."""
        def send():
            k=nxt['index']
            try:
                transport('batch_prestage',['scp',*options,*entry_files(nxt,nxt['base']),host+':'+stage_dir(REMOTE,k)+'/'],
                          300,announce=False,tag=str(k),into=folder)
                staged[k]=True
            except RuntimeError as exc:
                # Only the upload's own failure or deadline is absorbed; a credential stop or the
                # termination reserve stops the run as anywhere else.
                # The lead's TransportFailure (beta item 28) is that upload's own failure after its retries too.
                if not isinstance(exc,TransportFailure) and str(exc) not in ('Execution phase failed: batch_prestage',TRANSPORT_DEADLINE):raise
                staged[k]=False
                write(folder/('batch_prestage_%d_failure.json'%k),dict(error_type=type(exc).__name__))
        return send
    def run_entry(entry,permit,exe,prefix,nxt=None):
        """One batch entry: its own run folder, seal entry, authorization, workload and evidence."""
        k=entry['index'];tag=str(k);folder=entry['folder'];b=entry['base']
        folder.mkdir(parents=True,exist_ok=False)
        write(folder/'execution_manifest.json',entry['manifest']);write(folder/'seal.json',entry['seal'])
        write(folder/'seal_entry.json',dict(index=k,item=entry['item'],arm=entry['arm'],paired_with=entry['paired_with'],
              bundle=b.as_posix(),
              execution_manifest_sha256=entry['manifest_sha256'],seal_sha256=entry['seal_sha256'],
              exposure=entry['seal'].get('exposure','exposed'),
              test_manifest_sha256=entry['seal'].get('test_manifest_sha256',runner.EXPOSED_NO_MANIFEST)))
        write(folder/'operator_authorization.json',dict(permit,execution_manifest_sha256=entry['manifest_sha256'],
              seal_sha256=entry['seal_sha256'],source_commit=entry['manifest']['source_commit'],arm=entry['arm'],
              multi_round=entry['manifest']['multi_round'],protected_data=entry['manifest']['protected_test']))
        if k>0 and staged.get(k):
            # v105:A1 rank 2: the sealed files are staged; the authorization joins them, then one step.
            transport('batch_authorization_transfer',['scp',*options,str(folder/'operator_authorization.json'),
                      host+':'+stage_dir(REMOTE,k)+'/'],60,tag=tag,into=folder)
            remote('batch_place',place_command(REMOTE,k,entry['manifest']['source_archive_sha256']),1200,tag=tag,into=folder)
            send_receipt(tag)
        elif k>0:
            remote('batch_park',park_command(REMOTE,k-1),120,tag=tag,into=folder)
            files=[str(b/'project.tar.gz'),str(b/'execution_manifest.json'),str(b/'seal.json'),
                   str(folder/'operator_authorization.json'),*[str(b/n) for n in entry['manifest']['support_files']]]
            if entry['stored']:files=files[1:]
            transport('batch_transfer',['scp',*options,*files,host+':'+REMOTE+'/'],300,tag=tag,into=folder)
            if entry['stored']:
                require(copy is not None,'A project archive held in the store needs the declared filesystem')
                remote('batch_project_from_store',project_from_store_command(copy['mount'],entry['stored'],REMOTE),900,
                       tag=tag,into=folder)
            remote('batch_integrity',prefix+"printf '%s\\n' "+shlex.quote(entry['manifest']['source_archive_sha256']+'  project.tar.gz')
                   +' | sha256sum -c -',300,tag=tag,into=folder)
            remote('batch_extract',prefix+'tar -xzf project.tar.gz -C project',900,tag=tag,into=folder)
            send_receipt(tag)
        with (folder/'WORKLOAD_LAUNCH_INTENT.json').open('x',encoding='utf8') as stream:
            json.dump(dict(epoch=time.time(),maximum_runs=1,index=k),stream)
        remaining=int(start+hard/rate*3600-workload_reserve-time.time())
        require(remaining>0,'Workload budget exhausted')
        upload=prestage(nxt,folder) if overlap and nxt is not None and not nxt['stored'] else None
        r=remote('batch_workload',prefix+exe+' -B '+REMOTE+'/'+entry['runner']+' --bundle '+REMOTE+
                 ' --execute > workload.stdout.log 2> workload.stderr.log',remaining,False,tag=tag,into=folder,
                 while_running=upload)
        write(folder/'workload_return.json',dict(exit_code=r.returncode,epoch=time.time(),full_run_retried=False))
        collect('batch_',folder,tag)
    try:
        phase('temporary_ssh_identity')
        r=subprocess.run(['ssh-keygen','-t','ed25519','-N','','-f',str(identity),'-C',name],capture_output=True,
                         creationflags=no_window())
        require(r.returncode==0,'Temporary SSH generation failed')
        registration=provider.request('ssh-keys',dict(name=name,public_key=Path(str(identity)+'.pub').read_text().strip()))['data'][0]
        save('ssh_registration.json',registration)
        start=time.time()
        deadline=start+hard/rate*3600
        # IV.3: the name and the deadline are in the ledger before the launch request.
        ledger('launch_intent',time_utc=utc(start),launch_requested_utc=utc(start),deadline_utc=utc(deadline))
        intent=True
        guard.release_lock(lock);lock=None
        for entry in batch:
            if entry['base']!=Path(BASE).resolve():
                with (entry['base']/'LAUNCH_INTENT.json').open('x',encoding='utf8') as stream:
                    json.dump(dict(epoch=start,batch_session=MANIFEST),stream)
        with (BASE/'LAUNCH_INTENT.json').open('x',encoding='utf8') as stream:
            json.dump(dict(epoch=start,maximum_instances=1,operator_authorized=True,
                execution_manifest_sha256=MANIFEST,seal_sha256=SEAL,controller_sha256=sha(__file__)),stream)
        if plan['bundle_folder'] and Path(plan['bundle_folder']).resolve()!=Path(BASE).resolve():
            # The bundle records its run folder only once the launch intent exists (A6): a
            # refusal before this point leaves the bundle launchable, and after it the
            # bundle refuses a second launch with or without --output-dir.
            with (Path(plan['bundle_folder'])/'RUN_FOLDER.json').open('x',encoding='utf8') as stream:
                json.dump(dict(run_folder=Path(BASE).resolve().as_posix()),stream)
        # Keep this machine awake while an instance can exist; the request ends with the process.
        held=keep_awake('hold')
        save('keep_awake.json',dict(held=held))
        phase('launch_instance')
        launch_body=dict(region_name=region,
            instance_type_name=candidate['type'],ssh_key_names=[registration['name']],quantity=1,
            name=name,image={'id':m['image']['id']})
        if copy:launch_body['file_system_names']=[copy['filesystem_name']]
        launch=provider.request('instance-operations/launch',launch_body)['data']
        iid=launch['instance_ids'][0]
        ledger('launch',time_utc=utc(time.time()),launch_requested_utc=utc(start),instance_id=iid,deadline_utc=utc(deadline))
        launch_line=True
        save('launch.json',dict(instance_id=iid,epoch=start,hourly_rate=rate,instance_type=candidate['type'],region=region))
        permit=dict(operator_authorized=True,action='one-ordinary-final-cloud-run',
            execution_manifest_sha256=MANIFEST,seal_sha256=SEAL,source_commit=m['source_commit'],
            preparation_commit=PREPARATION,controller_sha256=sha(__file__),
            soft_budget_usd=soft,hard_ceiling_usd=hard,arm=session_arm,provider='Lambda',instance_type=candidate['type'],region=region,
            instance_candidate=candidate,instance_id=iid,hourly_rate=rate,active_start_epoch=start,maximum_instances=1,
            maximum_runs=max(1,len(batch)),protected_data=m['protected_test'],multi_round=m['multi_round'],
            automatic_full_run_retry=False,asset_copy=copy,
            authorization='Explicit operator approval in conversation for this manifest and scope')
        save('operator_authorization.json',permit)
        write(BASE/'batch_manifests.json',[e['manifest_sha256'] for e in batch])
        flags=getattr(subprocess,'DETACHED_PROCESS',0)|getattr(subprocess,'CREATE_NEW_PROCESS_GROUP',0)|getattr(subprocess,'CREATE_NO_WINDOW',0)
        watchdog=subprocess.Popen([sys.executable,str(ROOT/'tools/ordinary_final_watchdog.py'),'--bundle',str(BASE),
            '--credential-file',str(CREDENTIAL),'--arm'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,creationflags=no_window(flags))
        save('watchdog_process.json',dict(pid=watchdog.pid))
        for _ in range(30):
            if (BASE/'WATCHDOG_ARMED.json').exists():break
            require(watchdog.poll() is None,'Watchdog exited before arming')
            time.sleep(.5)
        require((BASE/'WATCHDOG_ARMED.json').exists(),'Watchdog did not arm')
        phase('activation')
        while time.time()-start<600:
            state=poll_state(provider,iid,BASE)
            if state['status']=='active' and state.get('public_ip'):break
            time.sleep(5)
        else:raise RuntimeError('Activation timeout')
        require(state['hourly_rate']==rate,'Activated rate changed')
        save('activation.json',dict(seconds=time.time()-start,metadata=state))
        host='ubuntu@'+state['public_ip']
        options=['-i',str(identity),'-o','IdentitiesOnly=yes','-o','BatchMode=yes','-o','StrictHostKeyChecking=accept-new',
            '-o','UserKnownHostsFile='+str(BASE/'known_hosts'),'-o','ConnectTimeout=10','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=2']
        ssh=['ssh',*options,host]
        for n in range(30):
            if ssh_probe_ready(transport,n,ssh):break
            time.sleep(5)
        else:raise RuntimeError('SSH not ready')
        remote('python_gate',"/usr/bin/python3.12 -I -S -c 'import sys;assert sys.version_info[:3]==(3,12,3);print(sys.version)'",30)
        remote('fresh_directory','test ! -e '+REMOTE+' && mkdir -p '+REMOTE+'/project',30)
        support=transferred_support(m,bool(stored) or launch_record)
        transport('support_transfer',['scp',*options,*[str(BASE/n) for n in support],host+':'+REMOTE+'/'],300)
        prefix='cd '+REMOTE+' && '
        if stored:
            # #252 item 3: the archive placed from the store by its fingerprint; archive_integrity
            # below hashes it on the instance before anything is extracted.
            remote('project_from_store',project_from_store_command(copy['mount'],stored,REMOTE),900)
        # D-S108, D-S109 (form B): with a declared copy and a sealed layer spec, the instance checks the
        # filesystem's layers against the sealed digests before anything else. Every model and the wheels
        # MATCH: no asset archive is fetched, and they are bound read-only into the run root. Anything
        # else: the asset path below runs exactly as without layers, then a MISSING layer is built
        # from the verified extraction and checked again. A MISMATCH layer is never replaced.
        layers=m.get('layers') if copy else None
        image_receipt=dict(sealed=bool(m.get('layers')),declared=copy is not None,used=bool(layers),first_check=None,
                           assets_fetched=None,built=None,recheck=None,bound=[],env='local',measured=False)
        save('image_receipt.json',image_receipt)
        states={}
        def image_phase(label,command,timeout):
            """An image phase past its deadline is recorded, its remote work stopped, and read as no
            answer (None): the asset path is taken, as D-421 does for the copy probe. Never a failure."""
            try:
                return remote(label,command,timeout,False)
            except RuntimeError as exc:
                if not phase_timed_out(exc,label):raise
            image_receipt.setdefault('timed_out',[]).append(label)
            save('image_receipt.json',image_receipt)
            stopped=False
            try:
                s=remote('stop_image_phase',stop_phase_command(REMOTE,label),
                         IMAGE_STOP_TERM_SECONDS+IMAGE_STOP_KILL_SECONDS+60,False,tag=label)
                stopped=phase_stopped(s.returncode,s.stdout)
            except RuntimeError as exc:
                if not phase_timed_out(exc,'stop_image_phase'):raise
            image_receipt.setdefault('stopped',{})[label]=stopped
            save('image_receipt.json',image_receipt)
            return None
        if layers:
            r=image_phase('image_check',image_command('check',REMOTE,copy['mount']),image_check_seconds(m))
            states=image_states(r.returncode if r else 1,r.stdout if r else b'',layers)
            image_receipt.update(first_check=states,first_check_result=image_result(r.stdout) if r else None)
            save('image_receipt.json',image_receipt)
        def fetch_assets():
            copy_state=None
            if copy:
                try:
                    r=remote('asset_copy_probe',asset_copy_probe_command(copy['mount'],assets['sha256']),
                             asset_copy_probe_seconds(m['assets_archive']['bytes']),False)
                    copy_state=asset_copy_state(r.returncode,r.stdout)
                except RuntimeError as exc:
                    # D-421 (F7): a probe past its deadline falls back to the upload, recorded; it never
                    # fails the run. Any other refusal (the budget, a salvage request) stops it as before.
                    if not probe_timed_out(exc):raise
                    copy_state='PROBE_TIMEOUT'
                copy_receipt.update(state=copy_state,suspect=copy_state=='MISMATCH')
                save('asset_copy_receipt.json',copy_receipt)
                if copy_state=='MATCH':
                    r=remote('asset_copy_use',asset_copy_use_command(copy['mount'],assets['sha256'],REMOTE),1800,False)
                    if r.returncode==0:copy_receipt['used']=True
                    else:copy_state='USE_FAILED';copy_receipt['state']=copy_state
                    save('asset_copy_receipt.json',copy_receipt)
            if not copy_receipt['used']:
                # D-675: a launch record has no laptop archive to upload: anything but a used copy stops it.
                problem=record_upload_refusal(launch_record,copy_receipt['used'],copy_state,held_archive)
                require(problem is None,problem or '')
                # The v9 path, byte for byte: the same scp invocation whether no copy was
                # declared or the copy was missing, unreachable, corrupt or unusable.
                transport('assets_transfer',['scp',*options,str(ROOT/assets['path']),host+':'+REMOTE+'/assets.tar'],10800)
            if launch_record:
                remote('archive_integrity',prefix+"printf '%s\\n' "+shlex.quote(assets['sha256']+'  assets.tar')+' | sha256sum -c -',300)
                remote('extract_payload',prefix+payload_extract_command(m),900)
                return copy_state
            remote('archive_integrity',prefix+"printf '%s\\n' "+shlex.quote(m['source_archive_sha256']+'  project.tar.gz')+' '+shlex.quote(assets['sha256']+'  assets.tar')+' | sha256sum -c -',300)
            if copy and copy_state=='MISSING':
                # Only after the instance has verified the uploaded bytes, only for an
                # absent copy, never over a stale or corrupt one; a failed seed never
                # fails the run.
                room=asset_copy_room(provider,copy['filesystem_name'],m['assets_archive']['bytes'])
                copy_receipt['room']=room
                if room['enough']:
                    r=remote('asset_copy_seed',asset_copy_seed_command(copy['mount'],assets['sha256'],REMOTE),1800,False)
                    copy_receipt['seeded']=r.returncode==0
                    copy_receipt['old_digests']=seed_old_digests(r.stdout,assets['sha256'])
                    if copy_receipt['seeded']:
                        try:
                            copy_receipt['history']=record_asset_copy_history(copy_receipt['old_digests'],assets['sha256'],
                                                                              name,BASE,time.time())
                        except Exception as exc:
                            copy_receipt['history_failure']=type(exc).__name__
                else:
                    copy_receipt.update(seeded=False,seed_refused=room['reason'])
                save('asset_copy_receipt.json',copy_receipt)
            remote('extract_payload',prefix+'tar -xzf project.tar.gz -C project && tar -xf assets.tar',900)
            return copy_state
        need_assets=image_assets_needed(states,layers)
        image_receipt['assets_fetched']=need_assets
        save('image_receipt.json',image_receipt)
        if need_assets:
            fetch_assets()
        else:
            # The assets are the filesystem's layers, checked file by file above; the project
            # archive is still hashed on the instance and is all that is extracted. A launch record has neither.
            require(not launch_record,'A seal request launch record takes the asset path only')
            remote('archive_integrity',prefix+"printf '%s\\n' "+shlex.quote(m['source_archive_sha256']+'  project.tar.gz')+' | sha256sum -c -',300)
            remote('extract_payload',prefix+'tar -xzf project.tar.gz -C project',900)
        room=None
        if layers and image_build_needed(states):
            # The filesystem's room for the layers, read as the seed reads it (D-398, D-403): the
            # models and wheels are the archive's bytes, the env about a quarter more. No room refuses
            # the build, never the run.
            room=asset_copy_room(provider,copy['filesystem_name'],math.ceil(m['assets_archive']['bytes']*1.3))
            image_receipt['build_room']=room
            if not room['enough']:
                image_receipt['build_refused']=room['reason']
                save('image_receipt.json',image_receipt)
        if layers and image_build_needed(states) and room['enough']:
            r=image_phase('image_build',image_command('build',REMOTE,copy['mount'],local_assets=need_assets),IMAGE_BUILD_SECONDS)
            if r is None:
                # Not built: nothing is checked again while the stopped build may still be ending, and
                # only the layers the first check read MATCH can be bound.
                image_receipt['built']=[dict(name=n,built=False,reason='phase deadline exceeded') for n,v in states.items()
                                        if v=='MISSING' or (n==IMAGE_ENV and v=='UNSEALED')]
                save('image_receipt.json',image_receipt)
            else:
                built=image_result(r.stdout)
                save('image_build.json',dict(returncode=r.returncode,result=built))
                image_receipt['built']=[{k:v for k,v in x.items() if k!='manifest'} for x in (built or {}).get('records',[])]
                r=image_phase('image_recheck',image_command('check',REMOTE,copy['mount'],out='image_recheck.json'),image_check_seconds(m))
                states=image_states(r.returncode if r else 1,r.stdout if r else b'',layers)
                image_receipt['recheck']=states
                save('image_receipt.json',image_receipt)
                if not need_assets and image_assets_needed(states,layers):
                    # A layer the first check read MATCH no longer does: the run holds no copy of its
                    # own, so the asset path runs now, and only the env can still be bound.
                    need_assets=True
                    # (A recheck past its deadline answered nothing: the assets are fetched, but no
                    # MATCH is said to be lost.)
                    image_receipt.update(assets_fetched=True,match_lost_on_recheck=r is not None)
                    save('image_receipt.json',image_receipt)
                    fetch_assets()
        if layers:
            # Bound only where the run holds no copy of its own: everything when no archive was fetched,
            # else the env alone. A failed bind of the assets falls back to the asset path.
            chosen=[n for n in layers['keys'] if states.get(n)=='MATCH' and (n==IMAGE_ENV or not need_assets)]
            if chosen:
                r=image_phase('image_bind',image_command('bind',REMOTE,copy['mount'],bind=chosen,
                         checked='image_recheck.json' if image_receipt['recheck'] is not None else 'image_check.json'),300)
                bound=(image_result(r.stdout) or {}).get('bound') if r is not None and r.returncode==0 else None
                image_receipt['bound']=bound or []
                if bound is None:
                    image_receipt['bind_failed']=True
                    # The tool unmounts what it bound before it refuses; the controller reads the mount
                    # table again and takes the asset path only when nothing is left mounted under the
                    # run root, else it refuses the run (a fetch or an install there would write
                    # through a bind into a shared layer). A bind past its deadline is released only
                    # once its process group is gone, so it cannot mount after the table is read.
                    require(image_receipt.get('stopped',{}).get('image_bind',True),
                            'The overrun image bind could not be stopped')
                    r=remote('image_release',image_command('release',REMOTE,copy['mount']),120,False)
                    image_receipt['release']=image_result(r.stdout)
                    save('image_receipt.json',image_receipt)
                    require(image_released(r.returncode,r.stdout),'Image layers are left mounted under the run root')
                    if not need_assets:
                        need_assets=True
                        image_receipt['assets_fetched']=True
                        fetch_assets()
                image_receipt['env']='image' if bound and REMOTE+'/venv' in bound else 'local'
            save('image_receipt.json',image_receipt)
        exe=REMOTE+'/venv/bin/python'
        if image_receipt['env']!='image':
            remote('create_environment',prefix+'/usr/bin/python3.12 -m venv venv',180)
            remote('install_pinned_wheels',prefix+exe+' -m pip --disable-pip-version-check install --no-index --find-links wheels --require-hashes -r install.lock',1800)
        aux=aux_env_block(m)
        if aux:
            # #217 (D-601): a second, separate environment for an exposed measurement (a vLLM replay
            # pass), from the sealed lock alone; the runner's own environment and its network
            # denial are untouched, and nothing in it imports this one.
            require(aux_env_admitted(m,sealed),AUX_REFUSAL)
            for label,command,timeout in aux_env_commands(aux,exe,REMOTE):
                remote(label,prefix+command,timeout)
        if layers and layers.get('measure'):
            r=remote('image_measure',image_command('measure',REMOTE,copy['mount']),IMAGE_MEASURE_SECONDS,False)
            save('image_measure.json',dict(returncode=r.returncode,result=image_result(r.stdout)))
            image_receipt['measured']=r.returncode==0
            save('image_receipt.json',image_receipt)
        remote('dependency_closure',prefix+exe+' -m pip check',120)
        remote('gpu_metadata','nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader',30)
        send_receipt()
        if batch:
            # Several bundles in one instance session, item by item, each collected as
            # soon as it finishes, so any stop leaves the finished pairs complete.
            # Beta item 28 (OPEN_ITEMS 181): an entry whose one-shot transport still fails after its retries is
            # ended with entry_failure.json (it has no workload_return.json, so every reader counts it missing)
            # and the batch goes on with the next entry; any other failure stops the part as before, and so do a failed
            # phase start whose phase a poll does not read dead and a second failing entry in a row (run_batch).
            def entry_failed(entry,exc,failed):
                if entry['folder'].exists():
                    write(entry['folder']/'entry_failure.json',dict(error_type=type(exc).__name__,message=str(exc),epoch=time.time()))
                save('batch_entry_failures.json',dict(indices=failed,epoch=time.time()))
            def start_dead(key):
                r=transport(key+'_poll',ssh+[detached_poll_command(REMOTE,key)],30,False,announce=False,record=False,
                            tolerate_timeout=True)
                return poll_outcome(r.returncode,r.stdout)[0]=='dead'
            if overlap and len(batch)>1:
                # v105:A1 rank 2: every later entry's stage folder, made once, beside the run root.
                remote('batch_stage_dirs','mkdir -p '+' '.join(shlex.quote(stage_dir(REMOTE,e['index'])) for e in batch[1:]),30)
            # v105:A1 rank 2: each entry is given the entry after it, whose upload runs beside its workload.
            following={e['index']:(batch[n+1] if n+1<len(batch) else None) for n,e in enumerate(batch)}
            run_batch(batch,lambda entry:run_entry(entry,permit,exe,prefix,following[entry['index']]),entry_failed,start_dead)
        else:
            # Exactly one entry-point invocation. A nonzero return is evidence, never
            # permission to patch the sealed source, remove RUN_CLAIMED or try again.
            with (BASE/'WORKLOAD_LAUNCH_INTENT.json').open('x',encoding='utf8') as stream:
                json.dump(dict(epoch=time.time(),maximum_runs=1,command=exe+' -B '+REMOTE+'/ordinary_final_run.py --bundle '+REMOTE+' --execute'),stream)
            remaining=int(start+hard/rate*3600-workload_reserve-time.time())
            require(remaining>0,'Workload budget exhausted')
            r=remote('ordinary_workload',prefix+exe+' -B '+REMOTE+'/ordinary_final_run.py --bundle '+REMOTE+
                ' --execute > workload.stdout.log 2> workload.stderr.log',remaining,False)
            save('workload_return.json',dict(exit_code=r.returncode,epoch=time.time(),full_run_retried=False))
    except Exception as exc:
        save('controller_failure.json',dict(error_type=type(exc).__name__,message=str(exc) if isinstance(exc,KEPT_MESSAGES) else 'Controller failure; see phase evidence'))
        if sealed:print('Controller stopped at phase %d'%counter[0],flush=True)
        else:print('Controller stopped:',type(exc).__name__,flush=True)
    finally:
        # A failure before the intent line never leaves the ledger lock behind.
        guard.release_lock(lock)
        recovered=True
        if iid is None and (BASE/'LAUNCH_INTENT.json').exists():
            try:
                matches=[x for x in provider.request('instances')['data'] if x.get('name')==name]
                require(len(matches)<=1,'Ambiguous launch recovery; inspect inventory')
                if matches:iid=matches[0]['instance_id']
            except Exception as exc:
                # Unknown whether an instance exists: the ledger stays open for the reaper,
                # which ends the instance at its deadline and closes the launch by name or id.
                recovered=False
                save('launch_recovery_failure.json',dict(error_type=type(exc).__name__))
        if iid:
            if ssh:
                try:
                    remote('stop_workload',stop_command(REMOTE),30,False)
                    remote('final_gpu_state','nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader',30,False)
                    collect('',BASE)
                except Exception as exc:
                    save('collection_failure.json',dict(error_type=type(exc).__name__,partial_evidence=True))
            (BASE/'TERMINATE_REQUEST').touch()
            phase('terminate_instance')
            while True:
                try:
                    if termination(provider,iid,BASE,start,rate):break
                except Exception:pass
                time.sleep(5)
        if intent and recovered:
            # The ledger is closed first, once the instance is gone, in its own try (A1, A2):
            # a recovered id whose launch line was never written gets that line now, so the
            # launch and its termination share an id, and the termination time is read from
            # either writer's shape of TERMINATION_VERIFIED.json.
            try:
                end=termination_epoch(BASE/'TERMINATION_VERIFIED.json') if iid else time.time()
                if iid and not launch_line:
                    ledger('launch',time_utc=utc(end),launch_requested_utc=utc(start),instance_id=iid,deadline_utc=utc(deadline))
                    launch_line=True
                minutes=max(0,math.ceil((end-start)/60)) if iid else 0
                ledger('termination',time_utc=utc(end),launch_requested_utc=utc(start),instance_id=iid,
                       actual_minutes=minutes,actual_cost=round(rate*minutes/60,4))
            except Exception as exc:
                save('ledger_close_failure.json',dict(error_type=type(exc).__name__))
        try:
            # D-S84: the answer the reaper's report reads, once the instance is gone.
            request=salvage_requested(name)
            if request is not None or salvage.get('epoch') is not None:
                guard.instance_reaper.write_salvage_done(name,salvage_record(BASE,batch,salvage,request,iid,
                                                                             start if iid else None,rate))
        except Exception as exc:
            save('salvage_done_failure.json',dict(error_type=type(exc).__name__))
        if iid:
            save('instances_after.json',provider.request('instances')['data'])
        if held:keep_awake('release')
        if registration:
            provider.request('ssh-keys/'+registration['id'],method='DELETE')
            require(all(x['id']!=registration['id'] for x in provider.request('ssh-keys')['data']),'Temporary SSH registration remains')
        identity.unlink(missing_ok=True);Path(str(identity)+'.pub').unlink(missing_ok=True)
        independent=LambdaExperiment(CREDENTIAL)
        inventory=independent.request('instances')['data'];keys=independent.request('ssh-keys')['data']
        absent=registration is None or all(x['id']!=registration['id'] for x in keys)
        local_absent=not identity.exists() and not Path(str(identity)+'.pub').exists()
        # D-S17: another loop instance (its own launch, ledger and controller) may still run.
        # `instances` holds what this run must not leave: its own instance, by id or name, and
        # any instance outside the loop; the other loop instances are named apart.
        left=[x for x in inventory if (iid and x.get('instance_id')==iid) or x.get('name')==name
              or not str(x.get('name') or '').startswith(guard.PREFIX)]
        others=sorted(str(x.get('name')) for x in inventory if x not in left)
        save('independent_inventory_confirmation.json',dict(instances=left,other_loop_instances=others,
            temporary_ssh_registration_absent=absent,local_key_material_absent=local_absent,epoch=time.time(),
            no_persistent_storage_created=True))
        require(left==[] and absent and local_absent,'Independent cleanup failed')
        save('cleanup.json',dict(temporary_provider_ssh_removed=True,local_ssh_material_removed=True,inventory_empty=not others,
                                 own_instance_absent=True))
        for entry in batch:
            # Each batch run folder carries the session's launch and cleanup records, so
            # the analyser reads one folder per bundle exactly as it reads a single run.
            if entry['folder'].exists():
                for shared in ('launch.json','independent_inventory_confirmation.json','cleanup.json','run_record.json',
                               'asset_copy_receipt.json'):
                    if (BASE/shared).exists():(entry['folder']/shared).write_bytes((BASE/shared).read_bytes())
        phase('terminated_and_cleaned')


def termination_epoch(path):
    """When termination was verified. Two writers make this file: the controller's termination
    step writes `epoch`, the watchdog writes `confirmed_epoch`; either is read, and with neither
    (or no file) the moment of reading stands in."""
    try:
        value=read(path)
    except (OSError,ValueError):
        return time.time()
    for key in ('epoch','confirmed_epoch'):
        if isinstance(value,dict) and type(value.get(key)) in (int,float):
            return value[key]
    return time.time()


def keep_awake(action):
    """SetThreadExecutionState through the loop's helper; never a power setting."""
    loop=str(Path(__file__).resolve().parent/'loop')
    if loop not in sys.path:sys.path.append(loop)
    try:
        import keep_awake as helper
    except ImportError:
        return False
    return helper.hold() if action=='hold' else helper.release()


if __name__=='__main__':
    # Not an entry point of its own any more (loop stage S2): every launch needs a launch plan,
    # which tools/ordinary_final_bound_cloud.py builds, so this refuses at launch_plan().
    execute()
