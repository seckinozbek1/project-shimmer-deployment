#!/usr/bin/env python3
"""The laptop's side of the roles training (pod_roles.py is the pod's): one adapter per tier-0 role, each on its own pinned
base, in one launch. No step here starts a pod.

    py -3.12 -X utf8 tools/runpod_jobs/rp_roles.py prepare --from W --examples R4 --held-folder H --out T
    py -3.12 -X utf8 tools/runpod_jobs/rp_roles.py pack    --work T --commit C
    py -3.12 -X utf8 tools/runpod_jobs/rp_roles.py pick    --work T --workload SHA --launch-id L --reads-locked D-1586
                                                           [--first N] [--kind smoke|paid] [--minutes N]

W is a work folder rp_model.py prepared (its pin must hold the three bases), R4 the folder tools/tier0_examples.py wrote
(writer, checker, judge, jury .jsonl and a clean SCAN.json, whose rows_files_sha256 must match the files), H the folder with
the held-out batches (documents_2.json, documents_3.json) for the twelve-word scan, which runs here on the rows chosen,
because a launch naming reads_locked lifts the launch scan. Chosen: the writer's rows with status target; every other
role's rows with a target and status target or none; never a row of a u or h id. A row's own `soft` flag is kept (a softer
row is trained, never dropped). Documents set aside for the early stop are drawn per role by the seed, one in five and at
least two (config/tier0_training.json). The jury's rows carry the jury's own system turn.

pick: with --first N a smoke trains the first N roles (writer first), the whole run all four. Neither kind is on the
smoke allow-list of config/runpod_limits.json (pod_roles.py is not in smoke_allowed_scripts), so a launch is a paid
one until the lead extends it; every launch that costs money waits for the operator's yes (D-1442).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_tier0 as t0  # noqa: E402
import roles_train as rt  # noqa: E402

sys.path.insert(0, str(t0.core.ROOT / 'tools'))
import tier0_examples as ex  # noqa: E402

CODE = ('tools/runpod_jobs/pod_roles.py', 'tools/runpod_jobs/roles_train.py', 'tools/runpod_jobs/train_ask.py',
        'config/output_quality_ogl.json', 'config/tier0_review.json', 'config/final_models.json', 'config/tier0_jury.json',
        'config/agent_registry.json', 'config/tier0_training.json', *t0.CODE)
FILES = ('writer', 'checker', 'judge', 'jury')


def settings():
    return t0.model.read(t0.core.ROOT / 'config' / 'tier0_training.json')


def job():
    return settings()['roles']['job']


def over_package(spec):
    most = job()['max_cost_usd']
    return None if spec['cost_cap_usd'] <= most else 'a cap of %.2f USD, over the %.2f USD a launch of the roles training may hold' % (
        spec['cost_cap_usd'], most)


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def clean_scan(scan, folder):
    """The builder's SCAN.json must be clean and hold the digests of the files the rows are read from."""
    rt.need(scan.get('held_out_ids_u_h') == [] and scan.get('twelve_word_runs_with_u_h_texts') == [] and scan.get('unused_entries') == [],
            'the builder folder\'s SCAN.json is not clean')
    got = scan.get('rows_files_sha256') or {}
    for role in FILES:
        text = (Path(folder) / (role + '.jsonl')).read_text(encoding='utf-8')
        rt.need(got.get(role + '.jsonl') == sha(text), '%s.jsonl is not the file SCAN.json was written for' % role)


def chosen(role, rows):
    """The rows of a role that are trained on."""
    if role == 'writer':
        return [r for r in rows if r.get('status') == 'target' and r.get('target', '').strip()]
    return [r for r in rows if r.get('status') in (None, 'target') and str(r.get('target') or '').strip()]


