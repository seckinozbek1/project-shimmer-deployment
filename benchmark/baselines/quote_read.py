#!/usr/bin/env python3
"""The "Shimmer with quote gate and fallback" scorer, arm (d) (NEWPOOLS_PREREG sections 11 and 12).

It builds on fallback_read.py unchanged (which builds on beta_read.py unchanged) and adds one arm. Python
only, no model. Per item, s = Shimmer's label, b = B1's label, both as fallback_read reads them:

1. s is ABSTAIN, empty, unreadable or outside the label set: final = b (as fallback_read does; if b is
   unreadable too, ABSTAIN, wrong).
2. Else if b is readable and s != b: s is kept only if at least one Shimmer finding for that item's rule
   passes the gate; otherwise final = b. A finding passes when it carries at least one quote field (`quote`,
   `quote_b`; no other field is read) and every quote field it carries, after Unicode NFC and whitespace
   collapse only (case kept, no number-format change: "1,000" is not "1000"), has at least 12 characters and
   at least 2 whitespace-split tokens and is found verbatim in the document text the run read (likewise
   normalised). A label reached with no finding counts as no quote, so final = b.
3. Else final = s.

Findings: the B3 run's typed records (logs/agent_bus.jsonl, read by benchmark/adapters/common/records.py as
the adapters' labeller reads them), those whose `source_rule_id` equals the item's rule id (case folded), prior
relations left out as the labeller leaves them out; any verdict.

Document text: the text of the run itself, never the answer key. Order: (1) `<doc text dir>/<document id>.md`
when a directory is given for the set (the bundle's context file, the very file the run read); (2) otherwise the
exact payload texts of the run's saved model calls (`audit/model_replies/*.json`, field payload.text, which is
what the model was shown; JSON escapes are also read in their plain form). A run that keeps neither has no text:
every quote of it fails.

Items are taken in item id order. An item with no Shimmer label is ABSTAIN, so it goes to B1 (n of N shown).
If a set's runs hold no readable quote field at all, the arm is "not scored: no quote fields" for that set.

Reported beside the (a), (b), (c) figures of fallback_read: (d) full coverage with coverage, its paired
difference against B1 (the same BCa cluster bootstrap, seed and resamples), the count where rule 2 applied and
how many kept Shimmer and how many took B1, and of each how many were right; exact McNemar (two-sided) for (d)
against B1 and for (a) against B1; a two-sided exact sign test over the items where rule 2 took B1 in place of
Shimmer (wins: B1 right and Shimmer wrong; losses: Shimmer right and B1 wrong). Arm (d) is not a bar.

    py -3.12 -X utf8 benchmark/baselines/quote_read.py read
        --reading cd|st_a|st_b --set-file SET_IDS --keys KEY [KEY ...] (--b3-session S [...] | --b3-runs RUNS.json)
        [--doc-text-dir DIR] --b1-pass PROMPTS RUN [--b1-pass PROMPTS RUN ...]   (repeat the block for each set)
        --k 1 --out REPORT.json [--log LOG]
    py -3.12 -X utf8 benchmark/baselines/quote_read.py read --plan PLAN.json

PLAN.json is fallback_read's, with an optional "doc_text_dir" in each set. Prints counts and figures only;
writes one JSON report and refuses to overwrite it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402  (arm (c), imported unchanged)

beta_read = fr.beta_read
gate_score = fr.gate_score
ABSTAIN = fr.ABSTAIN
LEVEL = fr.LEVEL
RESAMPLES = fr.RESAMPLES
K = fr.K

from common import mapping, records  # noqa: E402

SCHEMA = "quote-read-v1"
FALLBACK_READ_SHA256 = "21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa"
QUOTE_FIELDS = ("quote", "quote_b")
MIN_CHARS = 12
MIN_TOKENS = 2
CLAIM_RELATION = "claim_not_met"
NOT_SCORED = "not scored: no quote fields"


def pinned_fallback(path=None):
    """fallback_read.py must be the file whose SHA-256 NEWPOOLS_PREREG section 4 records; refused when it drifted."""
    got = hashlib.sha256(Path(path or fr.__file__).read_bytes()).hexdigest()
    if got != FALLBACK_READ_SHA256:
        raise ValueError("fallback_read.py is not the pinned file (SHA-256 %s)" % FALLBACK_READ_SHA256[:8])


def pinned_sources():
    pinned_fallback()
    fr.pinned_source()


# ---------------------------------------------------------------------------
# the quote gate


def norm(text) -> str:
    """Unicode NFC, then whitespace collapsed to single spaces. Nothing else: case and number formats are kept."""
    return " ".join(unicodedata.normalize("NFC", str(text)).split())


def quote_fields(record) -> list:
    """The quote fields a finding carries, as (name, value): `quote` and `quote_b` only; an empty or missing one is
    not carried; a value that is not text is carried (and will fail)."""
    out = []
    for name in QUOTE_FIELDS:
        if name == "quote_b" and str(record.get("relation") or "").casefold() == CLAIM_RELATION:
            continue    # section 13: quote_b of a claim_not_met finding is the rule's own text, not read
        v = record.get(name)
        if v is None or (isinstance(v, str) and not v.strip()):
            continue
        out.append((name, v))
    return out


def long_enough(normed: str) -> bool:
    return len(normed) >= MIN_CHARS and len(normed.split()) >= MIN_TOKENS


def finding_passes(record, text_norm: str) -> bool:
    """True when the finding carries at least one quote field and every field it carries is long enough and
    found verbatim (after NFC and whitespace collapse) in the normalised document text."""
    fields = quote_fields(record)
    if not fields:
        return False
    for _name, value in fields:
        if not isinstance(value, str):
            return False
        n = norm(value)
        if not long_enough(n) or n not in text_norm:
            return False
    return True


_UNICODE_ESC = re.compile(r"\\u([0-9a-fA-F]{4})")


def _plain_form(text: str) -> str:
    """A payload text with its JSON string escapes undone (a unit embedded with json.dumps)."""
    out = _UNICODE_ESC.sub(lambda m: chr(int(m.group(1), 16)), text)
    return out.replace('\\"', '"').replace("\\n", "\n").replace("\\t", "\t").replace("\\\\", "\\")


def document_text(run_dir, document_id, text_dir=None) -> str:
    """The document text the run read (module docstring); "" when none is kept."""
    if text_dir:
        path = Path(text_dir) / (str(document_id) + ".md")
        if path.is_file():
            return path.read_text(encoding="utf-8")
    folder = Path(run_dir) / "audit" / "model_replies"
    parts = []
    if folder.is_dir():
        for path in sorted(folder.glob("*.json")):
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(rec, dict) or rec.get("sensitive"):
                continue
            if rec.get("doc_id") and str(rec.get("doc_id")) != str(document_id):
                continue
            payload = rec.get("payload")
            text = payload.get("text") if isinstance(payload, dict) else None
            if isinstance(text, str):
                parts.append(text)
                parts.append(_plain_form(text))
    return "\n".join(parts)


def run_records(run_dir, document_id) -> list:
    """The run's typed records from the bus, as the adapters' labeller reads them."""
    return records.read_records(run_dir, document_id, mapping.RECORD_SOURCE["B3"])["records"]


def item_findings(recs, rule_id) -> list:
    """The records of the item's rule: same rule id (case folded), prior relations left out."""
    rid = mapping._fold(rule_id)
    return [r for r in recs if mapping._fold(r.get("source_rule_id")) == rid
            and r.get("relation") not in mapping.PRIOR_RELATIONS]


