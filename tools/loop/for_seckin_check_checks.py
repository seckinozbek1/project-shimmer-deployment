#!/usr/bin/env python3
"""Proofs for tools/loop/for_seckin_check.py (G-20261212-1300 item 7), on invented FOR_SECKIN text in a temporary
directory. Each proof is run as built (passes), neutralised (must fail), restored and run again (passes).

  cutoff_and_fields   an entry from the cut-off on without a weekly percent or without an hourly rate is refused,
                      naming it; one with both ("yüzde 75" or "%75", "saatte yaklaşık 2,7 puan" or "puan/saat") is
                      not; an entry before the cut-off is never judged
  exit_codes          the command exits 1 on a refusal, 0 when clean, 2 when the file cannot be read
  (a bare "puan/saat", a lone percent sign, a URL escape and an unreadable heading date are each refused)
  watchdog_error      a for_seckin_check that raises, or a sync, handback or promise check that raised, writes an ALERT line
  watchdog_alert      the mechanism watchdog's hook writes an ALERT.md line for a refusal and none when clean
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import for_seckin_check as fc  # noqa: E402

CFG = json.loads((HERE.parents[1] / 'config' / 'for_seckin_check.json').read_text(encoding='utf-8'))
FULL = '- **Kullanım:** Haftalık kullanım yüzde 75, hız saatte yaklaşık 2,7 puan.\n'
TEXT = ('## 2026-12-12 14:00 +03:00 Bilgi: eksik yok (D-1)\n\n' + FULL + '\n---\n'
        '## 2026-12-12 13:30 +03:00 Bilgi: yüzde yok (D-2)\n\n- hız saatte 3 puan\n\n---\n'
        '## 2026-12-12 13:20 +0300 Bilgi: hız yok (D-3)\n\n- %75 kullanıldı\n\n---\n'
        '## 2026-12-12 13:15 +03:00 Bilgi: ikisi de yok (D-4)\n\n- metin\n\n---\n'
        '## 2026-12-12 13:12 +03:00 Bilgi: kısa biçim (D-5)\n\n- %75, 2,7 puan/saat\n\n---\n'
        '## 2026-12-12 13:09 +03:00 Bilgi: eski kayıt (D-6)\n\n- metin\n\n---\n'
        '## 2026-12-12 13:40 +03:00 Bilgi: yalın puan/saat (D-7)\n\n- yüzde 75 ve puan/saat\n\n---\n'
        '## 2026-12-12 13:41 +03:00 Bilgi: yalın yüzde işareti (D-8)\n\n- % ve saatte 3 puan\n\n---\n'
        '## 2026-12-12 13:42 +03:00 Bilgi: adres kaçışı (D-9)\n\n- a%20b ve saatte 3 puan\n\n---\n'
        '## 2026-13-45 10:00 +03:00 Bilgi: bozuk tarih (D-10)\n\n- yüzde 75, saatte 3 puan\n')


def write(text):
    tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    path = Path(tmp.name) / 'FOR_SECKIN.md'
    path.write_text(text, encoding='utf-8')
    return tmp, path


def observe_cutoff_and_fields():
    return [(h[h.index('(D-'):], m) for h, m in fc.problems(TEXT, CFG)]


def expected_cutoff_and_fields():
    return [('(D-2)', 'no weekly usage percent'), ('(D-3)', 'no hourly rate'),
            ('(D-4)', 'no weekly usage percent, no hourly rate'), ('(D-7)', 'no hourly rate'),
            ('(D-8)', 'no weekly usage percent'), ('(D-9)', 'no weekly usage percent'),
            ('(D-10)', 'unreadable heading date')]


def neutralise_cutoff_and_fields():
    return patch.object(fc, 'entries', lambda text, cfg: [])


def observe_exit_codes():
    out = []
    cfg = HERE.parents[1] / 'config' / 'for_seckin_check.json'
    for text in (TEXT, '## 2026-12-12 14:00 +03:00 Bilgi: tamam\n\n' + FULL):
        tmp, path = write(text)
        with tmp, contextlib.redirect_stdout(io.StringIO()) as buf:
            code = fc.main(['--file', str(path), '--config', str(cfg)])
        out.append((code, len(buf.getvalue().splitlines()), buf.getvalue().splitlines()[0][:40]))
    with contextlib.redirect_stdout(io.StringIO()):
        out.append((fc.main(['--file', str(HERE / 'no_such_file.md')]),))
    return out


def expected_exit_codes():
    return [(1, 7, 'for_seckin_check: refused: 2026-12-12 13'), (0, 1, 'for_seckin_check: ok'), (2,)]


def neutralise_exit_codes():
    return patch.object(fc, 'problems', lambda text, cfg: [])


def observe_watchdog_alert():
    import mechanism_common as mc
    import mechanism_watchdog as wd
    out = []
    for text in (TEXT, FULL):
        tmp, path = write(text)
        with tmp:
            alerts = []
            orig = fc.check
            with patch.object(fc, 'check', lambda file=None, config=None: orig(path)), \
                    patch.object(mc, 'alert', lambda key, msg, every=0: alerts.append(msg) or True), \
                    patch.object(wd, 'check', lambda: {}), \
                    patch.object(mc, 'trace', lambda *a, **k: {}), \
                    patch.dict(sys.modules, {n: None for n in ('sync_watch', 'handback_watch', 'promise_watch')}), \
                    contextlib.redirect_stdout(io.StringIO()):
                try:
                    wd.main([])
                except Exception:  # noqa: BLE001 - the other hooks are not under test
                    pass
            out.append(sum('for_seckin_check: refused' in a for a in alerts))
    return out


STATE = {'raise': True}


def observe_watchdog_error():
    import mechanism_common as mc
    import mechanism_watchdog as wd
    alerts = []

    def boom(file=None, config=None):
        if STATE['raise']:
            raise RuntimeError('boom')
        return 0, ['for_seckin_check: ok']
    with patch.object(fc, 'check', boom), patch.object(mc, 'alert', lambda key, msg, every=0: alerts.append(msg) or True), \
            patch.object(wd, 'check', lambda: {}), patch.object(mc, 'trace', lambda *a, **k: {}), \
            patch.dict(sys.modules, {n: None for n in ('sync_watch', 'handback_watch', 'promise_watch')}), \
            contextlib.redirect_stdout(io.StringIO()):
        try:
            wd.main([])
        except Exception:  # noqa: BLE001 - the other hooks are not under test
            pass
    return (sum('for_seckin_check could not run' in a for a in alerts), sum('check raised' in a for a in alerts))


def expected_watchdog_error():
    return (1, 3)


def neutralise_watchdog_error():
    return patch.dict(STATE, {'raise': False})


def expected_watchdog_alert():
    return [1, 0]


def neutralise_watchdog_alert():
    return patch.object(fc, 'check', lambda file=None, config=None: (0, ['for_seckin_check: ok']))


PROOFS = ('cutoff_and_fields', 'exit_codes', 'watchdog_alert', 'watchdog_error')


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return 'raised %s' % type(exc).__name__


def run_all():
    done, space = [], globals()
    for name in PROOFS:
        observe, expected, neutralise = space['observe_' + name], space['expected_' + name], space['neutralise_' + name]
        try:
            first = observe()
            with neutralise():
                broken = caught(observe)
            again = observe()
        except Exception as exc:  # noqa: BLE001
            return 'FAIL', '%s: %s %s' % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return 'FAIL', '%s as built: %s' % (name, str(first)[:600])
        if broken == expected():
            return 'FAIL', '%s still passes when neutralised' % name
        if again != expected():
            return 'FAIL', '%s after restore: %s' % (name, str(again)[:400])
        done.append('%s (neutralised: %s)' % (name, str(broken)[:120]))
    return 'PASS', '%d proofs, each neutralise, fail, restore, pass: %s' % (len(done), '; '.join(done))


if __name__ == '__main__':
    status, detail = run_all()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
