#!/usr/bin/env python3
"""AL1 route A (D-1222): the 47 AL1 tables' B1 replay prompts rebuilt in the declared J1 form, run by role B.

The AL1 round 1 B1 arm ran the G1 doc_judge config (groups phi and qwen_tuned, Phi-3.5-mini, 864 prompts) where the
pre-registration declared the NEWPOOLS B1 replay prompt (J1: groups judge_direct and judge_reason, both phi-4, form
b1 only). The staging pinned only b1_prompt_sha256 (ab607fd5, the same in both builds), so its check passed
(AL1 diagnosis (b), D-1217, D-1222). This script rebuilds each bundle's b1/replay_prompts.json by the NEWPOOLS method,
`cloud_reference.build_gate_prompts` of the e9cccd28 tree (doc_judge.build --b1 under doc_judge_prompt_j1.json, then
the b1-form prompts kept with their ids, prompt_count set to their count), one bundle at a time, and writes a new
staged folder: every other file of the handed-over staged folder byte for byte, only b1/replay_prompts.json new.

    py -3.12 -X utf8 al1_b1j1_build.py --tree WT --staged SRC --old-digests LIST --out NEW_STAGED --record RECORD.json

    WT           a clean checkout of e9cccd287d64a628b7b1bc546bc901fdcb00941c (HEAD checked, no tracked change,
                 four files checked by their LF-normalised SHA-256)
    SRC          the staged folder al1_staged_r2 (47 bundles al1_001..al1_047, each workload/ and b1/)
    LIST         its staged_digests.json (SHA-256 ead4362d...), relative paths under SRC; every listed file is
                 checked before any build and no other file may sit in a bundle folder
    NEW_STAGED   must not exist; written once: the 235 listed files, with each b1/replay_prompts.json replaced,
                 and NEW_STAGED/staged_digests.json (the same flat form: relative path to SHA-256)
    RECORD.json  must not exist; counts and digests only (never a prompt text, a label or a key)

Asserts, per bundle and in all (D-1222): config_sha256 477fa07a...; config groups exactly judge_direct and
judge_reason, each with model_id unsloth/phi-4-bnb-4bit (as passes_b1 3ba37325 replays every group of the file);
every prompt form b1 and its group one of the two; b1_prompt_sha256 ab607fd5... (in the old file too); per group one
prompt per item of the bundle's b1/items.json; in all 47 bundles, 216 items, 432 prompts; and every judge_reason
prompt byte-equal to the old file's phi form-b1 prompt of the same (document_id, rule_id, item_id) on every field
but prompt_id and group (216 of 216). Any failed assert: nothing is written, exit 2.

Prints counts and digests only. Standard library plus the tree's own modules; no model, no network.
Exit 0 written; 2 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

COMMIT = "e9cccd287d64a628b7b1bc546bc901fdcb00941c"
CONFIG_SHA256 = "477fa07a0ac84cc5c99de18d5fd6d6f8d1421fac39e14c9d0dd3f3fdbebc5361"
B1_PROMPT_SHA256 = "ab607fd58393cd0e2a5f67968cd70d2568ba0de0f081b49af1c7500d5f40ccc2"
OLD_DIGESTS_SHA256 = "ead4362d3e259aaa850f5557b2fff342e06beb9df6db0c53f0a9d7f78a821a57"
GROUPS = ("judge_direct", "judge_reason")
NEW_GROUP = "judge_reason"
OLD_GROUP = "phi"
FORM = "b1"
MODEL_ID = "unsloth/phi-4-bnb-4bit"
# The e9cccd28 blobs, SHA-256 of their bytes with CRLF read as LF (a Windows checkout may write CRLF).
TREE_FILES = {
    "benchmark/baselines/cloud_reference.py": "11a8ea21ecbb28dcbbafa9366b27445a5c04448919e241dca0336c27da865329",
    "benchmark/baselines/doc_judge.py": "b116882d3daedd5010e7e7e275c6066f3c40faee1e59d0533ce08a05a5b79e66",
    "benchmark/baselines/doc_judge_prompt_j1.json": "5455a87be575178c40a77f7bd6b21afa1c23b25cba425d2ab44381f7330be99a",
    "benchmark/baselines/b1_prompt.json": "25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd",
}
EXPECT = {"tables": ["al1_%03d" % k for k in range(1, 48)], "files": 235, "items": 216, "prompts": 432,
          "old_digests_sha256": OLD_DIGESTS_SHA256}
SIX = ("system", "user", "max_new_tokens", "backend", "agent", "checkpoint")
# Guards, each neutralised by the checks to show its check fails without it.
GUARDS = {"tree": True, "old_digests": True, "config": True, "groups": True, "model": True, "forms": True,
          "b1_prompt": True, "counts": True, "reason_equal": True}


class Refused(Exception):
    pass


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def lf_sha(path):
    return sha_bytes(Path(path).read_bytes().replace(b"\r\n", b"\n"))


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# the tree


def git_head(tree):
    r = subprocess.run(["git", "-C", str(tree), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def git_dirty(tree):
    r = subprocess.run(["git", "-C", str(tree), "status", "--porcelain", "--untracked-files=no"], capture_output=True,
                       text=True)
    return r.returncode != 0 or bool(r.stdout.strip())


def check_tree(tree, head_fn=git_head, dirty_fn=git_dirty):
    if not GUARDS["tree"]:
        return
    if head_fn(tree) != COMMIT:
        raise Refused("the tree's HEAD is not %s" % COMMIT)
    if dirty_fn(tree):
        raise Refused("the tree has a tracked change")
    for rel, want in TREE_FILES.items():
        path = Path(tree) / rel
        if not path.is_file() or lf_sha(path) != want:
            raise Refused("%s in the tree is not the e9cccd28 file (%s...)" % (rel, want[:8]))


def tree_builder(tree):
    """build_gate_prompts of the tree's own cloud_reference (the NEWPOOLS method), as (held, out) -> None."""
    tree = Path(tree).resolve()
    for p in (tree / "benchmark" / "baselines", tree / "benchmark", tree / "scripts", tree / "tools", tree):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    os.chdir(tree)
    import cloud_reference
    import doc_judge
    for mod in (cloud_reference, doc_judge):
        if Path(mod.__file__).resolve().parent != tree / "benchmark" / "baselines":
            raise Refused("%s was not imported from the tree" % mod.__name__)
    if Path(cloud_reference.J1_CONFIG).resolve() != tree / "benchmark" / "baselines" / "doc_judge_prompt_j1.json":
        raise Refused("the J1 config is not the tree's")

    def build(held, out):
        cloud_reference.build_gate_prompts(held, out)
    return build


