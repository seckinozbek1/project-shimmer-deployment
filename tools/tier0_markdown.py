#!/usr/bin/env python3
"""Plain text against Markdown input, a quick look (D-1490, D-1491): the same form-3 prompt
(benchmark/baselines/output_quality/prompt.json) with the document given as plain text or with its source page's own
structure marked in Markdown, paired on the same documents, put once to the untrained base writer. Training-side and
development documents only; a held-out document of the set is refused by id.

    py -3.12 -X utf8 tools/tier0_markdown.py build   --dev DEV_BATCH.json --cache DIR --out SET.json [--dev-cache DIR]
    py -3.12 -X utf8 tools/tier0_markdown.py prepare --set SET.json --from W --out T
    py -3.12 -X utf8 tools/tier0_markdown.py score   --set SET.json --replies replies.jsonl --out REPORT.json

build    the training side of tools/output_quality_set.py and the development batch (tools/tier0_dev_set.py). The Markdown
         comes from the source page, never invented: each page's body is read by output_quality_ogl.Blocks' rule with
         the kind of every block kept (h2 to h4, a list item with its list, a paragraph), and each paragraph of the
         document takes the mark of its own block: the same words, else (a planted fault) the one block of the page at
         least NEAR alike, in page order. A paragraph with no such block stays plain and is counted; a page that
         cannot be had leaves the whole document plain, counted. Pages come from the cache first (output_quality_ogl
         Client: the declared hosts, one request a second). Each form's key is placed in its own text; a planted fault
         that does not stand once in the Markdown text refuses the document.
prepare  writes T/prompts.json (ids "<id>@plain" and "<id>@markdown") beside the pinned code of the work folder W, by
         tools/runpod_jobs/rp_tier0.py's prepare; pack and pick are rp_tier0.py's own (pick --same-card-as the
         BEFORE launch, FACTORS-A). The key is never written into the prompts.
score    per form, as counts labelled "quick look": the replies read (the frozen reading; the Markdown form also under
         output_quality's Markdown-aware quote reading), and on the keyed documents the faults put right and the clean
         documents left alone, with the paired documents where the two forms differ. No interval, no claim.
"""
from __future__ import annotations

import argparse
import difflib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
import output_quality as oq  # noqa: E402
import output_quality_ogl as ogl  # noqa: E402
import output_quality_set as oqs  # noqa: E402

SCHEMA = "tier0-markdown-set-v1"
REPORT_SCHEMA = "tier0-markdown-report-v1"
FORMS = ("plain", "markdown")
NEAR = 0.9              # a paragraph with a planted fault and its page's block
LABEL = "quick look: counts on development and training-side documents, no interval, no claim"
API = "https://www.gov.uk/api/content"
HEADS = {"h2": "## ", "h3": "### ", "h4": "#### "}


class MarkedBlocks(ogl.Blocks):
    """output_quality_ogl.Blocks with each block's kind: ("h2",), ("p",), ("ul" | "ol", number, depth) or ("li",) for an
    item outside any list. A paragraph that opens a list item is the item."""

    def __init__(self):
        super().__init__()
        self.kinds, self.kind, self.lists = [], None, []

    def _close(self):
        if self.text is not None and self.text.strip():
            self.blocks.append(self.text)
            self.kinds.append(self.kind)

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in ("ul", "ol"):
            start = dict(attrs).get("start") or "1"
            self.lists.append([tag, int(start) - 1 if start.isdigit() else 0])
        elif tag in self.KEEP:
            inside = (tag == "p" and self.text is not None and not self.text.strip() and self.kind
                      and self.kind[0] in ("ul", "ol", "li"))
            self._close()
            if tag == "li" and self.lists:
                self.lists[-1][1] += 1
                kind = (self.lists[-1][0], self.lists[-1][1], len(self.lists))
            else:
                kind = self.kind if inside else (tag,)
            self.text, self.kind = "", kind

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif self.skip:
            return
        elif tag in ("ul", "ol"):
            if self.lists:
                self.lists.pop()
        elif tag in self.KEEP and self.text is not None:
            self._close()
            self.text = None


def marked_blocks(body):
    """[(kind, text)] of a page body, its texts exactly output_quality_ogl.blocks_of's (refused otherwise)."""
    p = MarkedBlocks()
    p.feed(body or "")
    out = [(k, t) for k, t in ((k, " ".join(x.replace("\xa0", " ").split())) for x, k in zip(p.blocks, p.kinds)) if t]
    ogl.need([t for _k, t in out] == ogl.blocks_of(body), "the marked blocks are not the page's blocks")
    return out


