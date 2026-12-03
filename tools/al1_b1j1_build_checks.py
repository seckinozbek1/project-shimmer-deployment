"""Fixture checks of tools/al1_b1j1_build.py (D-1222) on an invented three-table staged folder and an injected build
function: no real bundle, no model, no network. Every guard is also neutralised once and its check must then fail.

    py -3.12 -X utf8 al1_b1j1_build_checks.py        (al1_b1j1_build.py beside it)
"""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al1_b1j1_build as B  # noqa: E402

TABLES = {"al1_001": 2, "al1_002": 1, "al1_003": 3}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prompt(doc, n, group, pid, user):
    return {"agent": "PRACTICE_AUDITOR", "backend": "local_auditor", "benchmark": "scitab", "checkpoint": "base",
            "document_id": doc, "form": "b1", "group": group, "item_id": "it%s%d" % (doc, n), "max_new_tokens": 512,
            "prompt_id": pid, "rule_id": "R-%s-%d" % (doc, n), "rule_text": "rule %d" % n, "system": "S",
            "user": user, "user_sha256": sha(user.encode())}


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else json.dumps(data, indent=1, sort_keys=True).encode())
    return path.read_bytes()


def make_staged(root):
    listing = {}
    for name, n in TABLES.items():
        doc = "d" + name[-3:]
        files = {
            "workload/_review_targets.json": {"targets": [doc + ".md"]},
            "workload/context/%s.md" % doc: b"table text",
            "workload/conventions/rules.md": b"rules",
            "b1/items.json": {"benchmark": "scitab", "items": [
                {"document_id": doc, "item_id": "it%s%d" % (doc, k), "rule_id": "R-%s-%d" % (doc, k)}
                for k in range(n)]},
        }
        old = []
        for k in range(n):
            old.append(dict(prompt(doc, k, "phi", "g%04d" % (len(old) + 1), "U-%s-%d" % (doc, k)), form="document"))
            old.append(prompt(doc, k, "phi", "c%04d" % (len(old) + 1), "U-%s-%d" % (doc, k)))
            old.append(prompt(doc, k, "qwen_tuned", "c%04d" % (len(old) + 1), "Q-%s-%d" % (doc, k)))
        files["b1/replay_prompts.json"] = {"b1_prompt_sha256": B.B1_PROMPT_SHA256, "config_sha256": "g1",
                                           "prompt_count": len(old), "prompts": old}
        for rel, data in files.items():
            listing["%s/%s" % (name, rel)] = sha(write(Path(root) / name / rel, data))
    raw = json.dumps(listing, indent=1, sort_keys=True).encode()
    digests = Path(root).parent / "staged_digests.json"
    digests.write_bytes(raw)
    expect = {"tables": sorted(TABLES), "files": len(listing), "items": sum(TABLES.values()),
              "prompts": 2 * sum(TABLES.values()), "old_digests_sha256": sha(raw)}
    return digests, expect


