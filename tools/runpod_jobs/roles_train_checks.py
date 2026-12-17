#!/usr/bin/env python3
"""Executed proofs of the roles training (roles_train.py, rp_roles.py) on fixtures: a fake tokenizer, a fake trainer, made-up
builder files and made-up held-out batches. Nothing here loads a model, reaches the network, starts a machine or reads a
private file.

    py -3.12 -X utf8 tools/runpod_jobs/roles_train_checks.py
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rp_roles as rr  # noqa: E402
import roles_train as rt  # noqa: E402
import train_ask as ta  # noqa: E402

EOS = 3


class Tok:
    """A tokenizer with a chat template: [role] chars [end]; a reply ends on the one eos."""
    eos_token_id = EOS

    def apply_chat_template(self, messages, tokenize=True, add_generation_prompt=False):
        ids = []
        for m in messages:
            ids += [{'system': 1000, 'user': 1001, 'assistant': 1002}[m['role']]] + [ord(c) % 50 + 10 for c in m['content']]
            ids.append(EOS if m['role'] == 'assistant' else 2000)
        return ids + ([1002] if add_generation_prompt else [])


def role_row(role, i, doc=None, **more):
    row = {'id': '%s-l%02d-x' % (role, i), 'doc': doc or 'l%02d' % i, 'kind': 'k', 'user': 'question %d' % i, 'target': 'ANSWER %d' % i,
           'entries': ['A%03d' % i], 'provenance': None, 'soft': False, 'status': 'target' if role == 'writer' else None}
    row.update(more)
    return row


def examples_folder(root, rows_by_role, scan=None):
    """A builder folder: the four jsonl files and a SCAN.json written for them."""
    folder = Path(root)
    folder.mkdir(parents=True, exist_ok=True)
    digests = {}
    for role, rows in rows_by_role.items():
        text = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
        (folder / (role + '.jsonl')).write_text(text, encoding='utf-8', newline='\n')
        digests[role + '.jsonl'] = rr.sha(text)
    value = {'held_out_ids_u_h': [], 'twelve_word_runs_with_u_h_texts': [], 'unused_entries': [], 'rows_files_sha256': digests}
    value.update(scan or {})
    (folder / 'SCAN.json').write_text(json.dumps(value), encoding='utf-8', newline='\n')
    return folder


def held_folder(root):
    folder = Path(root)
    folder.mkdir(parents=True, exist_ok=True)
    for name, n in (('documents_2.json', 55), ('documents_3.json', 110)):
        texts = [{'text': ' '.join('held%s%dw%d' % (name[10], i, k) for k in range(40))} for i in range(n)]
        (folder / name).write_text(json.dumps({'documents': texts}), encoding='utf-8')
    return folder


def fixture_rows(n=14, **more):
    return {role: [role_row(role, i, **more) for i in range(1, n + 1)] for role in rr.FILES}


def refused(fn):
    try:
        fn()
    except (SystemExit, ValueError) as exc:
        return str(exc)
    return None


def plain_cfg():
    cfg = copy.deepcopy(rr.settings())
    cfg['roles'].pop('refit', None)
    return cfg


def built(tmp, rows=None, scan=None, cfg=None):
    folder = examples_folder(Path(tmp) / 'ex', rows or fixture_rows(), scan)
    return rr.build_file(folder, held_folder(Path(tmp) / 'held'), cfg=cfg or plain_cfg(), jury_system='JURY SYSTEM TURN')


def p_refit_file(tmp):
    """D-1622: with roles.refit every row is learned and each role's recipe carries its pass count; an aside row is refused."""
    cfg = copy.deepcopy(rr.settings())
    refit = cfg['roles']['refit']
    value, prompts = built(Path(tmp) / 'r', cfg=cfg)
    for role in rr.FILES:
        assert value['roles'][role]['recipe']['refit_passes'] == refit['passes'][role]
        assert not any(r['held_aside'] for r in value['roles'][role]['rows'])
    rt.check_file(value, prompts)
    bad = copy.deepcopy(value)
    bad['roles']['judge']['rows'][0]['held_aside'] = True
    bad.pop('sha256')
    bad['sha256'] = rt.digest(bad)
    assert refused(lambda: rt.check_file(bad, dict(prompts, form_sha256=bad['sha256']))), 'a refit row set aside passed'
    body = dict(value['roles']['writer'], sha256=value['sha256'])
    fake_train.seen.clear()
    got = rt.train_role('writer', body, Path(tmp) / 'f', Tok(), Model(), None, train=fake_train, emit=lambda *a, **k: None)
    assert got['rows_set_aside'] == 0 and got['rows_used_to_learn'] == len(body['rows'])
    wrong = copy.deepcopy(cfg)
    wrong['roles']['refit']['passes'].pop('jury')
    assert refused(lambda: built(Path(tmp) / 'w', cfg=wrong)), 'a refit without every role passed'


