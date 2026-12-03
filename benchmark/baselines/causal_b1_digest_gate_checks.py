"""Checks of causal_b1_digest_gate.py on invented fixtures (tiny fake run trees in a temp folder).

(1) a tree whose computed digest equals --expect passes; (2) a wrong digest is refused; (3) the comparison
neutralised by a monkeypatch, the wrong digest passes (the refusal rests on that comparison alone); (4) restored,
the wrong digest is refused again. The expected digest is computed here by hand from the documented list form,
independently of the digest script. Output is checked to hold no fixture content.

    py -3.12 -X utf8 benchmark/baselines/causal_b1_digest_gate_checks.py [--digest-script PATH]
"""
import contextlib
import hashlib
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import causal_b1_digest_gate as gate  # noqa: E402

MARK = 'FIXTURE-CONTENT-MARK'


def build(root):
    """Two invented run folders; returns ({machine: folder}, expected list_sha256)."""
    files = {
        'm1': {'cs_a/replay/replay_measurement.json': '{"n": 1, "m": "%s"}' % MARK,
               'cs_a/replay/audit/model_replies/r0001.json': '{"reply": "%s one"}' % MARK,
               'run_result.json': '{"ok": true}'},
        'm2': {'cs_b/replay/audit/model_replies/r0001.json': '{"reply": "%s two"}' % MARK,
               'cs_b/replay/replay_measurement.json': '{"n": 2}'},
    }
    runs, rows = {}, []
    for machine, tree in files.items():
        folder = os.path.join(root, 'run_' + machine)
        for rel, text in tree.items():
            p = os.path.join(folder, 'results', *rel.split('/'))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            data = text.encode('utf-8')
            with open(p, 'wb') as f:
                f.write(data)
            rows.append(('%s/results/%s' % (machine, rel), hashlib.sha256(data).hexdigest(), len(data)))
        with open(os.path.join(folder, 'plan.json'), 'wb') as f:
            f.write(b'{}')
        runs[machine] = folder
    rows.sort(key=lambda r: r[0])
    text = ''.join('%s\t%s\t%d\n' % r for r in rows).encode('utf-8')
    return runs, hashlib.sha256(text).hexdigest()


def run(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = gate.main(args)
    out = buf.getvalue()
    if MARK in out:
        raise SystemExit('FAIL: the gate printed fixture content')
    return code, out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    script = argv[argv.index('--digest-script') + 1] if '--digest-script' in argv else gate.default_script()
    results = []
    with tempfile.TemporaryDirectory(prefix='causal_gate_fx_') as tmp:
        runs, good = build(tmp)
        wrong = hashlib.sha256(b'not the recorded list').hexdigest()
        base = ['--digest-script', script] + sum((['--run', '%s=%s' % kv] for kv in sorted(runs.items())), [])

        code, out = run(base + ['--expect', good])
        results.append(('1 matching digest passes', code == 0 and ('list_sha256 %s' % good) in out))

        code, out = run(base + ['--expect', wrong])
        results.append(('2 wrong digest refused', code == 2 and out.startswith('refused:')))

        original = gate.digest_ok
        gate.digest_ok = lambda got, expect: True
        try:
            code, out = run(base + ['--expect', wrong])
        finally:
            gate.digest_ok = original
        # The neutralised gate must let the wrong digest through: proof that the comparison is what refuses.
        results.append(('3 neutralised: wrong digest passes (detected)', code == 0))

        code, out = run(base + ['--expect', wrong])
        results.append(('4 restored: wrong digest refused again', code == 2 and out.startswith('refused:')))

        code, out = run(base)
        results.append(('5 default constant refuses the fixture', code == 2 and gate.EXPECTED in out))

    bad = [n for n, ok in results if not ok]
    for n, ok in results:
        print('%s %s' % ('PASS' if ok else 'FAIL', n))
    print('%d of %d clean' % (len(results) - len(bad), len(results)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
