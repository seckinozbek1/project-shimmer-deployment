"""The B1 replies digest gate of the causal Shimmer pass (prereg CAUSAL_LOCAL_ARMS_PREREG_20261202.md, note of
3 December 2026, fix B4; pass steps item O7).

Given the B1 pass's run folders (--run m1=PATH --run m2=PATH, as causal_b1_replies_digest.py takes them), this gate
recomputes the B1 replies list with the pinned digest script itself (external/s05/CAUSAL_B1/causal_b1_replies_digest.py,
SHA-256 477e71db...; loaded and called, its logic never copied here) and refuses unless the list's SHA-256 equals the
recorded value (EXPECTED below, or --expect). The rows adapter calls it before `compose`.

The digest script is found at --digest-script, else under the main checkout's external/ folder (tools/loop/
shared_paths.py: SHIMMER_MAIN_CHECKOUT, else the parent of git's common directory, else this checkout). It is loaded
only when its own bytes hash to PINNED_SCRIPT_SHA256.

Prints counts and digests only, never a reply's content. Exit 0 pass; 2 refused (a plain reason on one line).

    py -3.12 -X utf8 benchmark/baselines/causal_b1_digest_gate.py --run m1=<run folder> --run m2=<run folder>
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys

EXPECTED = 'afdb04201a97b349f7898f7806923ea10bec789b35ba94ba671e88c15b473526'
PINNED_SCRIPT_SHA256 = '477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38'
SCRIPT_REL = ('external', 's05', 'CAUSAL_B1', 'causal_b1_replies_digest.py')
HEX64 = re.compile(r'[0-9a-f]{64}')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


class Refused(Exception):
    pass


def file_sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def default_script():
    root = REPO
    sys.path.insert(0, os.path.join(REPO, 'tools', 'loop'))
    try:
        import shared_paths
        root = str(shared_paths.found(fallback=REPO)[0])
    except Exception as exc:  # a refused SHIMMER_MAIN_CHECKOUT is a refusal, not a guess
        raise Refused('the main checkout cannot be named (%s)' % exc)
    finally:
        sys.path.pop(0)
    return os.path.join(root, *SCRIPT_REL)


def load_digest(path):
    """The pinned digest module, loaded only when its bytes match the pin."""
    if not os.path.isfile(path) or os.path.islink(path):
        raise Refused('the digest script is not a plain file at %s' % path)
    got = file_sha(path)
    if got != PINNED_SCRIPT_SHA256:
        raise Refused('the digest script hashes %s, not the pinned %s' % (got, PINNED_SCRIPT_SHA256))
    spec = importlib.util.spec_from_file_location('causal_b1_replies_digest_pinned', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def digest_ok(got, expect):
    """The one comparison the gate rests on (the checks neutralise and restore exactly this)."""
    return got == expect


def gate(runs_args, expect=EXPECTED, script=None):
    """Returns the digest module's manifest when the recomputed list_sha256 equals `expect`; raises Refused."""
    if not HEX64.fullmatch(expect or ''):
        raise Refused('--expect is not a 64-character lowercase SHA-256')
    mod = load_digest(script or default_script())
    try:
        runs = mod.parse_runs(runs_args)
        _text, _replies, manifest = mod.compute(runs)
    except mod.Refused as r:
        raise Refused('the digest script refused: %s' % r)
    if not digest_ok(manifest['list_sha256'], expect):
        raise Refused('B1 replies list_sha256 %s is not the recorded %s' % (manifest['list_sha256'], expect))
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', action='append', required=True, help='machine=run folder (the one holding results/)')
    ap.add_argument('--expect', default=EXPECTED, help='the recorded list_sha256 (default: the D-1269 value)')
    ap.add_argument('--digest-script', default=None, help='the pinned causal_b1_replies_digest.py')
    a = ap.parse_args(argv)
    try:
        m = gate(a.run, a.expect, a.digest_script)
    except Refused as r:
        print('refused: %s' % r)
        return 2
    print('files %s; reply records %d' % (json.dumps(m['files'], sort_keys=True), m['reply_records']))
    print('list_sha256 %s' % m['list_sha256'])
    print('reply_records_list_sha256 %s' % m['reply_records_list_sha256'])
    print('pass: the B1 replies digest equals the recorded value')
    return 0


if __name__ == '__main__':
    sys.exit(main())
