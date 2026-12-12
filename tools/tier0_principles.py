#!/usr/bin/env python3
"""The Tier 0 principle set by role (D-1557). Each model role is shown only its own principles from
config/tier0_principles.json, as general rules: no example, no evidence id, no source label. No step here starts a pod,
reads a key or calls a model.

    py -3.12 -X utf8 tools/tier0_principles.py prompt --role writer --dev DEV.json --halves choose report --out PROMPTS.json [--from WORK]

`block(role)` is the rendered text of one role (the principles whose roles hold it, in id order, numbered by a running
number; for the judge and the jury the rater failure checks follow) and the SHA-256 of the principles file. It is refused
when any text holds a held-out or development document id or a quotation mark. The wording of the headings is
config/tier0_guidelines.json form5 (principles_heading, rater_checks_heading).

The writer's prompt is form 3 with the writer's block placed where form 5 places its rules block (ahead of the document
anchor), and nothing else changed; ids are <doc>@principles; the prompts file records the principles file's SHA-256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "runpod_jobs")]
import output_quality_set as oqs  # noqa: E402
import tier0_guidelines as guide  # noqa: E402
import tier0_meaning as meaning  # noqa: E402

CONFIG = ROOT / "config" / "tier0_principles.json"
SCHEMA = "tier0-principles-v1"
NAME = "principles"
RATER_ROLES = ("judge", "jury")
DEV_ID = re.compile(r"dev-\d+", re.I)
LAB_ID = re.compile(r"l(0[1-9]|1\d|20)", re.I)
QUOTES = "\"“”„«»`"
SINGLE_OPEN = re.compile("(?<!\\w)['\u2018\u201a]\\w")        # a single mark that opens a quotation; an apostrophe inside a word does not


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def config(path=None):
    return json.loads(Path(path or CONFIG).read_text(encoding="utf-8"))


def file_sha(path=None):
    """The SHA-256 of the file with CRLF read as LF, so every checkout and the pod name the same bytes."""
    return hashlib.sha256(Path(path or CONFIG).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def refuse_text(text, where, mcfg=None):
    """Refused when a principle text holds a held-out id, a development id, a l01 to l20 id, or a quotation mark."""
    need(not any(q in text for q in QUOTES), "refused: %s holds a quotation mark" % where)
    need(not SINGLE_OPEN.search(text), "refused: %s holds a quotation in single marks" % where)
    mcfg = mcfg or meaning.config()
    patterns = [re.compile(x, re.I) for x in mcfg["held_out"]["id_patterns"]]
    held = {x.casefold() for x in meaning.held_out_ids(mcfg)}
    for word in re.findall(r"[A-Za-z0-9_-]+", text):
        bad = (DEV_ID.fullmatch(word) or LAB_ID.fullmatch(word) or any(r.fullmatch(word) for r in patterns)
               or word.casefold() in held)
        need(not bad, "refused: %s holds a document id (%s)" % (where, word))


def pieces(role, cfg=None):
    """([principle texts], [rater check texts]) of a role, in id order."""
    cfg = cfg or config()
    need(cfg.get("schema") == SCHEMA, "not a principles file")
    texts = [p["text"] for p in sorted(cfg["principles"], key=lambda p: p["id"]) if role in p["roles"]]
    raters = ([c["text"] for c in sorted(cfg["rater_failure_checks"], key=lambda c: c["id"]) if role in c["roles"]]
              if role in RATER_ROLES else [])
    return texts, raters


def block(role, cfg=None, path=None, gcfg=None, mcfg=None):
    """(the block's text, the principles file's SHA-256). The text ends with one blank line, so it can be put ahead of an anchor."""
    cfg = cfg or config(path)
    gcfg = gcfg or guide.config()
    texts, raters = pieces(role, cfg)
    need(texts or raters, "no principle for the role %r" % (role,))
    for n, t in enumerate([*texts, *raters], 1):
        refuse_text(t, "principle %d of the %s" % (n, role), mcfg)
    lines = []
    if texts:
        lines += [gcfg["form5"]["principles_heading"], *("%d. %s" % (n, t) for n, t in enumerate(texts, 1))]
    if raters:
        lines += [gcfg["form5"]["rater_checks_heading"], *("%d. %s" % (n, t) for n, t in enumerate(raters, 1))]
    return "\n".join(lines) + "\n\n", file_sha(path)


def writer_form(text, sha, gcfg=None, base=None):
    """Form 3 with the block put ahead of the document anchor, as form 5 puts its rules block."""
    gcfg = gcfg or guide.config()
    base = base or oqs.form(gcfg["base_form"])
    anchor = gcfg["form5"]["anchor"]
    need(base["template"].count(anchor) == 1, "form 3's template does not hold its document anchor once")
    return dict(base, form=NAME, in_use=False, base_form=gcfg["base_form"], principles_sha256=sha,
                template=base["template"].replace(anchor, text + anchor))


def rows(dev, halves, cfg=None, path=None, gcfg=None, mcfg=None, base=None):
    """(the writer's prompt rows, the principles file's SHA-256): every document of the halves, ids <doc>@principles."""
    gcfg = gcfg or guide.config()
    text, sha = block("writer", cfg, path, gcfg, mcfg)
    form = writer_form(text, sha, gcfg, base)
    out = []
    for d in dev["documents"]:
        if d["part"] in halves:
            user = oqs.prompt_of(form, d["shown"])
            out.append({"id": "%s@%s" % (d["id"], NAME), "split": "development", "user": user, "user_sha256": sha_text(user),
                        "max_new_tokens": form["max_new_tokens"], "principles_sha256": sha})
    need(out, "no document in the halves %s" % (list(halves),))
    return out, sha


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("prompt")
    p.add_argument("--role", choices=("writer",), required=True)
    p.add_argument("--dev", required=True)
    p.add_argument("--halves", nargs="+", default=["choose"])
    p.add_argument("--from", dest="source")
    p.add_argument("--out", required=True)
    o = ap.parse_args(argv)
    try:
        dev = guide.load(o.dev)
        got, sha = rows(dev, o.halves)
        value = guide.prompts_file(got, {"decision": "D-1557", "dev_sha256": dev.get("sha256"), "kind": NAME, "role": o.role,
                                         "principles_sha256": sha})
        print(guide.emit(value, o.out, o.source))
    except (Refused, guide.Refused, ValueError, SystemExit) as exc:
        print("refused: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
