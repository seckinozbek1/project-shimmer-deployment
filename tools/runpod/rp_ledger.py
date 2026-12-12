#!/usr/bin/env python3
"""Open the RunPod ledger, once, on purpose. Until then, and whenever it is missing, every launch is refused.

    py -3.12 -X utf8 tools/runpod/rp_ledger.py --spent-so-far USD [--execute]

--spent-so-far is what Shimmer itself spent on RunPod before this ledger: the limit counts only Shimmer's spend, and
the account also serves the owner's other work (10 December 2026).
Refuses when a ledger or its mark exists: a lost ledger is restored from the backup, not opened again.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402


def open_ledger(ctx, usd):
    usd = core.number(usd)
    with core.ledger_lock(ctx):
        if ctx.ledger.exists() or ctx.mark.exists():
            raise core.Refused('a RunPod ledger, or the mark of one, exists already')
        core.append(ctx, 'opened', 'opened', usd=usd)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Open the RunPod ledger, once')
    ap.add_argument('--spent-so-far', type=float, required=True)
    ap.add_argument('--execute', action='store_true')
    a = ap.parse_args(argv)
    if not a.execute:
        print('dry run: would open the ledger with %.2f USD already spent' % a.spent_so_far)
        return core.OK
    try:
        open_ledger(core.Ctx(), a.spent_so_far)
    except (core.Refused, ValueError) as exc:
        print('refused: %s' % exc)
        return core.REFUSED
    print('opened')
    return core.OK


if __name__ == '__main__':
    sys.exit(main())
