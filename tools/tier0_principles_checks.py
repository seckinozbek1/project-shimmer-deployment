#!/usr/bin/env python3
"""Executed proofs of the Tier 0 principle blocks (tools/tier0_principles.py, D-1557): the shipped principles file, invented
pages, no network, no RunPod call, no model, no key.

    py -3.12 -X utf8 tools/tier0_principles_checks.py

Every check passes as built and fails with its one rule taken out of the source (output_quality_checks.fresh).
"""
from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
from output_quality_checks import fresh  # noqa: E402
from tier0_guidelines_checks import dev_of, page, refuses, sha  # noqa: E402

P = "tier0_principles"
ROOT = HERE.parent
REAL = json.loads((ROOT / "config" / "tier0_principles.json").read_text(encoding="utf-8"))
GCFG = json.loads((ROOT / "config" / "tier0_guidelines.json").read_text(encoding="utf-8"))["form5"]
ROLES = sorted({r for p in REAL["principles"] for r in p["roles"]})
CLEAN = "Check every number against the other numbers of the same page before changing any wording."


def lf_sha(path):
    return sha(Path(path).read_bytes().replace(b"\r\n", b"\n"))


def with_extra(text, roles=("writer",)):
    cfg = copy.deepcopy(REAL)
    cfg["principles"].append({"id": "P99", "text": text, "type": "process", "roles": list(roles), "evidence": [], "from": []})
    return cfg


def check_writer_block(m):
    text, got = m.block("writer")
    mine = [p["text"] for p in REAL["principles"] if "writer" in p["roles"]]
    others = [p["text"] for p in REAL["principles"] if "writer" not in p["roles"]]
    rater_only = [c["text"] for c in REAL["rater_failure_checks"]]
    return (bool(mine) and bool(others) and all(t in text for t in mine) and not any(t in text for t in others)
            and not any(t in text for t in rater_only) and got == lf_sha(ROOT / "config" / "tier0_principles.json"))


def check_order_numbering(m):
    text, _ = m.block("writer")
    body = [x for x in text.split("\n") if x and x != GCFG["principles_heading"]]
    mine = [p["text"] for p in sorted(REAL["principles"], key=lambda p: p["id"]) if "writer" in p["roles"]]
    return (text.startswith(GCFG["principles_heading"] + "\n") and text.endswith("\n\n")
            and body == ["%d. %s" % (n, t) for n, t in enumerate(mine, 1)])


def check_roles_apart(m):
    for role in ROLES:
        text, _ = m.block(role)
        for p in REAL["principles"]:
            if (p["text"] in text) != (role in p["roles"]):
                return False
    return True


def check_rater_checks(m):
    for role in ("judge", "jury"):
        text, _ = m.block(role)
        mine = [c["text"] for c in REAL["rater_failure_checks"] if role in c["roles"]]
        if not mine or not all(t in text for t in mine) or GCFG["rater_checks_heading"] not in text:
            return False
    writer, _ = m.block("writer")
    odd = copy.deepcopy(REAL)
    odd["rater_failure_checks"][0]["roles"].append("writer")           # a rater check that names the writer is still not its
    if odd["rater_failure_checks"][0]["text"] in m.block("writer", odd)[0]:
        return False
    return not any(c["text"] in writer for c in REAL["rater_failure_checks"]) and GCFG["rater_checks_heading"] not in writer


def check_no_evidence(m):
    words = {w for p in REAL["principles"] for w in [*p["evidence"], *p["from"]]}
    words |= {w for c in REAL["rater_failure_checks"] for w in c["from"]}
    for role in ROLES:
        text, _ = m.block(role)
        found = set(re.findall(r"[A-Za-z0-9_-]+", text))
        if (words & found) or any(w in text for w in words if "-" in w):
            return False
    return True