def mark(kind):
    if kind[0] in HEADS:
        return HEADS[kind[0]]
    if kind[0] in ("ul", "ol", "li"):
        indent = "  " * (kind[2] - 1) if len(kind) > 2 else ""
        return indent + ("%d. " % kind[1] if kind[0] == "ol" else "- ")
    return ""


def kinds_of(text, blocks):
    """[kind | None] of each paragraph of the text: its own block's, matched in page order; and the count of each way."""
    paras, kinds, at, how = text.split("\n\n"), [], 0, Counter()
    for para in paras:
        flat = " ".join(para.split())
        same = [i for i in range(at, len(blocks)) if blocks[i][1] == flat]
        if not same:
            ratios = [(difflib.SequenceMatcher(None, blocks[i][1], flat).ratio(), i) for i in range(at, len(blocks))]
            near = [i for r, i in ratios if r >= NEAR]
            same = near if len(near) == 1 else []
            how["near" if same else "unmatched"] += 1
        else:
            how["same"] += 1
        if same:
            kinds.append(blocks[same[0]][0])
            at = same[0] + 1
        else:
            kinds.append(None)
    return kinds, how


def marked(text, kinds):
    """The text with each paragraph's mark put before it; a paragraph with no kind stays as it is."""
    paras = text.split("\n\n")
    ogl.need(len(paras) == len(kinds), "a mark for every paragraph")
    return "\n\n".join(mark(k) + p if k else p for p, k in zip(paras, kinds))


def placed_key(faults, text):
    """The key's faults placed in this text, as output_quality_set.key places them; None where one does not stand once."""
    out = []
    for f in faults:
        each = [f, *f.get("or", [])]
        if any(text.count(x["find"]) != 1 for x in each):
            return None
        put = [dict(x, start=text.index(x["find"]), end=text.index(x["find"]) + len(x["find"])) for x in each]
        out.append(dict(put[0], **({"or": put[1:]} if put[1:] else {})))
    return out


def body(client, url):
    """The page body of a source address, by the content API; None where the page or its body cannot be had."""
    path = url.split("https://www.gov.uk", 1)[1] if url.startswith("https://www.gov.uk/") else None
    if path is None:
        return None
    try:
        return ogl.body_of(json.loads(client.get(API + path))) or None
    except (OSError, ValueError, KeyError):
        return None


def build(dev, client, dev_client=None, training=None, keys=None):
    """The set: per document its id, side, both texts and both keys, and how its marks were found."""
    training = oqs.documents("training") if training is None else training
    keys = oqs.key(training) if keys is None else keys
    held = {d["id"] for d in oqs.documents("test") + oqs.documents("second")}
    docs, refused, how = [], Counter(), Counter()
    import tier0_dev_set as devset
    for side, rows in (("training", training), ("development", dev["documents"])):
        for d in rows:
            ogl.need(d["id"] not in held, "a held-out document: %s" % d["id"])
            url = d["source"]["url"] if side == "training" else d["url"]
            page = body(dev_client or client, url) if side == "development" else body(client, url)
            blocks = marked_blocks(page) if page else []
            if side == "training":
                plain, faults = d["text"], keys.get(d["id"])
                kinds, ways = kinds_of(plain, blocks)
                md = marked(plain, kinds)
                key_md = None if faults is None else placed_key(faults, md)
                if faults is not None and key_md is None:
                    refused["a planted fault does not stand once in the Markdown text"] += 1
                    continue
            else:
                kinds, ways = kinds_of(d["text"], blocks)
                shown_md = marked(d["shown"], kinds)
                plain_doc, faults = devset.key_of(d)
                plain = plain_doc["text"]
                try:
                    md_doc, key_md = devset.key_of(dict(d, text=marked(d["text"], kinds), shown=shown_md))
                except SystemExit:
                    refused["the planted fault has no one place in the Markdown text"] += 1
                    continue
                md = md_doc["text"]
            how.update(ways)
            how["no page" if not blocks else "page read"] += 1
            docs.append({"id": d["id"], "side": side, "plain": plain, "markdown": md, "marked": md != plain,
                         "key_plain": faults, "key_markdown": key_md})
    return {"schema": SCHEMA, "decision": "D-1491", "near": NEAR, "documents": docs, "paragraphs": dict(how),
            "refused": dict(refused), "note": "Training-side and development documents only; the keys are read by "
            "`score` alone and never put in a prompt."}


def prompts_of(value, form=None):
    form = form or oqs._read("prompt.json")
    rows = []
    for d in value["documents"]:
        for f in FORMS:
            user = oqs.prompt_of(form, d[f])
            rows.append({"id": "%s@%s" % (d["id"], f), "split": d["side"], "user": user, "user_sha256": oqs.sha(user),
                         "max_new_tokens": form["max_new_tokens"]})
    return {"schema": "output-quality-prompts-v1", "form_sha256": oqs.sha(json.dumps(form, sort_keys=True)),
            "decision": "D-1491", "prompts": rows}


