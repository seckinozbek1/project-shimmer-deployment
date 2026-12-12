#!/usr/bin/env python3
"""The Tier 0 development set (D-1479, G-20261212-1045): fresh UK OGL v3.0 pages with one fault planted by code, about a
quarter left clean, made by tools/output_quality_ogl.py's own fetch and plant steps. No reason run: the planted fault is
the only key. Nothing here is a training target.

    py -3.12 -X utf8 tools/tier0_dev_set.py fetch --cache DIR --out SOURCES.json --known ...
    py -3.12 -X utf8 tools/tier0_dev_set.py build --sources SOURCES.json --out DIR --known ...

    --known: --batch1 FILE (default benchmark/baselines/output_quality/ogl_batch_1.json), --training FILE (repeatable:
    rows .jsonl or a training .json), --provenance FILE (repeatable: output_quality_ogl.py assemble's provenance)

fetch  draws pages as output_quality_ogl.fetch does, with config/tier0_dev.json's seed and draw; a drawn page whose URL
       batch 1, the training rows or the 95 documents of the set already hold is never fetched, and the fetch stops at
       pages_most kept pages. The site's refusal stops it (output_quality_ogl.Client).
build  plants with output_quality_ogl.plant, every known document held apart (its page, any run of eight words, any
       sentence), renames the documents dev-NNNN, and writes DIR/dev_batch.json and DIR/manifest.json: the seed, each
       document's license (in the batch, as the tool records it), the split into a choose part and a report part
       (stratified by clean against faulty, by its own recorded seed), and the overlap proof: no dev document shares a
       source URL, or any 12 words in a row of its page text or of the text shown, with the set, batch 1 or the training
       rows. A set that fails the proof is refused and nothing is written.

--config names the set's config (default config/tier0_dev.json, v1). v2 (config/tier0_dev_v2.json, D-1493) plants the
thirteen kinds with Markdown kept, takes pages until every kind has per_kind_least keyed faulty documents (kinds still
short named in the manifest) and must be held apart from v1: --known-batch output/tier0_dev/dev_batch.json.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import random
import re
import sys
import urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
import output_quality_ogl as ogl  # noqa: E402
import output_quality_set as oqs  # noqa: E402

ROOT = HERE.parent
CONFIG = ROOT / "config" / "tier0_dev.json"
BATCH1 = ROOT / "benchmark" / "baselines" / "output_quality" / "ogl_batch_1.json"
SCHEMA = "tier0-dev-batch-v1"
MANIFEST_SCHEMA = "tier0-dev-manifest-v1"
GOV = "https://www.gov.uk"
CHOOSE, REPORT = "choose", "report"


class Refused(SystemExit):
    pass


def need(ok, why):
    if not ok:
        raise Refused("refused: " + why)


def settings(path=CONFIG):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


PLANT_KEYS = ("fault_kinds", "markdown", "window", "prefer_kinds", "balance", "body_types")


def ogl_cfg(dev, base=None):
    """output_quality_ogl.json with the development set's own seed, draw, clean share and decision; a set that names
    them (config/tier0_dev_v2.json, D-1493) also its fault kinds, the more kinds' file, Markdown, the window and the
    balance by kind."""
    cfg = dict(base or ogl.config())
    cfg.update(seed=dev["seed"], draw=dev["draw"], clean_share=dev["clean_share"], decision=dev["decision"])
    cfg.update({k: dev[k] for k in PLANT_KEYS if k in dev})
    if dev.get("more_kinds"):
        cfg["more"] = ogl.more_kinds(ROOT / dev["more_kinds"])
    return cfg


def norm(url):
    return (url or "").rstrip("/")


WIDEN = 8


def place(d):
    """(start, end) of the planted words in `shown`: the one place of `old` where putting the fault's new words gives
    the page's `text` back. Never the first match of the words alone: they may stand elsewhere too."""
    text, shown, old, new = d["text"], d["shown"], d["fault"]["old"], d["fault"]["new"]
    at = [i for i in range(len(shown)) if shown.startswith(old, i) and shown[:i] + new + shown[i + len(old):] == text]
    need(len(at) == 1, "%s: not one place of the planted words gives the page's text back" % d["id"])
    return at[0], at[0] + len(old)


