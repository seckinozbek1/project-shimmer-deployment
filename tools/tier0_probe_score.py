#!/usr/bin/env python3
"""The Tier 0 development probe, scored on the laptop (D-1479, G-20261212-1045): every arm's replies against the
development set's planted key, by tools/output_quality_set.py's own scoring, and a threshold on P(change).

    py -3.12 -X utf8 tools/tier0_probe_score.py --dev DIR/dev_batch.json --prompts T/prompts.json
                                                --probes RESULTS/probes.jsonl --out REPORT.json [--print-step 0.05]

The rule, fixed here before any result:
  - a threshold t makes the reply: the arm's change reply (its greedy reply where that begins with a change, else its
    forced reply) when P(change) >= t, otherwise "ANSWER: no change"; THRESHOLDS are 0.00 to 1.00 by 0.01;
  - t is chosen on the CHOOSE part alone, per arm: among the t whose fault_fixed count is at least BEFORE's own (its
    greedy replies, no threshold) on that part, the largest right count; a tie goes to the larger fault_fixed, then to
    the t nearest 0.5, then to the smaller t; no such t, no choice;
  - every reported figure is on the REPORT part alone (the split dev_batch.json carries, made by tools/tier0_dev_set.py
    with its recorded seed, stratified by clean against faulty): right, fault_fixed and left_alone with a 95 percent
    interval from resampling whole documents, and AUROC of P(change) for "the document has a fault" with a stratified
    bootstrap 95 percent interval;
  - P(change) is the first token of "CHANGE:" against the first token of "ANSWER: no change" (config/tier0_dev.json
    `contrast`): the second is the ANSWER token "ANSWER: edit" shares, so greedy replies beginning "ANSWER: edit" are
    counted per arm beside every figure;
  - a row the pod could not finish (an error, not ok, no probe) is an unreadable reply at every t, counted by reason;
    a refused answer pair (ChoiceRefused) stops the scoring;
  - the key's place and width are tools/tier0_dev_set.key_of's: where text and shown differ, never the first match;
  - the stop rule of D-1479, read on the report part: training goes on only if an adapter arm, at its chosen t, has right
    above BEFORE's greedy right while its fault_fixed is at least BEFORE's; otherwise "not shown".
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
import output_quality_set as oqs  # noqa: E402
import probe_ask  # noqa: E402
import tier0_dev_set  # noqa: E402

SCHEMA = "tier0-probe-report-v1"
THRESHOLDS = [round(i / 100, 2) for i in range(101)]
BEFORE = "before"
KEYED = ("right", "fault_fixed", "left_alone")
DRAWS, SEED = 10000, 20261212
CHOOSE, REPORT = "choose", "report"
GREEDY = "greedy"
REFUSED_PAIR = "ChoiceRefused"      # probe_ask.py writes the exception's name first: a declaration every call refuses


class Refused(SystemExit):
    pass


def need(ok, why):
    if not ok:
        raise Refused("refused: " + why)


def load(dev, prompts, rows):
    """{arm: {id: row}}, every arm and document once, each row a reply to the prompt it names."""
    need(prompts["dev_sha256"] == dev["sha256"], "the prompts are of another development batch")
    need(prompts.get("answers") == tier0_dev_set.settings()["probe"]["answers"], "the prompts' answers are not config/tier0_dev.json's")
    asked = {p["id"]: p["user_sha256"] for p in prompts["prompts"]}
    need(set(asked) == {d["id"] for d in dev["documents"]}, "the prompts are not the batch's documents")
    arms = [a["name"] for a in prompts["arms"]]
    need(BEFORE in arms, "no BEFORE arm")
    got = {a: {} for a in arms}
    for r in rows:
        need(r.get("arm") in got, "a row of an arm not asked")
        need(asked.get(r["item"]) == r["user_sha256"], "%s: a reply to another prompt" % r["id"])
        need(r["item"] not in got[r["arm"]], "%s: twice" % r["id"])
        need(not str(r.get("error") or "").startswith(REFUSED_PAIR),
             "%s: the tokenizer refused the answer pair; nothing is scored" % r["id"])
        got[r["arm"]][r["item"]] = r
    need(all(len(v) == len(asked) for v in got.values()), "an arm without a reply to every document")
    return got


def change_reply(row):
    if row["starts"] == probe_ask.CHANGE:
        return row["text"]
    return (row.get("forced") or {}).get("text")


def p_change(row):
    return None if failed(row) else row["probe"]["p_change"]


def failed(row):
    """A row the pod could not finish: an error, not ok, or no probe. It is scored as an unreadable reply at every t and
    counted by its reason; never read as its greedy reply."""
    return bool(row.get("error")) or not row.get("ok") or row.get("probe") is None


def reason_of(row):
    return str(row.get("error") or "").split(":")[0] or ("no probe" if row.get("probe") is None else "not ok")


class Scores:
    """Each document's three possible replies on each arm, scored once by output_quality_set.score_reply."""

    def __init__(self, dev, got):
        self.keys = {d["id"]: tier0_dev_set.key_of(d) for d in dev["documents"]}
        self.got, self.memo = got, {}

    def of(self, arm, i, which):
        if (arm, i, which) not in self.memo:
            row = self.got[arm][i]
            raw = {GREEDY: row["text"], "change": change_reply(row), "none": oqs.COPY, "failed": ""}[which]
            doc, faults = self.keys[i]
            self.memo[(arm, i, which)] = oqs.score_reply(doc, raw or "", faults)[0]
        return self.memo[(arm, i, which)]

    def at(self, arm, i, t):
        """The scored reply under threshold t (None: the greedy reply as it stands)."""
        row = self.got[arm][i]
        if failed(row):
            return self.of(arm, i, "failed")
        if t is None:
            return self.of(arm, i, GREEDY)
        p = p_change(row)
        return self.of(arm, i, "change" if p >= t and change_reply(row) is not None else "none")