def p_role_loss_weighting(tmp):
    """D-1628: roles.loss_weighting sets a named role's weighting; the others keep the recipe's; an unknown role is refused."""
    cfg = plain_cfg()
    cfg['roles']['loss_weighting'] = {'writer': 'per_token'}
    value, prompts = built(Path(tmp) / 'a', cfg=cfg)
    assert value['roles']['writer']['recipe']['loss_weighting'] == 'per_token'
    for role in ('checker', 'judge', 'jury'):
        assert value['roles'][role]['recipe'].get('loss_weighting', 'per_row') == cfg['recipe'].get('loss_weighting', 'per_row')
    assert ta.weighting(value['roles']['writer']['recipe']) == 'per_token'
    rt.check_file(value, prompts)   # the pod's own check takes the file
    shipped = rr.settings()['roles'].get('loss_weighting')
    assert shipped == {'writer': 'per_token'}, 'the shipped config must name the writer per_token (D-1628)'
    bad = copy.deepcopy(cfg)
    bad['roles']['loss_weighting'] = {'reader': 'per_token'}
    assert refused(lambda: built(Path(tmp) / 'b', cfg=bad)), 'a weighting for a role not trained passed'


def p_pending_and_form(tmp):
    rows = fixture_rows()
    rows['writer'][0].update(status='pending_reason', target='')
    rows['checker'][0].update(status='proposed')
    rows['judge'][0].update(target='  ')
    value, prompts = built(tmp, rows)
    assert len(value['roles']['writer']['rows']) == 13 and len(value['roles']['checker']['rows']) == 13
    assert len(value['roles']['judge']['rows']) == 13 and len(value['roles']['jury']['rows']) == 14
    assert value['order'] == ['writer', 'checker', 'judge', 'jury'] and [p['id'] for p in prompts['prompts']] == ['role-' + r for r in value['order']]
    assert prompts['form_sha256'] == value['sha256'] == rt.digest(value)
    assert all(r.get('system') == 'JURY SYSTEM TURN' for r in value['roles']['jury']['rows'])
    assert not any('system' in r for role in ('writer', 'checker', 'judge') for r in value['roles'][role]['rows'])
    rt.check_file(value, prompts)
    return value, prompts


