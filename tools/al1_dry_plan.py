"""AL1 (D-1161): a dry light_run plan for the B3-after run at the after commit, with no machine, no network and no
spend. It calls tools/loop/light_run.py's own steps in the order command_run uses them for a development (staged)
run: system_decision with --component, code_package and decoding_refusal at the commit, item_list on a staged folder
(the staged path, never sealed_set_items), and make_plan. It proves the staged path admits the commit and prints the
plan's digests; nothing is written.

    py -3.12 -X utf8 tools/al1_dry_plan.py --commit 41792ec7 --staged DIR --item ID
        --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json
"""
import argparse
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(ROOT, "tools", "loop"), os.path.join(ROOT, "tools"), os.path.join(ROOT, "scripts")):
    sys.path.insert(0, p)
import light_run as L  # noqa: E402

REASON = "B3-after of AL1; its B1 part is the QS-before B1 run"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--staged", required=True)
    ap.add_argument("--item", required=True)
    ap.add_argument("--pin", required=True)
    a = ap.parse_args(argv)
    commit = L.git("rev-parse", "--verify", a.commit + "^{commit}").decode().strip()
    arms, system = L.system_decision("B3", commit, None, REASON)
    pin_bytes = open(a.pin, "rb").read()
    pin = json.loads(pin_bytes)
    code_files, code_archive = L.code_package(commit)
    problem = L.decoding_refusal(code_files, pin)
    if problem:
        print("REFUSED: " + problem)
        return 2
    rows, payload = L.item_list(a.staged, [a.item], None, arms)
    items_archive = L.deterministic_tar(payload)
    machine = dict(instance_type="dry", region="dry", hourly_rate=0, name="dry", candidate=None)
    plan = L.make_plan("dry-al1", commit, code_files, code_archive, "dry/staged", rows, items_archive, pin_bytes, arms,
                       None, L.filesystem_record(), machine, 1200, system=system)
    cs = code_files.get("config/cell_selection.json")
    print("commit %s arms %s system mode %s" % (commit, arms, system.get("mode")))
    print("path: staged (item_list), sealed_set_items not called")
    print("decoding policy: matches the pin")
    print("config/cell_selection.json in the code package sha256 %s (LF form %s)"
          % (hashlib.sha256(cs).hexdigest(), hashlib.sha256(cs.replace(b"\r\n", b"\n")).hexdigest()))
    print("code archive sha256 %s, %d files; items list sha256 %s; plan schema %s"
          % (plan["code"]["archive_sha256"], len(code_files), plan["items"]["list_sha256"], plan["schema"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
