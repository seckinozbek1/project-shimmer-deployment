#!/usr/bin/env python3
"""One LoRA adapter per tier-0 role (writer, checker, judge, jury), trained one after another in one pod, each on that role's own
pinned base model, from training_roles.json (rp_roles.py prepare writes it from tools/tier0_examples.py's folder). No
measurement here: after the training the pod holds the adapters and one small record (roles_record.json: rows used per role, the
loss on the documents set aside after every pass, the adapter's SHA-256).

Run by pod_roles.py in the pinned environment, beside prompts.json (four pseudo-prompts, one per role: a role trained is one
SHIMMER_ITEM line; `--first N` trains the first N roles). The training itself is train_ask.train, unchanged, but for the
encoder: a row may carry a system turn (the jury's own, benchmark/baselines/output_quality/jury.json), and a row over
max_tokens is left out and listed (never cut), where the writer run's encoder stops. Rows are held to their own limits first:
no row of a u or h id and no held-out word run (the launch names reads_locked D-1586, which lifts the launch scan, so the scan
is repeated here on every row), every row traces to an entry of his inventory, a writer row waiting for its reason is not here.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tier0_ask as ask  # noqa: E402
import train_ask as ta  # noqa: E402

SCHEMA = 'tier0-roles-training-v1'
RESULT_SCHEMA = 'tier0-roles-record-v1'
ROLES = ('writer', 'checker', 'judge', 'jury')            # the order the pod trains them: judge and jury share phi-4
READS_LOCKED = 'D-1586'
ROOT = Path(__file__).resolve().parents[2]
# tools/tier0_examples.py's own patterns (checks hold them equal): an id of the held-out batches u01-u55, h001-h110, whole-token
HELD_TOKEN = re.compile(r'(?<![A-Za-z0-9])(?:u(?:0[1-9]|[1-4][0-9]|5[0-5])|h(?:00[1-9]|0[1-9][0-9]|10[0-9]|110))(?![A-Za-z0-9])', re.I)
HELD_DOC = re.compile(r'(?:u(?:0[1-9]|[1-4][0-9]|5[0-5])|h(?:00[1-9]|0[1-9][0-9]|10[0-9]|110))', re.I)
need = ta.need


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def role_bases(root=ROOT):
    """{role: {model_id, revision, files: {name: sha256}}} from the pinned configs, never typed here: writer = final_models
    producer, checker = final_models auditor, judge = the JUDGE agent of config/agent_registry.json (which must be a juror of
    config/tier0_jury.json, whose per-file SHA-256 it takes), jury = the juror named `jury_juror` in config/tier0_training.json
    roles (phi-4: the judge's base, so the two train in a row on one model; the other juror is not trained)."""
    root = Path(root)
    models, jury = read(root / 'config' / 'final_models.json'), read(root / 'config' / 'tier0_jury.json')
    cfg = read(root / 'config' / 'tier0_training.json')['roles']
    jurors = {j['name']: j for j in jury['jurors']}

    def of(spec):
        return {'model_id': spec['model_id'], 'revision': spec['revision'], 'files': dict(spec['base_hashes'] if 'base_hashes' in spec else
                                                                                         {k: v['sha256'] for k, v in spec['files'].items()})}
    judge_id = read(root / 'config' / 'agent_registry.json')['agents']['JUDGE']['model']
    by_id = {j['model_id']: j for j in jury['jurors']}
    need(judge_id in by_id, 'the JUDGE agent\'s model is not a juror with pinned file hashes')
    need(cfg['jury_juror'] in jurors, 'jury_juror is not a juror of config/tier0_jury.json')
    return {'writer': of(models['producer']), 'checker': of(models['auditor']), 'judge': of(by_id[judge_id]),
            'jury': of(jurors[cfg['jury_juror']])}


def digest(value):
    return ta.digest(value)


def held_problem(row):
    """Why a row may not be trained on (an id or a word of the held-out batches in it), or None."""
    if HELD_DOC.fullmatch(str(row.get('doc', ''))) or HELD_TOKEN.search(json.dumps(row, ensure_ascii=False)):
        return 'a u or h id'
    return None


def check_file(value, prompts):
    """The training file whole, held to its own SHA-256 and to the four prompts that name its roles."""
    need(value.get('schema') == SCHEMA and value.get('sha256') == digest(value), 'not the roles training file, or not whole')
    need(value.get('reads_locked') == READS_LOCKED, 'the file does not name the look it is trained under (%s)' % READS_LOCKED)
    need(prompts['form_sha256'] == value['sha256'], 'the prompts are of another training file')
    scan = value['scan']
    need(scan.get('held_out_ids_u_h') == [] and scan.get('twelve_word_runs_with_u_h_texts') == [] and scan.get('unused_entries') == [],
         'the builder folder\'s SCAN.json is not clean')
    need({p['id'] for p in prompts['prompts']} <= {'role-' + r for r in value['roles']}, 'a prompt names a role the file does not hold')
    for role, body in value['roles'].items():
        need(role in ROLES, 'a role that is not one of %s' % ', '.join(ROLES))
        rows, ids = body['rows'], set()
        for r in rows:
            need(r['id'] not in ids, '%s: a row twice' % r['id'])
            ids.add(r['id'])
            need(held_problem(r) is None, '%s: %s' % (r['id'], held_problem(r)))
            need(r['user'].strip() and r['target'].strip() and '<pending' not in r['target'], '%s: an empty side or a pending reason' % r['id'])
            need(r['entries'] and all(isinstance(e, str) for e in r['entries']), '%s: no entry of his inventory' % r['id'])
            need(r.get('provenance') is None or isinstance(r['provenance'], list), '%s: provenance is not the builder\'s list' % r['id'])
            need(isinstance(r['held_aside'], bool), '%s: held_aside is not a flag' % r['id'])
        need(aside_ok(body['recipe'], rows), '%s: nothing set aside, or nothing left (a refit: something set aside)' % role)
        need(len(rows) >= body['min_rows'], '%s: fewer than %d rows' % (role, body['min_rows']))
        ta.weighting(body['recipe'])
        need(body['base'] == role_bases(ROOT)[role], '%s: the base is not the one the pinned configs name' % role)
    return value


def aside_ok(recipe, rows):
    """A plain run sets some documents aside and learns the rest; a refit (recipe refit_passes, D-1622) learns every row."""
    if recipe.get('refit_passes') is not None:
        return bool(rows) and not any(r['held_aside'] for r in rows)
    return any(r['held_aside'] for r in rows) and not all(r['held_aside'] for r in rows)


def encode(tok, row, most):
    """train_ask.encode with the row's own system turn where it has one; a row over `most` tokens returns None (listed, not cut)."""
    said = ([{'role': 'system', 'content': row['system']}] if row.get('system') else []) + [{'role': 'user', 'content': row['user']}]
    prompt = list(tok.apply_chat_template(said, tokenize=True, add_generation_prompt=True))
    ids = list(tok.apply_chat_template([*said, {'role': 'assistant', 'content': row['target']}], tokenize=True, add_generation_prompt=False))
    need(ids[:len(prompt)] == prompt, '%s: the reply does not begin where the prompt ends' % row['id'])
    need(ids[len(prompt):].count(tok.eos_token_id) == 1, '%s: the reply does not end on one end-of-turn token' % row['id'])
    if len(ids) > most:
        return None
    labels = [-100] * len(prompt) + ids[len(prompt):]
    return {'id': row['id'], 'input_ids': ids, 'labels': labels, 'prompt_tokens': len(prompt),
            'reply_tokens': sum(x != -100 for x in labels[1:])}


def encoder(tok, row, most):
    got = encode(tok, row, most)
    need(got is not None, '%s: over %d tokens (the caller leaves such rows out first)' % (row['id'], most))
    return got


def check_base(base, folder):
    """Every file of the base's snapshot held to its SHA-256, and no file the list does not name that the loader reads."""
    folder = Path(folder)
    for name, want in base['files'].items():
        need((folder / name).is_file() and hashlib.sha256((folder / name).read_bytes()).hexdigest() == want,
             'base asset mismatch: %s %s' % (base['model_id'], name))
    need(not (folder / 'custom_generate' / 'generate.py').exists(), 'custom generation is not admitted')


def snapshot(base, environ=os.environ):
    return Path(environ['HF_HUB_CACHE']) / ('models--' + base['model_id'].replace('/', '--')) / 'snapshots' / base['revision']


def load_role(body, role, environ=os.environ):
    """(tokenizer, model, torch): the role's base with a fresh adapter, 168's loader (benchmark/baselines/producer_train.py)."""
    import producer_train
    check_base(body['base'], snapshot(body['base'], environ))
    return producer_train.load_model(dict(body['recipe'], model_id=body['base']['model_id'], revision=body['base']['revision']))


def train_role(role, body, folder, tok, model, torch, train=ta.train, emit=print):
    """One role: its rows that fit, trained; the role's record. `train` is train_ask.train (fakes stand in for it in the checks)."""
    r = body['recipe']
    kept, over = [], []
    for row in body['rows']:
        if encode(tok, row, r['max_tokens']) is None:
            over.append(row['id'])
        else:
            kept.append(row)
    value = {'recipe': r, 'rows': kept, 'base': body['base'], 'sha256': body['sha256']}
    need(aside_ok(r, kept), '%s: nothing set aside, or nothing left, after the length check (a refit: something set aside)' % role)
    result = train(value, folder, tok, model, torch, encoder=encoder, emit=emit)
    adapter = result.get('adapter')
    return {'role': role, 'base': {k: body['base'][k] for k in ('model_id', 'revision')},
            'rows_in_file': len(body['rows']), 'rows_used_to_learn': sum(not x['held_aside'] for x in kept),
            'rows_set_aside': sum(x['held_aside'] for x in kept), 'rows_left_out_over_length': over,
            'soft_rows_used': sum(bool(x.get('soft')) for x in kept),
            'loss_per_pass': [{'pass': p['pass'], 'loss_set_aside': p['loss']} for p in result['passes']],
            'best_pass': result['best_pass'], 'updates': result['updates'], 'stopped': result['stopped'], 'seconds': result['seconds'],
            'loss_weighting': result['loss_weighting'],
            'adapter': None if adapter is None else {'weights_sha256': adapter['weights_sha256'], 'config_sha256': adapter['config_sha256']},
            'adapter_folder': None if adapter is None else Path(adapter['path']).as_posix()}


def real_setup(a, pin):
    """tier0_ask.main's own set-up: the cache admitted, the final-model gate, and no network."""
    code = a.run / 'code'
    sys.path[:0] = [str(code / x) for x in ('scripts', 'tools', 'benchmark/baselines')]
    os.chdir(code)
    import ordinary_final_run as runner
    cache = Path(os.environ['HF_HUB_CACHE'])
    for model in pin['models']:
        runner.admit_cache_ref(cache / ('models--' + model['model_id'].replace('/', '--')), model)
    import final_models
    final_models.admit_ordinary()
    from cloud_run_observer import Recorder, deny_network
    rec = Recorder(a.out / 'network.jsonl')
    deny_network(rec)
    return rec


def real_free(model, torch):
    # the caller drops its own names first (main sets model and tok to None); this only collects
    gc.collect()
    torch.cuda.empty_cache()


def main(argv=None, setup=real_setup, load=load_role, train=ta.train, free=real_free, emit=print):
    ap = argparse.ArgumentParser()
    for name in ('--run', '--prompts', '--out'):
        ap.add_argument(name, required=True, type=Path)
    ap.add_argument('--first', type=int, default=None)
    a = ap.parse_args(argv)
    prompts = ask.first_of(ask.read_prompts(a.prompts), a.first)
    whole = check_file(read(a.prompts.with_name('training_roles.json')), ask.read_prompts(a.prompts))
    pin = read(a.run / 'pin.json') if (a.run / 'pin.json').is_file() else {}
    rec = setup(a, pin)
    record = {'schema': RESULT_SCHEMA, 'training_file_sha256': whole['sha256'], 'reads_locked': READS_LOCKED, 'source': whole['source'],
              'roles': {}, 'note': 'training only: no measurement, no score. A loss on so few documents is itself noisy.'}
    try:
        for p in prompts['prompts']:
            role = p['id'][len('role-'):]
            body = dict(whole['roles'][role], sha256=whole['sha256'])
            tok, model, torch = load(body, role)
            model.config.use_cache = False
            try:
                got = train_role(role, body, a.out / 'roles' / role, tok, model, torch, train=train, emit=emit)
            finally:
                model = tok = None                                  # drop the base before the next one loads
                free(model, torch)
            record['roles'][role] = got
            ta.save(a.out / 'roles_record.json', record)           # after every role: a time-out loses only the one running
            summary = {'role': role, 'rows_used_to_learn': got['rows_used_to_learn'], 'best_pass': got['best_pass'],
                       'adapter_weights_sha256': (got['adapter'] or {}).get('weights_sha256')}
            # the smoke gate (tools/loop/smoke_gate.py, json form) reads each reply's `text` as one JSON object (D-1615)
            emit('SHIMMER_ITEM ' + json.dumps(dict(summary, id=p['id'], item=p['id'], ok=got['adapter'] is not None,
                                                   text=json.dumps(summary, sort_keys=True))), flush=True)
    finally:
        if rec is not None:
            rec.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