def key_of(d):
    """(the document as tools/tier0_probe_score.py reads it, its planted faults: [] for a clean one). The fault's place comes from where
    text and shown differ; its words are widened a word at a time, the same words on both sides, until the input copied
    unchanged no longer reads as the fault put right (output_quality_set.fixed reads three neighbours, and the right
    words with those neighbours may stand elsewhere in the document). Refused when no width does that."""
    doc = {"id": d["id"], "text": d["shown"]}
    if d["fault"] is None:
        return doc, []
    text, shown = d["text"], d["shown"]
    s, e = place(d)
    grow = len(text) - len(shown)
    for _ in range(WIDEN):
        f = {"find": shown[s:e], "accept": [text[s:e + grow]], "start": s, "end": e}
        if oqs.score_reply(doc, oqs.COPY, [f])[0]["fault_fixed"] == 0:
            return doc, [f]
        left = len(shown[:s].rstrip())
        s = left - len(re.search(r"\S*$", shown[:left]).group(0))
        e += len(re.match(r"\s*\S*", shown[e:]).group(0))
    need(False, "%s: copying the document unchanged reads as the fault put right at every width" % d["id"])


# ---- what is already known --------------------------------------------------------------------------------------

def document_in(user, template):
    """The document a training prompt asks about: the text after the form's own words; the whole prompt otherwise."""
    head = template.split("{text}")[0]
    return user[len(head):] if user.startswith(head) else user


def known_groups(batch1=BATCH1, training=(), provenance=(), set_docs=None, batches=()):
    """{group: [{id, text, source: {url}}]}: the set's 95, batch 1 (page text and the text shown), the training rows,
    and each earlier development batch named (`batches`, D-1493: a v2 set shares nothing with v1)."""
    template = oqs._read("prompt.json")["template"]
    docs = (oqs.documents() + oqs.documents("second")) if set_docs is None else set_docs
    groups = {"set": [{"id": "set:" + d["id"], "text": d["text"], "source": {"url": (d.get("source") or {}).get("url", "")}}
                      for d in docs]}
    b1 = json.loads(Path(batch1).read_text(encoding="utf-8"))
    groups["ogl_batch_1"] = [{"id": "b1:%s:%s" % (d["id"], side), "text": d[side], "source": {"url": d["url"]}}
                             for d in b1["documents"] for side in ("text", "shown")]
    urls = {}
    for p in provenance:
        for r in json.loads(Path(p).read_text(encoding="utf-8"))["rows"]:
            urls[r["id"]] = r.get("url", "")
    rows = []
    for path in training:
        text = Path(path).read_text(encoding="utf-8")
        got = json.loads(text)["rows"] if str(path).endswith(".json") else [json.loads(x) for x in text.splitlines() if x.strip()]
        rows += [{"id": "tr:%d:%s" % (len(rows) + n, r["id"]), "text": document_in(r["user"], template),
                  "source": {"url": urls.get(r["id"], "")}} for n, r in enumerate(got)]
    groups["training_rows"] = rows
    for n, path in enumerate(batches, 1):
        b = json.loads(Path(path).read_text(encoding="utf-8"))
        groups["dev_batch_%d" % n] = [{"id": "dv%d:%s:%s" % (n, d["id"], side), "text": d[side], "source": {"url": d["url"]}}
                                      for d in b["documents"] for side in ("text", "shown")]
    need(all(groups.values()), "a known group is empty: %s" % ", ".join(k for k, v in groups.items() if not v))
    return groups


def known_urls(groups):
    return {norm(d["source"]["url"]) for g in groups.values() for d in g if d["source"].get("url")}


