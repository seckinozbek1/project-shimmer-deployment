"""Executed proofs of G-20261213-1410 points 1, 2 and 4 (D-1616, D-1617), on temp folders only.

1. inbox_wait returns at once on an unread entry, also with a BOM and CRLF (the bug of 13 Dec 14:10).
2. alert_push wakes once for a lead wait over 30 minutes with 'waiting for <what> since <time>', not again
   inside 120 minutes, again after; not at all under 30 minutes.
4. a restart request over 30 minutes old with no STOP_ALLOWED makes inbox_wait print the carry-on line and
   expires the request; with STOP_ALLOWED it does not.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import alert_push as ap  # noqa: E402
import lead_waiting as lw  # noqa: E402

WAIT = ROOT / 'docs' / 'loop' / 'private' / 'inbox_wait.py'
TZ = dt.timezone(dt.timedelta(hours=3))


def run_wait(root, *extra):
    env = dict(os.environ, INBOX_WAIT_ROOT=str(root))
    done = subprocess.run([sys.executable, '-X', 'utf8', str(WAIT), '--seconds', '1', '--step', '0.2', *extra],
                          capture_output=True, text=True, encoding='utf-8', env=env, timeout=60)
    return done.stdout


class Checks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.priv = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_1_unread_entry_ends_the_wait_with_bom_and_crlf(self):
        text = '﻿# Inbox\r\n\r\n## G-1 | new order | Supervisor 14:10\r\nDo it.\r\n\r\n## G-0 | old\r\nRead: x\r\n'
        (self.priv / 'SUPERVISOR_INBOX.md').write_bytes(text.encode('utf-8'))
        out = run_wait(self.priv)
        self.assertIn('1 unread entry', out)
        self.assertIn('G-1', out)
        self.assertNotIn('G-0 |', out)

    def cfg(self):
        return {'state_file': 's.json', 'panel_feed': 'f.json', 'panel_status': 'p.json', 'wake_log': 'w.md',
                'feed_lines': 5, 'first_run_hours': 24, 'recheck_min': 15, 'seen_keep': 10,
                'emergency': {'trigger_id': 't', 'heartbeat_file': 'hb.txt', 'loop_down_min': 30,
                              'wake_max_age_min': 60, 'cooldown_min': 180, 'lead_waiting_min': 30,
                              'cooldown_min_by_kind': {'lead_waiting': 120}, 'money_patterns': [],
                              'data_loss_patterns': [], 'exclude_patterns': []}}

    def test_2_a_wait_over_30_minutes_wakes_once_then_every_2_hours(self):
        t0 = dt.datetime(2026, 12, 13, 2, 25, tzinfo=TZ)
        (self.priv / 'LOOP_STATE.md').write_text('- Status: DONE\n')   # loop_down off: only this kind
        lw.set_marker('STOP_ALLOWED from Seckin', private=self.priv, now=t0)
        texts = []

        def waker(text, trig):
            texts.append(text)
            return True, 'ok'

        def at(minutes):
            now = t0 + dt.timedelta(minutes=minutes)
            return ap.run(now=now, cfg=self.cfg(), private=self.priv, waker=waker, alert=lambda *a, **k: None,
                          wake_log=False)
        at(20)
        self.assertEqual(texts, [])
        at(31)
        self.assertEqual(len(texts), 1)
        self.assertIn('waiting for STOP_ALLOWED from Seckin since 2026-12-13 02:25', texts[0])
        at(100)
        self.assertEqual(len(texts), 1)
        at(31 + 121)
        self.assertEqual(len(texts), 2)
        lw.clear_marker(private=self.priv)
        at(31 + 300)
        self.assertEqual(len(texts), 2)

    def test_2b_a_second_set_for_the_same_wait_keeps_its_clock(self):
        t0 = dt.datetime(2026, 12, 13, 2, 25, tzinfo=TZ)
        lw.set_marker('a pod', private=self.priv, now=t0)
        lw.set_marker('a pod', private=self.priv, now=t0 + dt.timedelta(minutes=50))
        self.assertTrue(lw.waiting(private=self.priv, now=t0 + dt.timedelta(minutes=51))[0])

    def test_4_restart_request_never_blocks(self):
        old = dt.datetime.now().astimezone() - dt.timedelta(minutes=31)
        lw.request_restart('compaction', private=self.priv, now=old)
        (self.priv / 'STOP_ALLOWED').write_text('x')
        self.assertIsNone(lw.restart_overdue(private=self.priv, expire=False))
        (self.priv / 'STOP_ALLOWED').unlink()
        out = run_wait(self.priv)
        self.assertIn('carry on in this session now', out)
        self.assertTrue((self.priv / lw.RESTART_EXPIRED).exists())
        self.assertFalse((self.priv / lw.RESTART).exists())
        self.assertIsNone(lw.read_marker(private=self.priv))
        self.assertNotIn('carry on', run_wait(self.priv))

    def test_3_the_wait_names_what_goes_on_meanwhile(self):
        out = run_wait(self.priv, '--waiting-for', 'smoke-4', '--meanwhile', 'G3 runs', '--meanwhile', 'G4 GO')
        self.assertIn('Waiting for smoke-4 since', out)
        self.assertIn('G3 runs; G4 GO', out)
        self.assertEqual(json.loads((self.priv / 'LEAD_WAITING.json').read_text(encoding='utf-8'))['for'], 'smoke-4')


if __name__ == '__main__':
    unittest.main(verbosity=2)