def fake_builder(mutate=None):
    def build(held, out):
        held = Path(held)
        rows = json.loads((held / "items.json").read_text(encoding="utf-8"))["items"]
        doc = rows[0]["document_id"]
        prompts = []
        for k in range(len(rows)):
            for g, user in (("judge_direct", "D-%s-%d" % (doc, k)), ("judge_reason", "U-%s-%d" % (doc, k))):
                prompts.append(prompt(doc, k, g, "c%04d" % (len(prompts) + 1), user))
        value = {"b1_prompt_sha256": B.B1_PROMPT_SHA256, "config_sha256": B.CONFIG_SHA256,
                 "config": {"models": [{"group": g, "model_id": B.MODEL_ID} for g in B.GROUPS]},
                 "prompt_count": len(prompts), "prompts": prompts}
        if mutate:
            mutate(value)
        Path(out).write_text(json.dumps(value, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return build


def run(mutate=None, change_staged=None, expect_change=None):
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / "work" / "al1_staged_r2"
        digests, expect = make_staged(staged)
        if change_staged:
            change_staged(staged)
        if expect_change:
            expect_change(expect)
        out, record = Path(tmp) / "new" / "al1_staged_b1j1", Path(tmp) / "new" / "B1J1_BUILD.json"
        try:
            rec = B.build(staged, digests, out, record, builder=fake_builder(mutate), expect=expect)
        except B.Refused as exc:
            return "refused", str(exc), None
        files = sorted(os.path.relpath(os.path.join(b, n), out).replace("\\", "/")
                       for b, _d, ns in os.walk(out) for n in ns)
        again = None
        try:
            B.build(staged, digests, out, record, builder=fake_builder(mutate), expect=expect)
        except B.Refused as exc:
            again = str(exc)
        return "built", rec, dict(files=files, again=again, listing=json.loads((out / "staged_digests.json").read_text()),
                                  record_on_disk=json.loads(record.read_text()))


def check_build():
    state, rec, extra = run()
    assert state == "built", rec
    t = rec["totals"]
    assert (t["tables"], t["items"], t["prompts"], t["reason_equal"], t["reason_equal_six"], t["direct_equal_six"]) \
        == (3, 6, 12, 6, 6, 0), t
    assert rec["files"] == 15 and rec["files_unchanged"] == 12 and rec["replay_files_new"] == 3, rec
    assert len(extra["files"]) == 16 and "staged_digests.json" in extra["files"], extra["files"]
    assert sorted(extra["listing"]) == sorted(f for f in extra["files"] if f != "staged_digests.json")
    assert extra["again"] and "written once" in extra["again"], extra["again"]
    assert extra["record_on_disk"]["staged_digests_sha256"] == rec["staged_digests_sha256"]


def refused_by(mutate=None, change_staged=None, expect_change=None, word=""):
    state, why, _ = run(mutate, change_staged, expect_change)
    assert state == "refused" and word in why, (state, why)


def check_config():
    refused_by(lambda v: v.update(config_sha256="3a07d01a" + "0" * 56), word="config_sha256")


def check_groups():
    def extra_group(v):
        v["config"]["models"].append({"group": "qwen_tuned", "model_id": B.MODEL_ID})
    refused_by(extra_group, word="groups")


def check_model():
    def phi35(v):
        v["config"]["models"][1]["model_id"] = "unsloth/Phi-3.5-mini-instruct-bnb-4bit"
    refused_by(phi35, word="model")


def check_forms():
    def doc_form(v):
        v["prompts"][0]["form"] = "document"
    refused_by(doc_form, word="form")


def check_b1_prompt():
    refused_by(lambda v: v.update(b1_prompt_sha256="dc0ad931" + "0" * 56), word="b1_prompt_sha256")


def check_counts():
    def drop(v):
        v["prompts"].pop()
        v["prompt_count"] = len(v["prompts"])
    refused_by(drop, word="")
    refused_by(expect_change=lambda e: e.update(items=7, prompts=14), word="expected")


def check_reason_equal():
    def other_user(v):
        p = [x for x in v["prompts"] if x["group"] == "judge_reason"][0]
        p["user"] = p["user"] + " changed"
    refused_by(other_user, word="judge_reason")


def check_old_digests():
    refused_by(expect_change=lambda e: e.update(old_digests_sha256="0" * 64), word="digest list")
    refused_by(change_staged=lambda s: (s / "al1_002" / "workload" / "extra.md").write_bytes(b"x"), word="")
    refused_by(change_staged=lambda s: (s / "al1_003" / "b1" / "items.json").write_bytes(b"{}"), word="")


def check_tree():
    with tempfile.TemporaryDirectory() as tmp:
        files = {}
        for k, rel in enumerate(B.TREE_FILES):
            path = Path(tmp) / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            body = ("line %d\nsecond\n" % k).encode()
            path.write_bytes(body.replace(b"\n", b"\r\n") if k == 0 else body)   # a CRLF checkout counts as LF
            files[rel] = sha(body)
        saved = dict(B.TREE_FILES)
        B.TREE_FILES.clear()
        B.TREE_FILES.update(files)
        try:
            good = lambda t: B.COMMIT  # noqa: E731
            clean = lambda t: False  # noqa: E731
            B.check_tree(tmp, good, clean)
            for head, dirty, word in ((lambda t: "41792ec7" * 5, clean, "HEAD"), (good, lambda t: True, "change")):
                try:
                    B.check_tree(tmp, head, dirty)
                    raise AssertionError("tree not refused: " + word)
                except B.Refused as exc:
                    assert word in str(exc), exc
            rel = sorted(files)[1]
            (Path(tmp) / rel).write_bytes(b"other\n")
            try:
                B.check_tree(tmp, good, clean)
                raise AssertionError("a changed tree file was not refused")
            except B.Refused as exc:
                assert "e9cccd28" in str(exc), exc
        finally:
            B.TREE_FILES.clear()
            B.TREE_FILES.update(saved)


CHECKS = [check_build, check_config, check_groups, check_model, check_forms, check_b1_prompt, check_counts,
          check_reason_equal, check_old_digests, check_tree]
NEUTRALISE = [(check_config, "config"), (check_groups, "groups"), (check_model, "model"), (check_forms, "forms"),
              (check_b1_prompt, "b1_prompt"), (check_counts, "counts"), (check_reason_equal, "reason_equal"),
              (check_old_digests, "old_digests"), (check_tree, "tree")]


def main():
    for check in CHECKS:
        check()
        print("PASS %s" % check.__name__)
    for check, guard in NEUTRALISE:
        B.GUARDS[guard] = False
        try:
            check()
            failed = False
        except AssertionError:
            failed = True
        finally:
            B.GUARDS[guard] = True
        assert failed, "neutralised guard %s did not fail %s" % (guard, check.__name__)
        check()
        print("neutralised %s fails %s; restored passes" % (guard, check.__name__))
    print("all %d checks ran clean" % len(CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