def p_refuses_u_h_ids(tmp):
    for doc, kind in (('u07', 'doc'), ('h042', 'doc')):
        rows = fixture_rows()
        rows['checker'][2]['doc'] = doc
        assert refused(lambda: built(Path(tmp) / doc, rows)), 'a row of %s was taken' % doc
    rows = fixture_rows()
    rows['jury'][3]['user'] = 'about the passage of u12 here'
    assert refused(lambda: built(Path(tmp) / 'word', rows)), 'an id inside the text was taken'
    # a file whose rows were tampered with after the build (a u id slipped into a built file) is refused on the pod too
    value, prompts = p_pending_and_form(Path(tmp) / 'ok')
    bad = copy.deepcopy(value)
    bad['roles']['judge']['rows'][0]['user'] += ' h007'
    bad['sha256'] = None
    bad['sha256'] = rt.digest({k: v for k, v in bad.items() if k != 'sha256'} | {'sha256': None}) if False else bad['sha256']
    assert refused(lambda: rt.check_file(bad, prompts)), 'a tampered file passed (hash)'
    bad2 = copy.deepcopy(value)
    bad2['roles']['judge']['rows'][0]['doc'] = 'u03'
    bad2.pop('sha256')
    bad2['sha256'] = rt.digest(bad2)
    prompts2 = dict(prompts, form_sha256=bad2['sha256'])
    why = refused(lambda: rt.check_file(bad2, prompts2))
    assert why and 'u or h id' in why, why


def p_dirty_scan_and_stale_files(tmp):
    assert refused(lambda: built(Path(tmp) / 'a', scan={'held_out_ids_u_h': ['x']}))
    assert refused(lambda: built(Path(tmp) / 'b', scan={'twelve_word_runs_with_u_h_texts': ['x']}))
    assert refused(lambda: built(Path(tmp) / 'c', scan={'unused_entries': ['A001']}))
    folder = examples_folder(Path(tmp) / 'd', fixture_rows())
    (folder / 'judge.jsonl').write_text('{}\n', encoding='utf-8')            # changed after SCAN.json was written
    assert 'SCAN.json was written for' in (refused(lambda: rr.build_file(folder, held_folder(Path(tmp) / 'dh'), jury_system='x')) or '')
    rows = fixture_rows()
    held = held_folder(Path(tmp) / 'eh')
    text = json.loads((held / 'documents_2.json').read_text(encoding='utf-8'))['documents'][4]['text']
    rows['writer'][1]['user'] = 'quoted: ' + text                                   # twelve words of a held-out text
    assert refused(lambda: rr.build_file(examples_folder(Path(tmp) / 'e', rows), held, jury_system='x')), 'a held-out text run was taken'


def p_set_aside(tmp):
    value, _ = p_pending_and_form(Path(tmp) / 'one')
    again, _ = built(Path(tmp) / 'two')
    for role in rr.FILES:
        a = value['roles'][role]['rows']
        aside = {r['doc'] for r in a if r['held_aside']}
        assert 2 <= len(aside) < len({r['doc'] for r in a}), (role, aside)
        assert all(r['held_aside'] == (r['doc'] in aside) for r in a)
    one, two = built(Path(tmp) / 'three')[0], again
    assert [r['held_aside'] for r in one['roles']['jury']['rows']] == [r['held_aside'] for r in two['roles']['jury']['rows']]
    assert rr.set_aside(['a', 'b', 'c'], 7, 5, 2) == rr.set_aside(['c', 'b', 'a'], 7, 5, 2) and len(rr.set_aside(['a', 'b', 'c'], 7, 5, 2)) == 2


def p_soft_kept(tmp):
    rows = fixture_rows()
    rows['judge'][1]['soft'] = True
    value, _ = built(tmp, rows)
    assert sum(r['soft'] for r in value['roles']['judge']['rows']) == 1 and len(value['roles']['judge']['rows']) == 14


def p_encoder(tmp):
    tok = Tok()
    plain = {'id': 'a', 'user': 'hello', 'target': 'ANSWER 1'}
    assert rt.encode(tok, plain, 4096) == ta.encode(tok, plain, 4096), 'a row with no system turn is not the writer run\'s encoding'
    sys_row = dict(plain, system='SYS')
    got = rt.encode(tok, sys_row, 4096)
    assert got['input_ids'][0] == 1000 and got['prompt_tokens'] == len(tok.apply_chat_template(
        [{'role': 'system', 'content': 'SYS'}, {'role': 'user', 'content': 'hello'}], add_generation_prompt=True))
    assert all(x == -100 for x in got['labels'][:got['prompt_tokens']]) and got['labels'][-1] == EOS
    assert rt.encode(tok, plain, 5) is None, 'a row over the limit is not left out'
    assert refused(lambda: rt.encoder(tok, plain, 5)), 'the strict encoder cut a row'