def counts(rows):
    return {c: {"passed": sum(r[c] for r in rows if r[c] is not None), "of": sum(r[c] is not None for r in rows)} for c in KEYED}


def interval(values, draws=DRAWS, seed=SEED):
    """(share, low, high): whole documents resampled."""
    values = [v for v in values if v is not None]
    if not values:
        return None, None, None
    rng, n = random.Random(seed), len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    return sum(values) / n, oqs.percentile(means, 0.025), oqs.percentile(means, 0.975)


def auroc(pos, neg):
    """P(a faulty document's P(change) > a clean one's), ties a half."""
    if not pos or not neg:
        return None
    return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))


def auroc_interval(pos, neg, draws=DRAWS // 5, seed=SEED):
    """(AUROC, low, high): faulty and clean documents resampled apart (stratified bootstrap)."""
    point = auroc(pos, neg)
    if point is None:
        return None, None, None
    rng = random.Random(seed)
    got = sorted(auroc([pos[rng.randrange(len(pos))] for _ in pos], [neg[rng.randrange(len(neg))] for _ in neg])
                 for _ in range(draws))
    return point, oqs.percentile(got, 0.025), oqs.percentile(got, 0.975)


def choose(sweep, floor):
    """The chosen threshold by the rule of this file's docstring, or None. sweep: {t: counts}."""
    fit = [t for t in THRESHOLDS if sweep[t]["fault_fixed"]["passed"] >= floor]
    if not fit:
        return None
    return min(fit, key=lambda t: (-sweep[t]["right"]["passed"], -sweep[t]["fault_fixed"]["passed"], abs(t - 0.5), t))


def report(dev, prompts, rows):
    got = load(dev, prompts, rows)
    part = {d["id"]: d["part"] for d in dev["documents"]}
    need(set(part.values()) == {CHOOSE, REPORT}, "the batch has no choose and report parts")
    ids = {p: sorted(i for i, v in part.items() if v == p) for p in (CHOOSE, REPORT)}
    faulty = {d["id"] for d in dev["documents"] if d["fault"] is not None}
    s = Scores(dev, got)
    floor = counts([s.at(BEFORE, i, None) for i in ids[CHOOSE]])["fault_fixed"]["passed"]
    base_report = {i: s.at(BEFORE, i, None) for i in ids[REPORT]}
    cfg = tier0_dev_set.settings()["probe"]
    edit_surface = cfg["answer_edit_surface"]
    out = {"schema": SCHEMA, "dev_sha256": dev["sha256"], "contrast": cfg["contrast"],
           "thresholds": [THRESHOLDS[0], THRESHOLDS[-1], 0.01],
           "parts": {p: len(v) for p, v in ids.items()}, "before_fault_fixed_on_choose": floor, "arms": {}}
    for arm in got:
        sweep = {t: counts([s.at(arm, i, t) for i in ids[CHOOSE]]) for t in THRESHOLDS}
        t = choose(sweep, floor)
        figures = {}
        for name, th in (("greedy", None), ("chosen", t)):
            if name == "chosen" and t is None:
                continue
            here = {i: s.at(arm, i, th) for i in ids[REPORT]}
            fig = {}
            for c in KEYED:
                share, low, high = interval([here[i][c] for i in ids[REPORT]])
                fig[c] = dict(counts(here.values())[c], share=share, low=low, high=high)
            fig["right_against_before"] = oqs.paired({i: base_report[i]["right"] for i in ids[REPORT]},
                                                     {i: here[i]["right"] for i in ids[REPORT]})
            figures[name] = fig
        pos = [p_change(got[arm][i]) for i in ids[REPORT] if i in faulty and p_change(got[arm][i]) is not None]
        neg = [p_change(got[arm][i]) for i in ids[REPORT] if i not in faulty and p_change(got[arm][i]) is not None]
        a, lo, hi = auroc_interval(pos, neg)
        probed = [r for r in got[arm].values() if not failed(r)]
        reasons = {}
        for r in got[arm].values():
            if failed(r):
                reasons[reason_of(r)] = reasons.get(reason_of(r), 0) + 1
        out["arms"][arm] = {
            "failed_by_reason": reasons,
            "answer_edit_starts": sum((r.get("text") or "").lstrip().startswith(edit_surface) for r in got[arm].values()),
            "sweep_on_choose": {"%.2f" % k: v for k, v in sweep.items()}, "chosen_t": t, "report": figures,
            "auroc_report": {"value": a, "low": lo, "high": hi, "faulty": len(pos), "clean": len(neg)},
            "no_probe": sum(failed(r) for r in got[arm].values()),
            "probe_agrees_with_greedy": sum((r["probe"]["p_change"] >= 0.5) == (r["starts"] == probe_ask.CHANGE) for r in probed),
            "probed": len(probed),
            "reply_rules": oqs.reply_rule_counts({i: s.at(arm, i, None) for i, r in got[arm].items() if not failed(r)}),
            "declared_mass_low": sum(r["probe"]["declared_mass"] < 0.5 for r in probed)}
    b = out["arms"][BEFORE]["report"]["greedy"]
    shown = [arm for arm, v in out["arms"].items() if arm != BEFORE and "chosen" in v["report"]
             and v["report"]["chosen"]["right"]["passed"] > b["right"]["passed"]
             and v["report"]["chosen"]["fault_fixed"]["passed"] >= b["fault_fixed"]["passed"]]
    out["stop_rule"] = {"shown_by": shown, "verdict": "go on: %s" % ", ".join(shown) if shown else
                        "not shown: training stops, the rest of the package waits for his corrections and real data (D-1479)"}
    return out


def fmt(c):
    return "%d/%d" % (c["passed"], c["of"])


def lines(value, step=0.05):
    out = ["P(change): " + value["contrast"],
           "choose part %d, report part %d; BEFORE greedy fault_fixed on choose: %d" % (
               value["parts"][CHOOSE], value["parts"][REPORT], value["before_fault_fixed_on_choose"])]
    for arm, v in value["arms"].items():
        out.append("== %s (choose part; t, right, fault_fixed, left_alone)" % arm)
        for k, c in v["sweep_on_choose"].items():
            if round(float(k) / step, 6) % 1 == 0 or (v["chosen_t"] is not None and float(k) == v["chosen_t"]):
                out.append("  t %s  right %s  fault_fixed %s  left_alone %s%s" % (
                    k, fmt(c["right"]), fmt(c["fault_fixed"]), fmt(c["left_alone"]),
                    "  <- chosen" if v["chosen_t"] is not None and float(k) == v["chosen_t"] else ""))
        for name, fig in v["report"].items():
            out.append("  report part, %s%s: %s" % (name, "" if name == "greedy" else " t=%.2f" % v["chosen_t"], "; ".join(
                "%s %s (%.2f, 95%% %.2f to %.2f)" % (c, fmt(fig[c]), fig[c]["share"], fig[c]["low"], fig[c]["high"])
                if fig[c]["share"] is not None else "%s none" % c for c in KEYED)))
        out.append("  greedy replies, " + oqs.reply_rule_line(v["reply_rules"]))
        a = v["auroc_report"]
        out.append("  AUROC of P(change) for a fault, report part: %s" % (
            "%.3f (95%% %.3f to %.3f; %d faulty, %d clean)" % (a["value"], a["low"], a["high"], a["faulty"], a["clean"])
            if a["value"] is not None else "none"))
        out.append("  probe agrees with the greedy reply's start on %d of %d; declared mass under 0.5 on %d; greedy replies "
                   "beginning \"ANSWER: edit\" %d; failed rows %d %s" % (
                       v["probe_agrees_with_greedy"], v["probed"], v["declared_mass_low"], v["answer_edit_starts"],
                       v["no_probe"], json.dumps(v["failed_by_reason"], sort_keys=True)))
    out.append("stop rule (D-1479), report part: " + value["stop_rule"]["verdict"])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--dev", "--prompts", "--probes", "--out"):
        ap.add_argument(name, type=Path, required=True)
    ap.add_argument("--print-step", type=float, default=0.05)
    a = ap.parse_args(argv)
    try:
        need(not a.out.exists(), "the output file exists")
        rows = [json.loads(x) for x in a.probes.read_text(encoding="utf-8").splitlines() if x.strip()]
        value = report(*(json.loads(p.read_text(encoding="utf-8")) for p in (a.dev, a.prompts)), rows)
    except (Refused, ValueError, KeyError, OSError) as exc:
        print(exc if isinstance(exc, Refused) else "refused: %s %s" % (type(exc).__name__, exc))
        return 2
    print("\n".join(lines(value, a.print_step)))
    a.out.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
