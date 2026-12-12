#!/usr/bin/env python3
"""The pod's side of the small training run (rp_train.py is the laptop's): pod_tier0.py's run, with its machine checks,
pinned packages and pinned weights, and train_ask.py in place of tier0_ask.py. Standard library only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_tier0 as t0  # noqa: E402

if __name__ == '__main__':
    sys.exit(t0.main(script='train_ask.py'))