def check_refuses_ids_and_quotes(m):
    ok = bool(m.block("writer", with_extra(CLEAN))[0])
    for bad in ("See t05 for the case.", "As on page u12 here.", "Like l07 shows.", "Per dev-0012 once.", "Say 'no change' now.".replace("'", "\""),
                "Say “no change” now."):
        ok = ok and refuses(m, lambda b=bad: m.block("writer", with_extra(b)))
    return ok and refuses(m, lambda: m.block("judge", with_extra("Never use t05.", ("judge",))))


def check_refuses_rater_text(m):
    cfg = copy.deepcopy(REAL)
    cfg["rater_failure_checks"][0]["text"] = "Look at l03 first."
    return refuses(m, lambda: m.block("judge", cfg)) and bool(m.block("writer", cfg)[0])


def check_the_file_stands(m):
    return all(bool(m.block(r)[0]) for r in ROLES)


def check_crlf_same_hash(m):
    raw = (ROOT / "config" / "tier0_principles.json").read_bytes().replace(b"\r\n", b"\n")
    with tempfile.TemporaryDirectory() as t:
        lf, crlf = Path(t) / "lf.json", Path(t) / "crlf.json"
        lf.write_bytes(raw)
        crlf.write_bytes(raw.replace(b"\n", b"\r\n"))
        return m.file_sha(lf) == m.file_sha(crlf) == sha(raw) and m.block("writer", None, crlf)[1] == sha(raw)


def check_single_quotes(m):
    ok = bool(m.block("writer", with_extra("Keep the writer's own wording; don't rewrite what's right, or the editors' choices."))[0])
    for bad in ("Never write 'no change' here.", "Never write \u2018no change\u2019 here.", "'Quoted' at the start.", "Say (\u2018no\u2019) now."):
        ok = ok and refuses(m, lambda b=bad: m.block("writer", with_extra(b)))
    return ok


def writer_dev(n=2):
    docs = [page(i) for i in range(1, n + 1)] + [page(n + 1, part="report")]
    return dev_of(docs)


def check_prompt_is_form3_plus_block(m):
    import output_quality_set as oqs
    dev = writer_dev()
    got, h = m.rows(dev, ["choose", "report"])
    text, _ = m.block("writer")
    base = oqs.form(3)
    if len(got) != 3 or h != m.file_sha():
        return False
    for row, d in zip(got, dev["documents"]):
        plain = oqs.prompt_of(base, d["shown"])
        anchor = "DOCUMENT:\n" + d["shown"]
        if row["user"].count(text) != 1 or row["user"].replace(text, "", 1) != plain or (text + anchor) not in row["user"]:
            return False
        if row["user_sha256"] != sha(row["user"].encode("utf-8")) or row["max_new_tokens"] != base["max_new_tokens"]:
            return False
    return True


def check_halves(m):
    got, _ = m.rows(writer_dev(), ["choose"])
    return len(got) == 2 and all(r["id"].endswith("@principles") for r in got) and refuses(m, lambda: m.rows(writer_dev(), ["nowhere"]))


def check_file_meta(m):
    dev = writer_dev()
    with tempfile.TemporaryDirectory() as t:
        src, out = Path(t) / "dev.json", Path(t) / "p.json"
        src.write_text(json.dumps(dev), encoding="utf-8")
        code = m.main(["prompt", "--role", "writer", "--dev", str(src), "--halves", "choose", "report", "--out", str(out)])
        value = json.loads(out.read_text(encoding="utf-8"))
        h = lf_sha(ROOT / "config" / "tier0_principles.json")
        return (code == 0 and value["principles_sha256"] == h and value["schema"] == "output-quality-prompts-v1"
                and value["kind"] == "principles" and len(value["prompts"]) == 3
                and all(r["id"].endswith("@principles") and r["principles_sha256"] == h for r in value["prompts"])
                and m.main(["prompt", "--role", "writer", "--dev", str(src), "--halves", "nowhere", "--out", str(Path(t) / "none.json")]) == 2
                and not (Path(t) / "none.json").exists())