# ---- fetch ------------------------------------------------------------------------------------------------------

def fetch(cache, dev, urls, cfg=None, client=None, today=None, emit=print):
    cfg = cfg or ogl_cfg(dev)
    client = client or ogl.Client(cfg, cache)
    today = today or datetime.date.today().isoformat()
    rng = random.Random(cfg["seed"])
    pages, skipped, known = [], 0, 0
    for ctype, path in ogl.draw(client, cfg, rng):
        if len(pages) >= dev["pages_most"]:
            break
        if norm(GOV + path) in urls:
            known += 1
            continue
        try:
            got = ogl.page_of(client, cfg, ctype, path, today)
        except urllib.error.HTTPError as exc:
            emit("skipped %s: %d" % (path, exc.code))
            got = None
        except ValueError:
            got = None
        if got is not None and norm(got["url"]) in urls:
            known += 1
        elif got is None:
            skipped += 1
        else:
            pages.append(got)
    return {"schema": ogl.SOURCES_SCHEMA, "decision": cfg["decision"], "fetched": today, "pages": pages,
            "skipped": skipped, "known_not_fetched": known}


# ---- build ------------------------------------------------------------------------------------------------------

def held_of(groups):
    return [d for g in groups.values() for d in g]


UNKEYED = "the input copied unchanged reads as the fault put right (its right words stand elsewhere in the document)"


def keyed(value):
    """The planted batch without the documents whose key cannot tell a fix from the input copied (key_of refuses),
    each counted under `refused`."""
    kept, refused = [], dict(value["refused"])
    for d in value["documents"]:
        try:
            key_of(d)
            kept.append(d)
        except Refused:
            refused[UNKEYED] = refused.get(UNKEYED, 0) + 1
    return dict(value, documents=kept, refused=refused)


def by_kind(docs):
    out = {}
    for d in docs:
        k = d["fault"]["kind"] if d["fault"] else "clean"
        out[k] = out.get(k, 0) + 1
    return out


def plant_most(sources, cfg, held, most, least=0):
    """output_quality_ogl.plant over the first pages that give `most` keyed documents and, where `least` is set
    (D-1493), at least `least` keyed faulty documents of every kind the config plants (all pages when they give
    fewer)."""
    pages = sources["pages"]
    n = min(len(pages), most)
    kinds = ogl.kind_list(cfg)
    while True:
        value = keyed(ogl.plant(dict(sources, pages=pages[:n]), cfg, held))
        short = most - len(value["documents"])
        got = by_kind(value["documents"])
        lacking = [k for k in kinds if got.get(k, 0) < least]
        if (short <= 0 and not lacking) or n >= len(pages):
            return value, n
        n = min(len(pages), n + max(short, 10 if lacking else 0))


def overlap(docs, groups, run):
    """{group: {documents, by_url, by_words}}: how many dev documents share a source URL, or any `run` words in a row of
    the page text or of the text shown, with each known group. All zero is the proof."""
    out = {}
    for name, held in groups.items():
        urls = {norm(d["source"]["url"]) for d in held if d["source"].get("url")}
        words = set().union(*(ogl.shingles(d["text"], run) for d in held))
        out[name] = {"documents": len(held),
                     "by_url": sum(norm(d["url"]) in urls for d in docs),
                     "by_words": sum(bool((ogl.shingles(d["text"], run) | ogl.shingles(d["shown"], run)) & words) for d in docs)}
    return out


def proven(proof):
    return all(v["by_url"] == 0 and v["by_words"] == 0 for v in proof.values())


def split_of(docs, seed, share):
    """{id: choose | report}: clean and faulty documents apart, each ranked by the seed, the first `share` to choose."""
    out = {}
    for clean in (True, False):
        ids = sorted((d["id"] for d in docs if (d["fault"] is None) == clean),
                     key=lambda i: ogl.sha("%s:%s" % (seed, i)))
        k = round(len(ids) * share)
        out.update({i: CHOOSE if n < k else REPORT for n, i in enumerate(ids)})
    return out