# ---------------------------------------------------------------------------
# the staged folder


def load_listing(path):
    listing = read_json(path)
    if not isinstance(listing, dict) or not listing:
        raise Refused("the digest list is not a non-empty object")
    prefix = "al1_staged_r2/"
    if all(k.startswith(prefix) for k in listing):
        listing = {k[len(prefix):]: v for k, v in listing.items()}
    return listing


def check_old(staged, digests, expect):
    if GUARDS["old_digests"] and sha_file(digests) != expect["old_digests_sha256"]:
        raise Refused("the digest list's SHA-256 is not %s" % expect["old_digests_sha256"])
    listing = load_listing(digests)
    if len(listing) != expect["files"]:
        raise Refused("the digest list holds %d files, not %d" % (len(listing), expect["files"]))
    bundles = sorted({rel.split("/")[0] for rel in listing})
    if bundles != sorted(expect["tables"]):
        raise Refused("the listed bundles are not %s to %s" % (expect["tables"][0], expect["tables"][-1]))
    on_disk = set()
    for b in bundles:
        for base, _dirs, names in os.walk(Path(staged) / b):
            for name in names:
                on_disk.add(os.path.relpath(os.path.join(base, name), staged).replace("\\", "/"))
    if on_disk != set(listing):
        raise Refused("the bundle folders hold %d files, the list %d" % (len(on_disk), len(listing)))
    for rel, want in sorted(listing.items()):
        if sha_file(Path(staged) / rel) != want:
            raise Refused("a listed file differs from its digest (bundle %s)" % rel.split("/")[0])
        if Path(rel).name.lower() == "answer_key.json":
            raise Refused("an answer key is listed")
    for b in bundles:
        for rel in ("b1/items.json", "b1/replay_prompts.json", "workload/_review_targets.json"):
            if "%s/%s" % (b, rel) not in listing:
                raise Refused("bundle %s has no %s" % (b, rel))
    return listing