class Model:
    config = type('C', (), {'use_cache': True})()


def fake_train(value, folder, tok, model, torch, encoder=None, emit=print, **_):
    ids = [encoder(tok, r, value['recipe']['max_tokens'])['id'] for r in value['rows']]
    assert ids == [r['id'] for r in value['rows']]
    fake_train.seen.append((value['base']['model_id'], len(value['rows']), value['recipe']['max_train_seconds']))
    return {'passes': [{'pass': 0, 'loss': 2.0}, {'pass': 1, 'loss': 1.5}], 'best_pass': 1, 'updates': 3, 'stopped': 'every pass done',
            'seconds': 1.5, 'loss_weighting': 'per_row',
            'adapter': {'path': str(Path(folder) / 'adapter'), 'weights_sha256': 'w' * 64, 'config_sha256': 'c' * 64}}


fake_train.seen = []


def p_main_runs_roles_in_order(tmp):
    value, prompts = built(Path(tmp) / 'b')
    work = Path(tmp) / 'run'
    (work / 'code').mkdir(parents=True)
    (work / 'prompts.json').write_text(json.dumps({**prompts, 'prompts': [
        dict(p, user_sha256=rr.sha(p['user'])) for p in prompts['prompts']]}), encoding='utf-8')
    (work / 'training_roles.json').write_text(json.dumps(value), encoding='utf-8')
    out = work / 'out'
    out.mkdir()
    loads, freed, lines = [], [], []
    fake_train.seen.clear()

    def load(body, role):
        loads.append(role)
        return Tok(), Model(), None

    argv = ['--run', str(work), '--prompts', str(work / 'prompts.json'), '--out', str(out)]
    code = rt.main(argv, setup=lambda a, pin: None, load=load, train=fake_train, free=lambda m, t: freed.append(1),
                   emit=lambda *x, **k: lines.append(x[0]))
    assert code == 0 and loads == list(rr.FILES) == [s for s in loads] and len(freed) == 4
    items = [x for x in lines if x.startswith('SHIMMER_ITEM ')]
    assert len(items) == 4 and [json.loads(x[len('SHIMMER_ITEM '):])['id'] for x in items] == ['role-' + r for r in rr.FILES]
    record = json.loads((out / 'roles_record.json').read_text(encoding='utf-8'))
    assert record['schema'] == rt.RESULT_SCHEMA and record['training_file_sha256'] == value['sha256'] and record['reads_locked'] == 'D-1586'
    for role in rr.FILES:
        got = record['roles'][role]
        assert got['rows_used_to_learn'] + got['rows_set_aside'] == len(value['roles'][role]['rows']) and got['rows_left_out_over_length'] == []
        assert got['loss_per_pass'] == [{'pass': 0, 'loss_set_aside': 2.0}, {'pass': 1, 'loss_set_aside': 1.5}] and got['best_pass'] == 1
        assert got['adapter'] == {'weights_sha256': 'w' * 64, 'config_sha256': 'c' * 64}
        assert got['base']['model_id'] == value['roles'][role]['base']['model_id']
    assert [s[0] for s in fake_train.seen] == [value['roles'][r]['base']['model_id'] for r in rr.FILES], 'a role was trained on another role\'s base'
    # --first 2 trains the first two roles only: the pod's count of SHIMMER_ITEM lines is the count it asked for
    out2 = work / 'out2'
    out2.mkdir()
    lines.clear()
    rt.main(argv[:5] + [str(out2), '--first', '2'], setup=lambda a, pin: None, load=load, train=fake_train, free=lambda m, t: None,
            emit=lambda *x, **k: lines.append(x[0]))
    assert len([x for x in lines if x.startswith('SHIMMER_ITEM ')]) == 2 and list(json.loads((out2 / 'roles_record.json').read_text())['roles']) == ['checker', 'writer']
    return value