NO_RELATION = "(no relation)"
NO_FINDING = "no finding"
NO_PASSING = "no passing finding"


def quote_gate_detail(table, runs, text_dir=None):
    """({item id: label}, any readable quote field in the set's runs). The label is the relation of the first passing
    finding in record order ("(no relation)" when it has none), else "no finding" (no record of the item's rule) or
    "no passing finding". `table` is {item id: (document id, rule id)}; `runs` is {document id: run folder}."""
    cache = {}
    labels = {}
    seen_quote = False
    for i in sorted(table):
        doc, rule = table[i]
        if doc not in runs:
            labels[i] = NO_FINDING
            continue
        if doc not in cache:
            recs = run_records(runs[doc], doc)
            cache[doc] = (recs, norm(document_text(runs[doc], doc, text_dir)))
            seen_quote = seen_quote or any(quote_fields(r) for r in recs)
        recs, text = cache[doc]
        found = item_findings(recs, rule)
        good = next((f for f in found if finding_passes(f, text)), None)
        labels[i] = (str(good.get("relation") or NO_RELATION) if good is not None else (NO_PASSING if found else NO_FINDING))
    return labels, seen_quote


def is_pass(label) -> bool:
    return label not in (NO_FINDING, NO_PASSING)


def quote_gate(table, runs, text_dir=None):
    """({item id: True when a finding of the item's rule passes the gate}, any readable quote field in the set's runs)."""
    labels, seen = quote_gate_detail(table, runs, text_dir)
    return {i: is_pass(v) for i, v in labels.items()}, seen


