"""Fixture proof of place_c20_score.py: fake fetched results folders and a temporary lead_to_S; nothing real is
read or written. Checks: the dry run writes nothing; the placement copies the pass folders byte for byte with a manifest
whose digests hold, fills every TO_FILL, cuts the notes; refusals for a second placement, a duplicate light item, an
unexpected light item, a FAIL gate, a gate of another commit, a changed tool and a bad decision id.

    py -3.12 -X utf8 test_c20_place_score.py
"""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import place_c20_score as ps  # noqa: E402

C2 = 'ce57a0e1d8b229113a25f340c08db8f779a8d90a'


def H(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def results(root, items):
    for c in items:
        d = root / 'evidence' / c / 'B1' / 'b1' / 'nval40' / 'audit' / 'model_replies'
        d.mkdir(parents=True)
        (d / 'r1.json').write_text('{"reply": {"text": "x%s"}}' % c, encoding='utf-8')
        (root / 'evidence' / c / 'B1' / 'b1' / 'nval40' / 'local_answers.json').write_text('[]', encoding='utf-8')
    return root


def call(args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = ps.main(args)
    return code, buf.getvalue()


def main():
    res = []
    with tempfile.TemporaryDirectory(prefix='c20ps_') as t:
        t = Path(t)
        r1 = results(t / 'r1', ['c01', 'c02'])
        r2 = results(t / 'r2', ['c03'])
        gate = t / 'SMOKE_GATE.json'
        gate.write_text(json.dumps({'schema': 'nd36c2-smoke-gate-v1', 'commit': C2, 'status': 'PASS'}), encoding='utf-8')
        xfer = t / 'lead_to_S'
        (xfer / 'gen').mkdir(parents=True)
        base = ['--c2', C2, '--ids-sha256', 'a' * 64, '--handback-sha256', 'b' * 64, '--kept-sha256', 'c' * 64,
                '--decision', 'D-1340', '--results', str(r1), '--results', str(r2), '--smoke-gate', str(gate),
                '--expect-items', 'c01,c02,c03,c04', '--expect-compose-sha256', H(HERE / 'c20_compose.py'),
                '--expect-paired-sha256', H(HERE / 'c20_paired.py'),
                '--expect-request-sha256', H(HERE / ps.REQUEST), '--xfer', str(xfer)]
        code, out = call(base + ['--dry-run'])
        res.append(('dry run exit 0, nothing written, c04 printed absent',
                    code == 0 and not (xfer / 'gen' / 'C20_SCORE').exists() and 'absent 1 (c04)' in out))
        code, out = call(base)
        tgt = xfer / 'gen' / 'C20_SCORE'
        res.append(('placement exit 0', code == 0))
        if code != 0:
            print(out)
            return 1
        man = json.loads((tgt / 'COPY_MANIFEST.json').read_text(encoding='utf-8'))
        ok = man['schema'] == 'c20-copy-v1' and len(man['files']) == 6 and all(
            H(tgt / k) == v['sha256'] and (tgt / k).stat().st_size == v['bytes'] for k, v in man['files'].items())
        res.append(('six run files copied, manifest digests and sizes hold', ok))
        src = r1 / 'evidence' / 'c01' / 'B1' / 'b1' / 'nval40' / 'audit' / 'model_replies' / 'r1.json'
        res.append(('byte for byte copy', H(src) == H(tgt / 'runs' / 'c01' / 'audit' / 'model_replies' / 'r1.json')))
        req = (tgt / ps.REQUEST).read_text(encoding='utf-8')
        res.append(('request filled, notes cut, manifest digest in it',
                    'TO_FILL' not in req and 'Notes for the lead' not in req and H(tgt / 'COPY_MANIFEST.json') in req
                    and H(gate) in req and C2 in req and 'D-1340' in req))
        res.append(('tools and gate placed unchanged', H(tgt / 'c20_compose.py') == H(HERE / 'c20_compose.py')
                    and H(tgt / 'SMOKE_GATE.json') == H(gate)))
        code, out = call(base)
        res.append(('second placement refused', code == 2 and 'exists already' in out))
        shutil.rmtree(tgt)
        dup = results(t / 'r3', ['c02'])
        code, out = call(base + ['--results', str(dup)])
        res.append(('duplicate light item refused', code == 2 and 'c02 has a pass folder in 2' in out))
        code, out = call([x if x != 'c01,c02,c03,c04' else 'c01,c02' for x in base])
        res.append(('light item outside --expect-items refused', code == 2 and 'outside --expect-items' in out))
        for name, body in (('fail', {'schema': 'nd36c2-smoke-gate-v1', 'commit': C2, 'status': 'FAIL'}),
                           ('other', {'schema': 'nd36c2-smoke-gate-v1', 'commit': 'f' * 40, 'status': 'PASS'})):
            g = t / ('gate_%s.json' % name)
            g.write_text(json.dumps(body), encoding='utf-8')
            code, out = call([str(g) if x == str(gate) else x for x in base])
            res.append(('gate %s refused' % name, code == 2 and not tgt.exists()))
        code, out = call([('0' * 64) if x == H(HERE / 'c20_paired.py') else x for x in base])
        res.append(('changed tool refused', code == 2 and 'c20_paired.py is not the recorded one' in out))
        code, out = call(['D-x' if x == 'D-1340' else x for x in base])
        res.append(('bad decision id refused', code == 2 and '--decision' in out))
    bad = [n for n, ok in res if not ok]
    for n, ok in res:
        print('%s %s' % ('PASS' if ok else 'FAIL', n))
    print('%d/%d checks passed' % (len(res) - len(bad), len(res)))
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
