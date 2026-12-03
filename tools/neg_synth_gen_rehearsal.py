"""Laptop-side rehearsal of the generation trial's whole path with a fake model (D-972, L-19): N synthetic fixture
cards are built into a pass file, run through the replay pass as the runner calls it, read back, and assembled, with
the gate's own fixture helpers (tools/neg_synth_gen_checks.py). Counts only, never a real card. Run by
tools/loop/sealed_rehearsal.py from a folder holding a commit's sealed file list.

    py -3.12 -I -X utf8 tools/neg_synth_gen_rehearsal.py [N]
    py -3.12 -I -X utf8 tools/neg_synth_gen_rehearsal.py 6 small

With the word `small` the rehearsal is the small-call smoke's (D-999, D-1003): six fixture cards with distinct subjects
are built into the two stage prompts files (stage first: item 1; stage rest: items 2 to 6, each file holding only its
own items, call_mode small_calls), each is run through the replay pass's own main with a fake model and no SHIMMER_
variable, counted by the runner's replay_observation (one row per item, the first call under the prompt id, the audit
rows extra), read back, and the two read folders are measured pooled.
"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / 'tools'), str(ROOT / 'scripts'), str(ROOT / 'benchmark' / 'baselines')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import neg_synth_gen_checks as g  # noqa: E402
import ordinary_final_run as runner  # noqa: E402


def rehearse(n):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = [g._card(seed) for seed in range(1, n + 1)]
        prompts = tmp / 'work' / 'gen_pass_prompts.json'
        value = g.build(cards, prompts)
        code, archive, folder, stdout = g.run_pass(prompts, tmp / 'run', g.fake_generate(cards))
        seen = runner.replay_observation(folder, value['prompt_count'], ['sdpa'])
        record = g.ngen.read_pass(prompts, archive, tmp / 'read')
        accepted = 0
        for c in cards:
            card_file = tmp / (c['item_id'] + '.card.json')
            g.ns._write_json(card_file, c)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                g.ns.main(['assemble', '--set', g.SET, '--card', str(card_file),
                           '--prompt', str(tmp / 'read' / (c['item_id'] + '.prompt.md')),
                           '--reply', str(tmp / 'read' / (c['item_id'] + '.reply.txt')),
                           '--set-dir', str(tmp / 'sets' / g.SET),
                           '--generator-family', record['assemble']['generator_family'],
                           '--model-id', record['assemble']['model_id'], '--decoding', record['assemble']['decoding']])
            accepted += buf.getvalue().startswith('accepted')
        leaked = sum(c['item_id'] in stdout for c in cards)
        return {'cards': len(cards), 'prompts': value['prompt_count'], 'exit': code,
                'reply_records': seen['reply_records'], 'items': seen['items'], 'summary': seen['summary_written'],
                'read': len(record['items']), 'assembled': accepted, 'ids_in_stdout': leaked}


def rehearse_small(n=6):
    """The small-call smoke's two stage passes, counts only (see the module's docstring)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = [g._card(seed) for seed in g.SMOKE_SEEDS][:n]
        ordered = sorted(cards, key=lambda c: c['seed'])
        stages, reads = {}, []
        for stage in ('first', 'rest'):
            (tmp / stage).mkdir()
            path = tmp / stage / 'gen_pass_prompts.json'
            value = g.ngen.build_pass(cards, g.PREREG, path, g.CFG, n, stage, 'small_calls')
            code, out, m, stdout = g._run_small_pass(tmp / stage, path, g.FakeEngine(ordered))
            seen = runner.replay_observation(out, value['prompt_count'], ['sdpa'])
            record = g.ngen.read_pass(path, out, tmp / ('read_' + stage), 'c' * 64)
            reads.append(tmp / ('read_' + stage))
            stages[stage] = {'prompts': value['prompt_count'], 'mode': value['small_calls']['call_mode'],
                             'file_stage': value['small_calls']['stage'], 'exit': code,
                             'sealer_count': len(g.replay_prompts.load_prompts(path)),
                             'items': seen['items'], 'reply_records': seen['reply_records'],
                             'derived': seen['derived'], 'missing': seen['items_without_one_record'],
                             'summary': seen['summary_written'], 'read': len(record['items']),
                             'ids': sorted(p['item_id'] for p in value['prompts']),
                             'ids_in_stdout': sum(c['item_id'] in stdout for c in cards)}
        measured = g.ngen.measure(reads)
        return {'cards': len(cards), 'stages': stages, 'items_measured': measured['items'],
                'complete': measured['complete'], 'verdict': measured['verdict']}


def main_small(n):
    r = rehearse_small(n)
    a, b = r['stages']['first'], r['stages']['rest']
    ok = (a['prompts'] == 1 and b['prompts'] == n - 1 and not set(a['ids']) & set(b['ids'])
          and len(set(a['ids']) | set(b['ids'])) == n
          and all(x['mode'] == 'small_calls' and x['exit'] == 0 and x['sealer_count'] == x['prompts']
                  and x['reply_records'] == x['items'] == x['prompts'] + x['derived'] and x['derived'] > 0
                  and not x['missing'] and x['summary'] and x['read'] == x['prompts'] and x['ids_in_stdout'] == 0
                  for x in (a, b))
          and a['file_stage'] == 'first' and b['file_stage'] == 'rest'
          and r['items_measured'] == n and r['complete'] and r['verdict'] == 'continue')
    print('REHEARSAL %s small cards %d; stage first prompts %d, reply records %d of %d (derived %d); stage rest prompts '
          '%d, reply records %d of %d (derived %d); read %d and %d; measured %d of %d, verdict %s (fake model, small '
          'calls); item ids in stdout %d'
          % ('PASS' if ok else 'FAIL', r['cards'], a['prompts'], a['reply_records'], a['items'], a['derived'],
             b['prompts'], b['reply_records'], b['items'], b['derived'], a['read'], b['read'], r['items_measured'], n,
             r['verdict'], a['ids_in_stdout'] + b['ids_in_stdout']))
    return 0 if ok else 1


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    if len(sys.argv) > 2 and sys.argv[2] == 'small':
        sys.exit(main_small(n))
    r = rehearse(n)
    ok = (r['prompts'] == n and r['exit'] == 0 and r['reply_records'] == r['items'] == n and r['summary']
          and r['read'] == n and r['assembled'] == n and r['ids_in_stdout'] == 0)
    print('REHEARSAL %s cards %d; prompts %d; pass exit %s; reply records %s of %s; summary %s; read %d; '
          'assembled %d of %d (fake model, well-formed replies); item ids in stdout %d'
          % ('PASS' if ok else 'FAIL', r['cards'], r['prompts'], r['exit'], r['reply_records'], r['items'],
             r['summary'], r['read'], r['assembled'], r['cards'], r['ids_in_stdout']))
    sys.exit(0 if ok else 1)