CHECKS = [
    ("the writer block holds every writer principle and no other", P, check_writer_block,
     'if role in p["roles"]]\n', 'if True]\n'),
    ("the block is in id order, numbered, under its heading", P, check_order_numbering,
     'key=lambda p: p["id"]) if role in p["roles"]]', 'key=lambda p: p["text"]) if role in p["roles"]]'),
    ("each role gets only its own principles", P, check_roles_apart, 'if role in p["roles"]]\n', 'if True]\n'),
    ("judge and jury hold the rater checks, the writer does not", P, check_rater_checks,
     "if role in RATER_ROLES else []", "if True else []"),
    ("no evidence id or source label reaches a block", P, check_no_evidence,
     'texts = [p["text"] for p in sorted(', 'texts = [p["text"] + " " + " ".join(p["evidence"] + p["from"]) for p in sorted('),
    ("a quotation mark in a principle is refused", P, check_refuses_ids_and_quotes,
     'need(not any(q in text for q in QUOTES), "refused: %s holds a quotation mark" % where)', "pass"),
    ("a CRLF copy of the principles file gives the same SHA-256", P, check_crlf_same_hash,
     r'.read_bytes().replace(b"\r\n", b"\n")).hexdigest()', ".read_bytes()).hexdigest()"),
    ("a quotation in single marks is refused, an apostrophe is not", P, check_single_quotes,
     'need(not SINGLE_OPEN.search(text), "refused: %s holds a quotation in single marks" % where)', "pass"),
    ("a held-out id in a principle is refused", P, check_refuses_ids_and_quotes,
     "or any(r.fullmatch(word) for r in patterns)", ""),
    ("a development id in a principle is refused", P, check_refuses_ids_and_quotes, "DEV_ID.fullmatch(word) or ", ""),
    ("a l01 to l20 id in a principle is refused", P, check_refuses_ids_and_quotes, "LAB_ID.fullmatch(word) or ", ""),
    ("a rater check text is refused alike", P, check_refuses_rater_text,
     "for n, t in enumerate([*texts, *raters], 1):", "for n, t in enumerate(texts, 1):"),
    ("the shipped principles file builds for every role", P, check_the_file_stands, None, None),
    ("the writer's prompt is form 3 plus exactly the block", P, check_prompt_is_form3_plus_block,
     "template=base[\"template\"].replace(anchor, text + anchor))", "template=base[\"template\"].replace(anchor, text.rstrip() + anchor))"),
    ("the block stands ahead of the document anchor", P, check_prompt_is_form3_plus_block,
     "replace(anchor, text + anchor)", "replace(anchor, anchor + text)"),
    ("only the asked halves, ids end @principles", P, check_halves, "if d[\"part\"] in halves:", "if True:"),
    ("the ids end @principles", P, check_halves, '"%s@%s" % (d["id"], NAME)', '"%s@%s" % (d["id"], "form5")'),
    ("the prompts file records the principles SHA-256", P, check_file_meta, '"role": o.role,\n                                         "principles_sha256": sha}', '"role": o.role,\n                                         "unnamed": sha}'),
    ("each row records the principles SHA-256", P, check_file_meta, '"max_new_tokens": form["max_new_tokens"], "principles_sha256": sha}',
     '"max_new_tokens": form["max_new_tokens"]}'),
]


def main():
    results = []
    for name, module, check, old, new in CHECKS:
        try:
            results.append((name, bool(check(fresh(module)))))
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        if old is None:
            continue
        try:
            mutant = fresh(module, old, new)                    # a target that no longer matches is a failure, not a pass
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s: its removal does not apply (%s)" % (name, exc), False))
            continue
        try:
            got = bool(check(mutant))
        except (Exception, SystemExit) as exc:  # noqa: BLE001 - with its rule out a check may crash; that is no pass
            got = False
            print("with '%s' taken out: %s: %s" % (name, type(exc).__name__, str(exc)[:100]))
        results.append((name + ": fails with the rule taken out", not got))
    for name, ok in results:
        if not ok:
            print("FAIL " + name)
    bad = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