# ---------------------------------------------------------------------------
# the arm


def sign_test_exact(wins: int, losses: int) -> float:
    """Two-sided exact sign test (binomial, p = 0.5) over wins and losses; ties are not in it."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def build_quote_arm(system, b1, labels, passes, relations=None):
    """(rows of arm (d), counts, coverage) from Shimmer's and B1's {rows, empty} and {item id: gate passed}."""
    fr.build_arms(system, b1, labels)          # the same checks fallback_read makes (same items, gold, cluster)
    s_by = {r["item_id"]: r for r in system["rows"]}
    b_by = {r["item_id"]: r for r in b1["rows"]}
    s_bad = fr.unreadable_reasons(system, labels)
    b_bad = fr.unreadable_reasons(b1, labels)
    rows = []
    applied = kept = took = kept_right = took_right = wins = losses = 0
    split = {}
    for i in sorted(s_by):
        s, b = s_by[i], b_by[i]
        s_ok, b_ok = i not in s_bad, i not in b_bad
        if not s_ok:
            final = b["label"] if b_ok else ABSTAIN
        elif b_ok and b["label"] != s["label"]:
            applied += 1
            rel = (relations or {}).get(i) or ("passing" if passes.get(i, False) else NO_FINDING)
            cell = split.setdefault(rel, {"applied": 0, "kept_shimmer_right": 0, "kept_shimmer_wrong": 0,
                                          "took_b1_right": 0, "took_b1_wrong": 0})
            cell["applied"] += 1
            if passes.get(i, False):
                final = s["label"]
                kept += 1
                kept_right += s["label"] == s["gold"]
                cell["kept_shimmer_right" if s["label"] == s["gold"] else "kept_shimmer_wrong"] += 1
            else:
                final = b["label"]
                took += 1
                took_right += b["label"] == s["gold"]
                cell["took_b1_right" if b["label"] == s["gold"] else "took_b1_wrong"] += 1
                wins += b["label"] == s["gold"] and s["label"] != s["gold"]
                losses += s["label"] == s["gold"] and b["label"] != s["gold"]
        else:
            final = s["label"]
        rows.append({"item_id": i, "cluster": s["cluster"], "gold": s["gold"], "label": final})
    n = len(rows)
    unreadable = sum(1 for r in rows if r["label"] == ABSTAIN or r["label"] not in labels)
    counts = {"items": n, "rule2_applied": applied,
              "rule2_kept_shimmer": kept, "rule2_kept_shimmer_right": kept_right, "rule2_kept_shimmer_wrong": kept - kept_right,
              "rule2_took_b1": took, "rule2_took_b1_right": took_right, "rule2_took_b1_wrong": took - took_right,
              "sign_wins": int(wins), "sign_losses": int(losses), "sign_test_p": round(sign_test_exact(wins, losses), 6),
              "final_unreadable": unreadable, "by_relation": dict(sorted(split.items()))}
    return rows, counts, (n - unreadable) / n


def add_quote(prepared_set, system, b1, passes, any_quote, relations=None):
    """The prepared set (fallback_read's form) with arm (d) beside it."""
    s = dict(prepared_set)
    if not any_quote:
        s.update(quote_scored=False, quote_note=NOT_SCORED)
        return s
    rows, counts, cov = build_quote_arm(system, b1, fr.label_set(s["benchmark"], s["setting"]), passes, relations)
    s["arms"] = dict(s["arms"], quote=rows)
    s.update(quote_scored=True, quote_counts=counts, quote_coverage=cov, quote_note=None)
    return s


# ---------------------------------------------------------------------------
# figures


def _d_set(s):
    """The set as fallback_read's paired_difference reads it, with arm (d) in the place of the fallback arm."""
    return dict(s, arms={"fallback": s["arms"]["quote"], "b1": s["arms"]["b1"]})


def quote_entry(s, resamples=RESAMPLES):
    if not s.get("quote_scored"):
        return {"scored": False, "note": s["quote_note"]}
    rows = s["arms"]["quote"]
    diff = fr.paired_difference([_d_set(s)], "item", resamples)
    a, b, p = fr.mcnemar_exact(rows, s["arms"]["b1"])
    sa, sb, sp = fr.mcnemar_exact(s["arms"]["shimmer"], s["arms"]["b1"])
    return {"scored": True,
            "figure": fr._r(gate_score.measure(s["benchmark"], fr._pairs(rows), s["setting"])),
            "coverage": fr._r(s["quote_coverage"]), "coverage_line": "%.1f percent readable" % (100 * s["quote_coverage"]),
            "counts": s["quote_counts"], "quote_minus_b1": diff,
            "mcnemar_exact_quote_vs_b1": {"quote_right_b1_wrong": a, "b1_right_quote_wrong": b, "p": fr._r(p)},
            "mcnemar_exact_shimmer_vs_b1": {"shimmer_right_b1_wrong": sa, "b1_right_shimmer_wrong": sb, "p": fr._r(sp)},
            "sign_test_exact": {"wins_b1_right_shimmer_wrong": s["quote_counts"]["sign_wins"],
                                "losses_shimmer_right_b1_wrong": s["quote_counts"]["sign_losses"],
                                "p": s["quote_counts"]["sign_test_p"]}}


def score_quote_sets(sets, resamples=RESAMPLES):
    """(report sets with arm (d) added, pooled (c) as fallback_read gives it, pooled (d) over the scored sets)."""
    report_sets, pooled_c = fr.score_sets(sets, resamples)
    for entry, s in zip(report_sets, sets):
        entry["quote_gate"] = quote_entry(s, resamples)
    scored = [s for s in sets if s.get("quote_scored")]
    pooled_d = None
    if len(scored) > 1:
        dsets = [_d_set(s) for s in scored]
        pooled_d = {"sets": [s["reading"] for s in scored], "items": sum(s["counts"]["items"] for s in scored)}
        for mode, name in (("item", "item_weighted"), ("equal", "set_equal")):
            pooled_d[name] = fr.paired_difference(dsets, mode, resamples)
    return report_sets, pooled_c, pooled_d


# ---------------------------------------------------------------------------
# reading the sets


def item_rules(by_key):
    """{item id: (document id, rule id)} through the scorer's item_table (no gold)."""
    import doc_judge
    sc = doc_judge._score_corpus()
    table = {}
    for doc, key in by_key.items():
        for it in sc.item_table(key)["items"]:
            table[it["item_id"]] = (doc, it["rule_id"])
    return table


def prepare_set(spec, work):
    """One set's rows as fallback_read builds them, plus arm (d)."""
    reading = spec["reading"]
    if reading not in beta_read.READINGS:
        raise ValueError("the reading is cd, st_a or st_b")
    r = beta_read.READINGS[reading]
    benchmark, setting = r["benchmark"], r["setting"]
    set_file = spec["set_file"]
    _sha, listed = beta_read._listed(set_file, benchmark)
    by_key = beta_read.keys_by_document(spec["keys"])
    if spec.get("b3_runs"):
        runs = {d: Path(p) for d, p in json.loads(Path(spec["b3_runs"]).read_text(encoding="utf-8")).items()}
    else:
        runs, _no_run = beta_read.b3_runs(spec.get("b3_session") or [], benchmark, Path(work) / "entries")
    system = beta_read.shimmer_arm(benchmark, runs, by_key, set_file, Path(work) / "system")
    passes_in = [tuple(x) for x in spec.get("b1_pass") or []]
    if not passes_in:
        raise ValueError("no B1 pass given")
    b1 = beta_read.b1_arm(benchmark, passes_in, by_key, set_file, setting, Path(work) / "b1")
    if b1["rows"] is None:
        raise ValueError(b1["no_score"])
    base = fr.prepared(reading, listed, system, b1)
    relations, any_quote = quote_gate_detail(item_rules(by_key), runs, spec.get("doc_text_dir"))
    passes = {i: is_pass(v) for i, v in relations.items()}
    return add_quote(base, system, b1, passes, any_quote, relations)


def read(specs, out, *, k=None, log=None, resamples=RESAMPLES, build=None):
    """The one read of the sets: k = 1 logged for each set before any score, the report written once."""
    if k != K:
        raise ValueError("one look per set (k = 1): k is 1, not %r" % (k,))
    if not specs:
        raise ValueError("no set given")
    beta_read._settled()
    pinned_sources()
    out = Path(out)
    if out.exists():
        raise ValueError("the report file exists: a reading is written once")
    seen, lines, declared = set(), [], []
    for spec in specs:
        if spec.get("reading") not in beta_read.READINGS:
            raise ValueError("the reading is cd, st_a or st_b")
        if spec["reading"] in seen:
            raise ValueError("a reading is given once")
        seen.add(spec["reading"])
        r = beta_read.READINGS[spec["reading"]]
        d = gate_score.declared_set(spec["set_file"], r["benchmark"], r["set_name"])
        declared.append(d)
        lines.append("%s quote_read k=1 reading=%s set=%s set_sha256=%s logged before any score" % (
            time.strftime("%Y-%m-%dT%H:%M:%S%z"), spec["reading"], r["set_name"], d["set_sha256"]))
    log = Path(log) if log else out.with_name(out.name + ".k1.log")
    with open(log, "a", encoding="utf-8") as stream:
        for line in lines:
            stream.write(line + "\n")
        stream.flush()
    for line in lines:
        print(line)
    with tempfile.TemporaryDirectory(prefix="shimmer_quote_read_") as work:
        sets = [(build or prepare_set)(spec, Path(work) / ("set%d" % i)) for i, spec in enumerate(specs)]
        report_sets, pooled_c, pooled_d = score_quote_sets(sets, resamples)
    report = {"schema": SCHEMA, "rule": "NEWPOOLS_PREREG sections 11 and 12", "k_log": lines, "log_file": str(log),
              "beta_read": {"commit": fr.BETA_READ_COMMIT, "sha256": fr.BETA_READ_SHA256},
              "fallback_read": {"sha256": FALLBACK_READ_SHA256},
              "measure": "full coverage: ABSTAIN, empty, refused, unparsed, missing and outside-label-set count wrong",
              "quote_rule": {"fields": list(QUOTE_FIELDS), "min_chars": MIN_CHARS, "min_tokens": MIN_TOKENS,
                             "normalisation": "Unicode NFC and whitespace collapse only; case and number formats kept"},
              "sets": report_sets, "pooled": pooled_c, "pooled_quote_gate": pooled_d, "declared_sets": declared,
              "modules": {"benchmark/baselines/quote_read.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                          "benchmark/baselines/fallback_read.py": FALLBACK_READ_SHA256,
                          "benchmark/baselines/beta_read.py": fr.BETA_READ_SHA256}}
    with open(out, "x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report


def summary_lines(report):
    """Counts and figures only: no item id, label or gold. Arms (a) to (c) as fallback_read prints them, then (d)."""
    lines = fr.summary_lines(report)
    for s in report["sets"]:
        q = s["quote_gate"]
        if not q["scored"]:
            lines.append("set %s: quote gate and fallback (d): %s" % (s["reading"], q["note"]))
            continue
        c = q["counts"]
        lines.append("set %s (d) quote gate and fallback: %.4f, coverage %s" % (s["reading"], q["figure"], q["coverage_line"]))
        lines.append("  rule 2 applied on %d items: kept Shimmer %d (right %d, wrong %d), took B1 %d (right %d, wrong %d)" % (
            c["rule2_applied"], c["rule2_kept_shimmer"], c["rule2_kept_shimmer_right"], c["rule2_kept_shimmer_wrong"],
            c["rule2_took_b1"], c["rule2_took_b1_right"], c["rule2_took_b1_wrong"]))
        for rel, v in c["by_relation"].items():
            lines.append("  by relation %s: applied %d, kept Shimmer right %d wrong %d, took B1 right %d wrong %d" % (
                rel, v["applied"], v["kept_shimmer_right"], v["kept_shimmer_wrong"], v["took_b1_right"], v["took_b1_wrong"]))
        d = q["quote_minus_b1"]
        lines.append("  (d) minus B1: %s, %d percent interval %s" % (
            fr._words_points(d["value"]) if d["value"] is not None else "undefined", round(100 * LEVEL), d["interval"]))
        m, m2, t = q["mcnemar_exact_quote_vs_b1"], q["mcnemar_exact_shimmer_vs_b1"], q["sign_test_exact"]
        lines.append("  McNemar exact (d) against B1: %d against %d, p %s; (a) against B1: %d against %d, p %s" % (
            m["quote_right_b1_wrong"], m["b1_right_quote_wrong"], m["p"],
            m2["shimmer_right_b1_wrong"], m2["b1_right_shimmer_wrong"], m2["p"]))
        lines.append("  sign test exact over rule 2 B1 takes: wins %d, losses %d, p %s" % (
            t["wins_b1_right_shimmer_wrong"], t["losses_shimmer_right_b1_wrong"], t["p"]))
    p = report.get("pooled_quote_gate")
    if p:
        for name, label in (("item_weighted", "item-weighted"), ("set_equal", "set-equal")):
            d = p[name]
            lines.append("pooled %s over %s (%d items): (d) minus B1 %s, %d percent interval %s" % (
                label, ",".join(p["sets"]), p["items"], fr._words_points(d["value"]) if d["value"] is not None else "undefined",
                round(100 * LEVEL), d["interval"]))
    return lines


# ---------------------------------------------------------------------------
# command line


def _set_parser():
    p = argparse.ArgumentParser(prog="quote_read.py read (one set)", add_help=False)
    p.add_argument("--reading", required=True, choices=sorted(beta_read.READINGS))
    p.add_argument("--set-file", required=True)
    p.add_argument("--keys", nargs="+", required=True)
    p.add_argument("--b3-session", action="append", default=[])
    p.add_argument("--b3-runs")
    p.add_argument("--doc-text-dir")
    p.add_argument("--b1-pass", nargs=2, action="append", default=[], metavar=("PROMPTS", "RUN"))
    return p


def _specs_from_argv(rest):
    blocks, current = [], None
    for tok in rest:
        if tok == "--reading":
            current = []
            blocks.append(current)
        if current is None:
            raise ValueError("a set block starts with --reading")
        current.append(tok)
    specs = []
    for block in blocks:
        ns = _set_parser().parse_args(block)
        if bool(ns.b3_session) == bool(ns.b3_runs):
            raise ValueError("give --b3-session or --b3-runs, one of them, for each set")
        specs.append({"reading": ns.reading, "set_file": ns.set_file, "keys": ns.keys, "b3_session": ns.b3_session,
                      "b3_runs": ns.b3_runs, "b1_pass": ns.b1_pass, "doc_text_dir": ns.doc_text_dir})
    return specs


def _specs_from_plan(path):
    plan, specs = fr._specs_from_plan(path)
    for spec, s in zip(specs, plan["sets"]):
        spec["doc_text_dir"] = s.get("doc_text_dir")
    return plan, specs


def main(argv=None):
    top = argparse.ArgumentParser(prog="quote_read.py", description=__doc__.split("\n\n")[0])
    sub = top.add_subparsers(dest="command", required=True)
    p = sub.add_parser("read", allow_abbrev=False)
    p.add_argument("--plan")
    p.add_argument("--k", type=int)
    p.add_argument("--out")
    p.add_argument("--log")
    args, rest = top.parse_known_args(argv)
    try:
        if args.plan:
            if rest:
                raise ValueError("with --plan give no set flags")
            plan, specs = _specs_from_plan(args.plan)
            k = args.k if args.k is not None else plan.get("k")
            out = args.out or plan.get("out")
            log = args.log or plan.get("log")
        else:
            specs, k, out, log = _specs_from_argv(rest), args.k, args.out, args.log
        if out is None or k is None:
            raise ValueError("give --k and --out")
        report = read(specs, out, k=k, log=log)
    except SystemExit:
        raise
    except Exception as exc:
        print("quote_read stopped: %s" % beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    for line in summary_lines(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
