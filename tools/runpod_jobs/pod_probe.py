#!/usr/bin/env python3
"""The pod's side of the Tier 0 development probe (rp_probe.py is the laptop's): pod_tier0.py's run, its machine checks,
pinned packages and weights unchanged, with probe_ask.py in place of tier0_ask.py and one more stage, `arms`, that lays
each saved adapter out from the door's store, both files held to the SHA-256 prompts.json names. Standard library only.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pod_tier0 as t0  # noqa: E402

FILES = (('weights_sha256', 'adapter_model.safetensors'), ('config_sha256', 'adapter_config.json'))


def lay_arms(run, package, volume):
    """run/adapters/<arm>/ with the two adapter files of every arm that has one, copied from the store and checked."""
    value = t0.lr.read(Path(package) / 'input' / 'prompts.json')
    store = Path(volume) / 'light' / 'frozen'
    for arm in value['arms']:
        if arm.get('adapter') is None:
            continue
        home = Path(run) / 'adapters' / arm['name']
        home.mkdir(parents=True)
        for key, name in FILES:
            sha = arm['adapter'][key]
            t0.lr.refuse((store / sha).is_file(), 'arms: an adapter file of %s did not come with the launch' % arm['name'])
            shutil.copyfile(store / sha, home / name)
            t0.lr.refuse(t0.lr.sha_file(home / name) == sha, 'arms: an adapter file of %s is not the one named' % arm['name'])
    return len(value['arms'])


if __name__ == '__main__':
    sys.exit(t0.main(script='probe_ask.py', more=[('arms', lay_arms)]))