def p_over_length_listed(tmp):
    value = built(Path(tmp) / 'x')[0]
    body = dict(value['roles']['writer'], sha256=value['sha256'])
    body['rows'] = [dict(r) for r in body['rows']]
    body['rows'][0]['user'] = 'x' * 5000                     # over max_tokens in the fake tokenizer (one token a character)
    body['recipe'] = dict(body['recipe'], max_tokens=1000)
    fake_train.seen.clear()
    got = rt.train_role('writer', body, Path(tmp) / 'f', Tok(), Model(), None, train=fake_train, emit=lambda *a, **k: None)
    assert got['rows_left_out_over_length'] == [body['rows'][0]['id']] and fake_train.seen[0][1] == len(body['rows']) - 1


def p_base_and_lock(tmp):
    value, prompts = p_pending_and_form(Path(tmp) / 'a')
    for name, change in (('base', lambda v: v['roles']['jury']['base'].__setitem__('revision', '0' * 40)),
                         ('reads_locked', lambda v: v.__setitem__('reads_locked', 'D-1')),
                         ('pending', lambda v: v['roles']['writer']['rows'][0].__setitem__('target', '<pending reason>')),
                         ('twice', lambda v: v['roles']['checker']['rows'].append(dict(v['roles']['checker']['rows'][0]))),
                         ('no aside', lambda v: [r.__setitem__('held_aside', False) for r in v['roles']['judge']['rows']]),
                         ('no entry', lambda v: v['roles']['judge']['rows'][0].__setitem__('entries', [])),
                         ('dirty scan', lambda v: v['scan'].__setitem__('held_out_ids_u_h', ['x']))):
        bad = copy.deepcopy(value)
        change(bad)
        bad.pop('sha256')
        bad['sha256'] = rt.digest(bad)
        assert refused(lambda: rt.check_file(bad, dict(prompts, form_sha256=bad['sha256']))), '%s was not refused' % name
    assert refused(lambda: rt.check_file(value, dict(prompts, form_sha256='0' * 64))), 'the prompts of another file passed'


def p_bases_from_config(tmp):
    got = rt.role_bases()
    assert set(got) == set(rr.FILES) and got['judge']['model_id'] == got['jury']['model_id'] and len({v['model_id'] for v in got.values()}) == 3
    assert all(v['revision'] and v['files'] for v in got.values())
    assert got['writer']['model_id'] != got['checker']['model_id']


def p_job_in_config(tmp):
    cfg = rr.settings()['roles']
    assert cfg['job']['minutes'] >= 100 and 0 < cfg['job']['max_cost_usd'] <= 3.0 and set(cfg['max_train_seconds']) == set(rr.FILES)
    assert rr.over_package({'cost_cap_usd': cfg['job']['max_cost_usd']}) is None and rr.over_package({'cost_cap_usd': 99.0})
    assert 'rp_roles.py' not in ''.join(rr.CODE) and 'tools/runpod_jobs/pod_roles.py' == rr.CODE[0] and 'tools/runpod_jobs/roles_train.py' in rr.CODE


def p_writer_path_unchanged(tmp):
    import inspect
    sig = inspect.signature(ta.train)
    assert sig.parameters['encoder'].default is None, 'the writer run must keep encode() as its default encoder'
    src = inspect.getsource(ta.train)
    assert 'encoder = encoder or encode' in src


def main():
    proofs = [v for k, v in sorted(globals().items()) if k.startswith('p_')]
    failed = 0
    for proof in proofs:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    proof(tmp)
                print('ok   %s' % proof.__name__)
            except BaseException:
                failed += 1
                print('FAIL %s\n%s' % (proof.__name__, traceback.format_exc()))
    print('%d proofs, %d failed' % (len(proofs), failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