def item_rows(path):
    value = read_json(path)
    rows = value.get("items") if isinstance(value, dict) else value
    if not isinstance(rows, list) or not rows:
        raise Refused("an items.json holds no items")
    return rows


def key(p):
    return (p.get("document_id"), p.get("rule_id"), p.get("item_id"))


def core(p):
    return canonical({k: v for k, v in p.items() if k not in ("prompt_id", "group")})


def six(p):
    return canonical([p.get(k) for k in SIX])


def check_bundle(name, value, rows, old):
    """Counts of one bundle's new prompts file, or Refused."""
    prompts = value.get("prompts") or []
    if GUARDS["config"] and value.get("config_sha256") != CONFIG_SHA256:
        raise Refused("%s: config_sha256 is not %s" % (name, CONFIG_SHA256[:8]))
    models = (value.get("config") or {}).get("models") or []
    if GUARDS["groups"] and (sorted(m.get("group") for m in models) != sorted(GROUPS)
                             or sorted({p.get("group") for p in prompts}) != sorted(GROUPS)):
        raise Refused("%s: the groups are not %s" % (name, " and ".join(GROUPS)))
    if GUARDS["model"] and any(m.get("model_id") != MODEL_ID for m in models):
        raise Refused("%s: a group's model is not %s" % (name, MODEL_ID))
    if GUARDS["forms"] and any(p.get("form") != FORM for p in prompts):
        raise Refused("%s: a prompt is not of form %s" % (name, FORM))
    if GUARDS["b1_prompt"] and (value.get("b1_prompt_sha256") != B1_PROMPT_SHA256
                                or old.get("b1_prompt_sha256") != B1_PROMPT_SHA256):
        raise Refused("%s: b1_prompt_sha256 is not %s" % (name, B1_PROMPT_SHA256[:8]))
    ids = sorted(r.get("item_id") for r in rows)
    if GUARDS["counts"]:
        if value.get("prompt_count") != len(prompts) or len(prompts) != len(GROUPS) * len(rows):
            raise Refused("%s: %d prompts (count field %r) for %d items" % (name, len(prompts), value.get("prompt_count"),
                                                                            len(rows)))
        for g in GROUPS:
            if sorted(p.get("item_id") for p in prompts if p.get("group") == g) != ids:
                raise Refused("%s: group %s does not hold one prompt per item" % (name, g))
    old_b1 = {key(p): p for p in old.get("prompts") or [] if p.get("group") == OLD_GROUP and p.get("form") == FORM}
    reason = [p for p in prompts if p.get("group") == NEW_GROUP]
    equal = sum(1 for p in reason if key(p) in old_b1 and core(old_b1[key(p)]) == core(p))
    equal_six = sum(1 for p in reason if key(p) in old_b1 and six(old_b1[key(p)]) == six(p))
    direct_six = sum(1 for p in prompts if p.get("group") == "judge_direct" and key(p) in old_b1
                     and six(old_b1[key(p)]) == six(p))
    if GUARDS["reason_equal"] and (equal != len(reason) or len(old_b1) != len(reason)):
        raise Refused("%s: %d of %d judge_reason prompts equal the old phi b1 prompts (%d old; six fields %d)"
                      % (name, equal, len(reason), len(old_b1), equal_six))
    return dict(items=len(rows), prompts=len(prompts), reason_equal=equal, reason_equal_six=equal_six,
                direct_equal_six=direct_six)


# ---------------------------------------------------------------------------
# the build