def digest(value):
    return ogl.sha(json.dumps({k: v for k, v in value.items() if k != "sha256"}, sort_keys=True, ensure_ascii=False))


def build(sources, dev, groups, cfg=None, inputs=None, today=None, config_path=CONFIG):
    """(dev batch, manifest); refused when the overlap proof does not hold."""
    cfg = cfg or ogl_cfg(dev)
    held = held_of(groups)
    planted, used = plant_most(sources, cfg, held, dev["documents_most"], dev.get("per_kind_least", 0))
    docs = []
    for n, d in enumerate(planted["documents"], 1):
        docs.append(dict(d, id="dev-%04d" % n, planted_as=d["id"]))
    proof = overlap(docs, groups, dev["overlap_run"])
    need(proven(proof), "the overlap proof fails: %s" % json.dumps(proof, sort_keys=True))
    split = split_of(docs, dev["split"]["seed"], dev["split"]["choose_share"])
    for d in docs:
        d["part"] = split[d["id"]]
    value = {"schema": ogl.BATCH_SCHEMA, "purpose": "development", "decision": dev["decision"], "seed": dev["seed"],
             "config_sha256": ogl.sha(json.dumps(cfg, sort_keys=True)), "planted_by": planted["planted_by"],
             "documents": docs, "refused": planted["refused"],
             "note": "The Tier 0 development set: `text` is the page's own words, `shown` the document the model is asked "
                     "about, `fault` the planted key (null: left clean). Never a training target; no reason was written."}
    value["sha256"] = digest(value)
    ogl.check_batch(value, held)
    by_kind, licenses = {}, {}
    for d in docs:
        k = d["fault"]["kind"] if d["fault"] else "clean"
        by_kind[k] = by_kind.get(k, 0) + 1
        licenses[d["license"]] = licenses.get(d["license"], 0) + 1
    parts = {p: {"clean": sum(split[d["id"]] == p and d["fault"] is None for d in docs),
                 "faulty": sum(split[d["id"]] == p and d["fault"] is not None for d in docs)} for p in (CHOOSE, REPORT)}
    manifest = {"schema": MANIFEST_SCHEMA, "decision": dev["decision"], "made": today or datetime.date.today().isoformat(),
                "seed": dev["seed"], "split_seed": dev["split"]["seed"], "choose_share": dev["split"]["choose_share"],
                "config_file": Path(config_path).name,
                "config_sha256": sha_bytes(Path(config_path).read_bytes()) if Path(config_path).is_file() else None,
                "ogl_config_sha256": value["config_sha256"], "batch_file": "dev_batch.json", "batch_sha256": value["sha256"],
                "documents": len(docs), "clean": sum(d["fault"] is None for d in docs),
                "clean_share": sum(d["fault"] is None for d in docs) / len(docs) if docs else None,
                "by_kind": by_kind, "refused": planted["refused"], "pages_used": used, "pages_fetched": len(sources["pages"]),
                "licenses": licenses, "license_per_document": "dev_batch.json documents[].license, license_stated, url, fetched",
                "split": {"parts": parts, "ids": {p: sorted(i for i, v in split.items() if v == p) for p in (CHOOSE, REPORT)}},
                "overlap": {"run": dev["overlap_run"], "groups": proof, "proven": True}, "inputs": inputs or {},
                "key": "the planted fault only (documents[].fault: old words in `shown`, the page's words); no reason run",
                "kinds": ogl.kind_list(cfg), "markdown": bool(cfg.get("markdown")),
                "per_kind_least": dev.get("per_kind_least", 0),
                "kinds_short": sorted(k for k in ogl.kind_list(cfg) if by_kind.get(k, 0) < dev.get("per_kind_least", 0)),
                "not_planted": {k: "prompt and annotation only, no planted items" for k in ogl.named_kinds(cfg)
                                if not ogl.planted_kind(cfg, k)},
                "copy_baseline": copy_baseline(docs),
                "kinds_short_note": "too few to measure; left to prompt and annotation: no per-kind figure or claim is "
                                    "made for a kind under kinds_short (D-1493, separate check of 2ccad5a5)",
                "note": "Code planted the decidable kinds listed under `kinds` only, so this set is easier than real "
                        "documents (D-1479)."}
    return value, manifest


