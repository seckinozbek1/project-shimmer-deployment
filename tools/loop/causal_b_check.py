"""Role B's causal leakage check on a rented machine (D-1166): role B's pinned check script, run by the lead's
leakage job (tools/loop/leakage_job.py) on role B's sealed inputs, never opened by the lead.

Role B seals its inputs first (REQUEST_ROLE_B_CAUSAL_PROMPTS, step 4): one tar.gz of its release files and, when it
digests its own sets, their row files; and roleb_seal.json, digests and member names only:

  {"schema": "causal-b-seal-v1", "archive_sha256": <hex64>, "members": {<member>: <hex64>, ...},
   "b_mixes": [[<mix name>, <member>], ...],            # may be empty: no role B digest
   "checks": [{"set": "cladder" | "corr2cause", "input": <member>}, ...]}

On the instance, in the light path's pinned environment, for each check, through the adapter's own CLI
(benchmark/adapters/<set>/adapter.py, common/leakage.py, unchanged):
  leakage --digest training_runs_leakage.json.gz --input <member> --embed --embed-device gpu
  leakage --digest b_sets_digest.json.gz         --input <member> --embed --embed-device gpu   (when b_mixes)
  leakage --digest findver_reports_leakage.json.gz --input <member>                            (no embedding)
with b_sets_digest.json.gz made first from b_mixes (leakage-digest --embed --embed-device gpu). Both sides embed on
the A10's GPU with the declared model, so leakage.embedding_sides_agree holds (D-400).

What leaves: roleb_results.tar.gz (every check's output JSON, counts and source ids only, the commands' stdout,
and MANIFEST.json with each file's SHA-256), copied to role B by the lead's launcher unopened. The lead's report
gets only that archive's SHA-256 and size, the number of checks and their exit codes; never a count or an id.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import tarfile
import time
from pathlib import Path

SETS = ('cladder', 'corr2cause')
SEAL_KEYS = ('schema', 'archive_sha256', 'members', 'b_mixes', 'checks')
SCHEMA = 'causal-b-seal-v1'


class CheckRefusal(RuntimeError):
    pass


def refuse(condition, message):
    if not condition:
        raise CheckRefusal(message)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def safe_name(name):
    parts = str(name).split('/')
    return bool(name) and not str(name).startswith('/') and '\\' not in str(name) and all(p not in ('', '.', '..') for p in parts)


def read_seal(path):
    seal = json.loads(Path(path).read_text(encoding='utf-8'))
    refuse(isinstance(seal, dict) and set(seal) == set(SEAL_KEYS) and seal['schema'] == SCHEMA, 'seal: wrong keys or schema')
    refuse(isinstance(seal['archive_sha256'], str) and len(seal['archive_sha256']) == 64, 'seal: invalid archive hash')
    refuse(isinstance(seal['members'], dict) and seal['members'], 'seal: no members')
    for name, digest in seal['members'].items():
        refuse(safe_name(name) and '/' not in name, 'seal: member names are flat file names (%r)' % name)
        refuse(isinstance(digest, str) and len(digest) == 64, 'seal: invalid member hash')
    for entry in seal['b_mixes']:
        refuse(isinstance(entry, list) and len(entry) == 2 and entry[0] and '=' not in entry[0] and entry[1] in seal['members'],
               'seal: invalid b_mix %r' % (entry,))
    refuse(isinstance(seal['checks'], list) and seal['checks'], 'seal: no checks')
    for c in seal['checks']:
        refuse(isinstance(c, dict) and set(c) == {'set', 'input'} and c['set'] in SETS and c['input'] in seal['members'],
               'seal: invalid check %r' % (c,))
    return seal


def unpack(archive, destination, members):
    destination = Path(destination)
    refuse(not destination.exists(), 'unpack: destination exists')
    destination.mkdir(parents=True)
    with tarfile.open(archive, 'r:gz') as tar:
        found = tar.getmembers()
        names = [m.name for m in found]
        refuse(len(names) == len(set(names)) and set(names) == set(members), 'unpack: archive member set differs from the seal')
        for m in found:
            refuse(m.isfile() and safe_name(m.name) and '/' not in m.name, 'unpack: unsafe member')
            h = hashlib.sha256()
            with tar.extractfile(m) as src, open(destination / m.name, 'wb') as dst:
                for block in iter(lambda: src.read(8 * 1024 * 1024), b''):
                    h.update(block)
                    dst.write(block)
            refuse(h.hexdigest() == members[m.name], 'unpack: hash differs for a member')


def commands(seal, digest_a, digest_b, b_digest):
    """[(label, argv tail after the adapter path, adapter set, output name)] in run order."""
    out = []
    if seal['b_mixes']:
        mixes = []
        for name, member in seal['b_mixes']:
            mixes += ['--mix', '%s=%s' % (name, member)]
        out.append(('b digest', ['leakage-digest', *mixes, '--embed', '--embed-device', 'gpu', '--out', b_digest],
                    seal['checks'][0]['set'], b_digest))
    for c in seal['checks']:
        stem = '%s_%s' % (c['set'], c['input'].rsplit('.', 1)[0])
        out.append(('%s lead' % c['set'], ['leakage', '--digest', str(digest_a), '--input', c['input'], '--embed',
                                           '--embed-device', 'gpu', '--out', stem + '_leakage_lead.json'], c['set'], stem + '_leakage_lead.json'))
        if seal['b_mixes']:
            out.append(('%s b' % c['set'], ['leakage', '--digest', b_digest, '--input', c['input'], '--embed',
                                             '--embed-device', 'gpu', '--out', stem + '_leakage_b.json'], c['set'], stem + '_leakage_b.json'))
        out.append(('%s reports' % c['set'], ['leakage', '--digest', str(digest_b), '--input', c['input'],
                                               '--out', stem + '_leakage_reports.json'], c['set'], stem + '_leakage_reports.json'))
    return out


def run(archive, seal_path, work, digest_a, digest_b, results_tar, python, tree, env, timings):
    seal = read_seal(seal_path)
    refuse(sha_file(archive) == seal['archive_sha256'], 'role B archive hash differs from its seal')
    work = Path(work)
    inputs = work / 'inputs'
    unpack(archive, inputs, seal['members'])
    outdir = work / 'out'
    outdir.mkdir()
    codes = []
    for label, argv, which, output in commands(seal, digest_a, digest_b, 'b_sets_digest.json.gz'):
        begin = time.time()
        done = subprocess.run([python, '-B', str(Path(tree) / 'benchmark' / 'adapters' / which / 'adapter.py'), *argv],
                              cwd=str(inputs), env=env, capture_output=True, text=True)
        timings.append(dict(step='role B ' + label, seconds=round(time.time() - begin, 1), rc=done.returncode))
        codes.append(done.returncode)
        (outdir / ('%02d_stdout.txt' % len(codes))).write_text(done.stdout + '\n' + done.stderr[-3000:], encoding='utf-8')
        if output.endswith('.json') and (inputs / output).is_file():
            (inputs / output).replace(outdir / output)
    manifest = {p.name: sha_file(p) for p in sorted(outdir.iterdir())}
    (outdir / 'MANIFEST.json').write_text(json.dumps(dict(seal_archive_sha256=seal['archive_sha256'], files=manifest,
                                                          exit_codes=codes), indent=1, sort_keys=True), encoding='utf-8')
    with tarfile.open(results_tar, 'w:gz') as tar:
        for p in sorted(outdir.iterdir()):
            tar.add(p, arcname=p.name, recursive=False)
    return dict(checks=len(seal['checks']), commands=len(codes), exit_codes=codes, results_sha256=sha_file(results_tar),
                results_bytes=Path(results_tar).stat().st_size)