def set_aside(docs, seed, one_in, least):
    """The documents set aside: the one_in-th of them (at least `least`), the first by a hash of the seed and the id."""
    order = sorted(docs, key=lambda d: sha('%s:aside:%s' % (seed, d)))
    return set(order[:max(least, len(docs) // one_in)])


def role_rows(role, rows, system, cfg):
    docs = sorted({r['doc'] for r in rows})
    aside = set_aside(docs, cfg['recipe']['seed'], cfg['held_aside_one_in'], cfg['held_aside_least'])
    out = []
    for r in rows:
        row = {'id': r['id'], 'doc': r['doc'], 'kind': r['kind'], 'user': r['user'], 'target': r['target'], 'entries': list(r.get('entries') or []),
               'provenance': r.get('provenance'), 'soft': bool(r.get('soft')), 'held_aside': r['doc'] in aside}
        if system:
            row['system'] = system
        out.append(row)
    return out


def build_file(examples, held_folder, cfg=None, root=None, jury_system=None):
    """The roles training file's value (sha256 last) and the pseudo-prompts of the four roles."""
    folder = Path(examples)
    cfg = cfg or settings()
    scan = json.loads((folder / 'SCAN.json').read_text(encoding='utf-8'))
    clean_scan(scan, folder)
    bases = rt.role_bases(root or rt.ROOT)
    if jury_system is None:
        jury_system = json.loads((t0.core.ROOT / 'benchmark' / 'baselines' / 'output_quality' / 'jury.json').read_text(encoding='utf-8'))['system']
    roles, source = {}, {}
    picked = {}
    for role in cfg['roles']['order']:
        rows = [json.loads(x) for x in (folder / (role + '.jsonl')).read_text(encoding='utf-8').splitlines() if x.strip()]
        picked[role] = chosen(role, rows)
    # the held-out refusals, on the rows chosen: ids by the project's own list (t01 to t20 are D-1586's and are not refused), the u/h ids
    # by the pattern, and twelve words in a row against the held-out batches
    texts, _ = ex.read_held(Path(held_folder))
    hit = ex.scan(picked, texts)
    rt.need(not hit['held_out_ids_u_h'] and not hit['twelve_word_runs_with_u_h_texts'], 'a chosen row is a held-out one: %s' % json.dumps(hit))
    non_t = sorted({r['doc'] for rs in picked.values() for r in rs if not r['doc'].startswith('t')})
    rt.need(t0.model.light().held_out_refusal(*non_t) is None, 'a document is held out')
    for role in cfg['roles']['order']:
        recipe = dict(cfg['recipe'], max_train_seconds=cfg['roles']['max_train_seconds'][role])
        weighting = cfg['roles'].get('loss_weighting', {})   # D-1628: a role's own loss weighting, else the recipe's
        rt.need(isinstance(weighting, dict) and set(weighting) <= set(cfg['roles']['order']), 'roles.loss_weighting names a role not trained')
        if role in weighting:
            recipe['loss_weighting'] = weighting[role]
        rows = role_rows(role, picked[role], jury_system if role == 'jury' else None, cfg)
        refit = cfg['roles'].get('refit')
        if refit is not None:                       # D-1622: every row learned, the pass count from the run that set documents aside
            rt.need(set(refit) == {'decision', 'from_launch', 'passes'} and str(refit['decision']).startswith('D-')
                    and set(refit['passes']) == set(cfg['roles']['order']), 'roles.refit is not {decision, from_launch, passes per role}')
            recipe['refit_passes'] = refit['passes'][role]
            rows = [dict(r, held_aside=False) for r in rows]
        roles[role] = {'rows': rows, 'recipe': recipe, 'base': bases[role], 'min_rows': cfg['roles']['min_rows'][role]}
        source[role] = {'rows_in_builder_file': sum(1 for x in (folder / (role + '.jsonl')).read_text(encoding='utf-8').splitlines() if x.strip()),
                        'rows_chosen': len(rows)}
    value = {'schema': rt.SCHEMA, 'reads_locked': rt.READS_LOCKED, 'decision': 'D-1603', 'scan': {k: scan.get(k) for k in (
        'held_out_ids_u_h', 'twelve_word_runs_with_u_h_texts', 'unused_entries', 'rows_files_sha256')},
        'source': source, 'roles': roles, 'order': list(cfg['roles']['order'])}
    value['sha256'] = rt.digest(value)
    prompts = {'schema': 'tier0-roles-prompts-v1', 'form_sha256': value['sha256'], 'asked_by': 1, 'prompts': [
        {'id': 'role-' + r, 'split': 'training', 'user': 'train the %s adapter' % r, 'user_sha256': sha('train the %s adapter' % r),
         'max_new_tokens': 1} for r in value['order']]}
    return value, prompts


def prepare(source, examples, held_folder, out, cfg=None):
    value, prompts = build_file(examples, held_folder, cfg)
    source, out = Path(source), Path(out)
    plan = t0.model.read(source / 'plan.json')
    t0.model.need(t0.work.sha((source / 'code.tar.gz').read_bytes()) == plan['code']['archive_sha256']
                  and t0.work.sha((source / 'pin.json').read_bytes()) == plan['pin_sha256'], 'not a prepared work folder')
    pinned = {m['model_id'] for m in t0.model.read(source / 'pin.json')['models']}
    t0.model.need({v['base']['model_id'] for v in value['roles'].values()} <= pinned,
                  'the pin of the work folder does not hold every base: %s' % ', '.join(sorted({v['base']['model_id'] for v in value['roles'].values()} - pinned)))
    out.mkdir(parents=True)
    for name in t0.KEPT:
        shutil.copyfile(source / name, out / name)
    (out / 'prompts.json').write_text(json.dumps(prompts, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    (out / 'training_roles.json').write_text(json.dumps(value, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    rt.check_file(json.loads((out / 'training_roles.json').read_text(encoding='utf-8')), prompts)
    return value


def run(a, ctx):
    if a.what == 'prepare':
        v = prepare(a.source, a.examples, a.held_folder, a.out)
        return 'the roles training file and %d prompts written to %s; rows per role: %s' % (
            len(v['order']), Path(a.out).as_posix(), ', '.join('%s %d' % (r, len(v['roles'][r]['rows'])) for r in v['order']))
    if a.what == 'pack':
        return t0.packed(ctx, Path(a.work), a.commit, CODE, t0.model.adapters(a.work), more=('training_roles.json',))
    t0.model.need(getattr(a, 'reads_locked', None) == rt.READS_LOCKED, 'the roles training names its look: --reads-locked %s' % rt.READS_LOCKED)
    return t0.picked(ctx, a, CODE[0], only=settings()['roles']['card'], check=over_package)


def parser():
    ap = argparse.ArgumentParser(description='The roles training, from the laptop')
    p, _k, q = t0.steps(ap)
    p.add_argument('--examples', required=True, help='the folder tools/tier0_examples.py wrote')
    p.add_argument('--held-folder', required=True, help='the folder with documents_2.json and documents_3.json (scan only, never packed)')
    q.set_defaults(minutes=job()['minutes'])
    return ap


if __name__ == '__main__':
    sys.exit(t0.main(run=run, parser=parser))