def copy_baseline(docs):
    """The input copied unchanged, scored on every document by its key: fault_fixed 0 on every faulty one and
    left_alone 1 on every clean one, or the set is refused."""
    fixed, alone = [], []
    for d in docs:
        doc, faults = key_of(d)
        row = oqs.score_reply(doc, oqs.COPY, faults)[0]
        (fixed if faults else alone).append(row["fault_fixed"] if faults else row["left_alone"])
    need(all(x == 0 for x in fixed) and all(x == 1 for x in alone),
         "copying the input scores a fix on a faulty document or fails a clean one")
    return {"faulty": len(fixed), "fault_fixed": sum(fixed), "clean": len(alone), "left_alone": sum(alone)}


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def summary(manifest):
    p = manifest["split"]["parts"]
    return "%d documents, %d clean (%.2f); by kind %s; choose %d+%d, report %d+%d (clean+faulty); overlap proven" % (
        manifest["documents"], manifest["clean"], manifest["clean_share"],
        ", ".join("%s %d" % kv for kv in sorted(manifest["by_kind"].items())),
        p[CHOOSE]["clean"], p[CHOOSE]["faulty"], p[REPORT]["clean"], p[REPORT]["faulty"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    f, b = sub.add_parser("fetch"), sub.add_parser("build")
    f.add_argument("--cache", type=Path, required=True)
    b.add_argument("--sources", type=Path, required=True)
    for x in (f, b):
        x.add_argument("--out", type=Path, required=True)
        x.add_argument("--batch1", type=Path, default=BATCH1)
        x.add_argument("--training", type=Path, action="append", default=[])
        x.add_argument("--provenance", type=Path, action="append", default=[])
        x.add_argument("--known-batch", type=Path, action="append", default=[],
                       help="an earlier development batch held apart like the others (v2: the v1 dev_batch.json)")
        x.add_argument("--config", type=Path, default=CONFIG, help="config/tier0_dev.json, or config/tier0_dev_v2.json")
    o = ap.parse_args(argv)
    try:
        dev = settings(o.config)
        need(o.training and o.provenance, "the training rows and their provenance are named")
        need(not dev.get("known_batches_least") or len(o.known_batch) >= dev["known_batches_least"],
             "this set must be held apart from the earlier development batch: name it with --known-batch")
        groups = known_groups(o.batch1, o.training, o.provenance, batches=o.known_batch)
        if o.what == "fetch":
            need(not o.out.exists(), "the output file exists")
            value = fetch(o.cache, dev, known_urls(groups))
            write(o.out, value)
            print("%d pages kept, %d skipped, %d already known and not fetched" % (
                len(value["pages"]), value["skipped"], value["known_not_fetched"]))
            return 0
        need(not (o.out / "dev_batch.json").exists() and not (o.out / "manifest.json").exists(), "the output files exist")
        inputs = {str(p.as_posix()): sha_bytes(Path(p).read_bytes())
                  for p in (o.sources, o.batch1, *o.training, *o.provenance, *o.known_batch)}
        value, manifest = build(json.loads(o.sources.read_text(encoding="utf-8")), dev, groups, inputs=inputs,
                                config_path=o.config)
        o.out.mkdir(parents=True, exist_ok=True)
        write(o.out / "dev_batch.json", value)
        write(o.out / "manifest.json", manifest)
        print(summary(manifest))
    except (Refused, ValueError, KeyError, OSError) as exc:
        print(exc if isinstance(exc, Refused) else "refused: %s %s" % (type(exc).__name__, exc))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