def score(value, raws):
    """Per form (and the Markdown form under the Markdown-aware reading too) the counts; paired differences beside."""
    rows = {}
    for name, f, md in (("plain", "plain", False), ("markdown", "markdown", False), ("markdown, Markdown-aware reading", "markdown", True)):
        got = {}
        for d in value["documents"]:
            raw = raws.get("%s@%s" % (d["id"], f))
            doc = {"id": d["id"], "text": d[f]}
            faults = d["key_" + f]
            output, why = (None, "no reply") if raw is None else oq.from_reply(d["id"], d[f], raw, markdown=md)
            if output is None:
                got[d["id"]] = {"read": 0, "why": why, "fixed": 0 if faults else None, "alone": 0 if faults == [] else None}
                continue
            r, _ = oqs.score_reply(doc, raw, faults, markdown=md)
            got[d["id"]] = {"read": 1, "why": None, "fixed": r["fault_fixed"], "alone": r["left_alone"]}
        rows[name] = got

    def count(got, k):
        vals = [x[k] for x in got.values() if x[k] is not None]
        return {"count": sum(vals), "of": len(vals)}
    forms = {n: {"read": count(g, "read"), "faults_put_right": count(g, "fixed"), "clean_left_alone": count(g, "alone"),
                 "not_read_by_reason": dict(Counter(x["why"] for x in g.values() if not x["read"]))} for n, g in rows.items()}
    paired = {}
    for k in ("read", "fixed", "alone"):
        a, b = rows["plain"], rows["markdown, Markdown-aware reading"]
        both = [i for i in a if a[i][k] is not None and b[i][k] is not None]
        paired[k] = {"markdown_only": sum(b[i][k] > a[i][k] for i in both), "plain_only": sum(a[i][k] > b[i][k] for i in both),
                     "of": len(both)}
    return {"schema": REPORT_SCHEMA, "label": LABEL, "forms": forms, "paired_markdown_aware_against_plain": paired,
            "documents_marked": sum(d["marked"] for d in value["documents"]), "documents": len(value["documents"]),
            "rows": rows}


def write(path, value):
    path = Path(path)
    ogl.need(not path.exists(), "the output file exists")
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    b, p, s = sub.add_parser("build"), sub.add_parser("prepare"), sub.add_parser("score")
    b.add_argument("--dev", type=Path, required=True)
    b.add_argument("--cache", type=Path, required=True)
    b.add_argument("--dev-cache", type=Path)
    p.add_argument("--from", dest="source", required=True)
    s.add_argument("--replies", type=Path, required=True)
    for x in (p, s):
        x.add_argument("--set", type=Path, required=True)
    for x in (b, p, s):
        x.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        if a.what == "build":
            cfg = ogl.config()
            value = build(json.loads(a.dev.read_text(encoding="utf-8")), ogl.Client(cfg, a.cache),
                          ogl.Client(cfg, a.dev_cache) if a.dev_cache else None)
            write(a.out, value)
            print("%d documents, %d with marks; paragraphs %s; refused %s" % (
                len(value["documents"]), sum(d["marked"] for d in value["documents"]), value["paragraphs"], value["refused"]))
        elif a.what == "prepare":
            import rp_tier0
            value = json.loads(a.set.read_text(encoding="utf-8"))
            ogl.need(value.get("schema") == SCHEMA, "not a %s file" % SCHEMA)
            print("%d prompts written to %s" % (rp_tier0.prepare(a.source, a.out, prompts_of(value)), Path(a.out).as_posix()))
        else:
            value = json.loads(a.set.read_text(encoding="utf-8"))
            rows = [json.loads(x) for x in a.replies.read_text(encoding="utf-8").splitlines() if x.strip()]
            report = score(value, {r["id"]: r["text"] for r in rows if r.get("ok") and isinstance(r.get("text"), str)})
            write(a.out, report)
            print(LABEL)
            for n, f in report["forms"].items():
                print("%s: read %d of %d; faults put right %d of %d; clean left alone %d of %d; not read %s" % (
                    n, f["read"]["count"], f["read"]["of"], f["faults_put_right"]["count"], f["faults_put_right"]["of"],
                    f["clean_left_alone"]["count"], f["clean_left_alone"]["of"], f["not_read_by_reason"]))
        return 0
    except (ogl.Refused, oq.Refused, ValueError, OSError) as exc:
        print("refused: %s" % exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