def build(staged, digests, out, record, tree=None, builder=None, expect=None, head_fn=git_head, dirty_fn=git_dirty):
    expect = expect or EXPECT
    staged, out, record = Path(staged), Path(out), Path(record)
    if out.exists() or record.exists():
        raise Refused("the output folder or the record exists: written once")
    listing = check_old(staged, digests, expect)
    if builder is None:            # the command line always takes this path (--tree is required)
        check_tree(tree, head_fn, dirty_fn)
        builder = tree_builder(tree)
    new_bytes, per_bundle = {}, {}
    with tempfile.TemporaryDirectory(prefix="al1_b1j1_") as work:
        for name in expect["tables"]:
            held = Path(work) / name / "held"
            shutil.copytree(staged / name / "workload", held / name)
            shutil.copy2(staged / name / "b1" / "items.json", held / "items.json")
            target = Path(work) / name / "replay_prompts.json"
            builder(held, target)
            data = target.read_bytes()
            value = json.loads(data.decode("utf-8"))
            rows = item_rows(staged / name / "b1" / "items.json")
            old = read_json(staged / name / "b1" / "replay_prompts.json")
            per_bundle[name] = dict(check_bundle(name, value, rows, old), replay_prompts_sha256=sha_bytes(data))
            new_bytes[name] = data
    totals = {k: sum(b[k] for b in per_bundle.values())
              for k in ("items", "prompts", "reason_equal", "reason_equal_six", "direct_equal_six")}
    if GUARDS["counts"] and (len(per_bundle), totals["items"], totals["prompts"]) != (
            len(expect["tables"]), expect["items"], expect["prompts"]):
        raise Refused("%d bundles, %d items, %d prompts; expected %d, %d, %d" % (
            len(per_bundle), totals["items"], totals["prompts"], len(expect["tables"]), expect["items"], expect["prompts"]))
    if GUARDS["reason_equal"] and totals["reason_equal"] != expect["items"]:
        raise Refused("%d of %d judge_reason prompts equal the old phi b1 prompts" % (totals["reason_equal"],
                                                                                    expect["items"]))
    out.mkdir(parents=True)
    new_listing = {}
    for rel in sorted(listing):
        bundle, rest = rel.split("/", 1)
        data = new_bytes[bundle] if rest == "b1/replay_prompts.json" else (staged / rel).read_bytes()
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "xb") as stream:
            stream.write(data)
        new_listing[rel] = sha_bytes(data)
    for rel, want in new_listing.items():
        if sha_file(out / rel) != want:
            raise Refused("a written file differs from its digest")
    unchanged = sum(1 for rel in listing if listing[rel] == new_listing[rel])
    raw = (json.dumps(new_listing, indent=1, sort_keys=True) + "\n").encode("utf-8")
    with open(out / "staged_digests.json", "xb") as stream:
        stream.write(raw)
    rec = {"schema": "al1-b1j1-build-v1", "decision": "D-1222", "commit": COMMIT, "config_sha256": CONFIG_SHA256,
           "b1_prompt_sha256": B1_PROMPT_SHA256, "groups": list(GROUPS), "model_id": MODEL_ID, "form": FORM,
           "method": "cloud_reference.build_gate_prompts, one bundle a time",
           "tree_files_lf_sha256": dict(TREE_FILES), "old_staged_digests_sha256": sha_file(digests),
           "staged_digests_sha256": sha_bytes(raw), "files": len(new_listing), "files_unchanged": unchanged,
           "replay_files_new": len(per_bundle), "bundles": per_bundle, "totals": dict(totals, tables=len(per_bundle))}
    with open(record, "x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(prog="al1_b1j1_build.py")
    ap.add_argument("--tree", required=True)
    ap.add_argument("--staged", required=True)
    ap.add_argument("--old-digests", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--record", required=True)
    a = ap.parse_args(argv)
    try:
        rec = build(a.staged, a.old_digests, a.out, a.record, tree=a.tree)
    except (Refused, OSError, ValueError, KeyError) as exc:
        print("al1_b1j1_build refused: %s" % exc)
        return 2
    t = rec["totals"]
    print("tree %s clean; four tree files equal (LF-normalised)" % COMMIT[:8])
    print("old staged list %s: %d files checked" % (rec["old_staged_digests_sha256"][:8], rec["files"]))
    print("built %d bundles: %d items, %d prompts; config %s; groups %s; model %s; form %s only; b1 prompt %s"
          % (t["tables"], t["items"], t["prompts"], CONFIG_SHA256[:8], ",".join(GROUPS), MODEL_ID, FORM,
             B1_PROMPT_SHA256[:8]))
    print("judge_reason equal to the old phi b1 prompts: %d of %d (six fields %d); judge_direct six fields equal %d"
          % (t["reason_equal"], t["items"], t["reason_equal_six"], t["direct_equal_six"]))
    print("written %d files (%d unchanged, %d replay_prompts.json new); staged_digests.json sha256 %s"
          % (rec["files"], rec["files_unchanged"], rec["replay_files_new"], rec["staged_digests_sha256"]))
    print("record sha256 %s" % sha_file(a.record))
    return 0


if __name__ == "__main__":
    sys.exit(main())
