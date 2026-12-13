#!/usr/bin/env python3
"""The roles training on the pod: pod_tier0.py's admission and door, with roles_train.py as the script."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pod_tier0 as t0  # noqa: E402

if __name__ == '__main__':
    sys.exit(t0.main(script='roles_train.py'))
