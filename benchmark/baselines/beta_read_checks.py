"""Proofs for benchmark/baselines/beta_read.py (D-1115), on fixtures only: no model, no network, no real key.

The scoring core is fed invented gate rows through its function boundary (`beta_read.score`); the B1 and
cloud loaders read the cloud reference checks' own fixture (a fake client's gate runs on a declared
fixture set, read as a B1 replay pass and as one run a group), with an in-memory scorer whose keys exist
on no disk, so a key read anywhere but the scorer fails; the Shimmer loader reads the adapter checks'
synthetic B3 runs through the real scorer. One line per proof, PASS or FAIL, a summary line; exit 1 on
any failure.

    py -3.12 -X utf8 benchmark/baselines/beta_read_checks.py
"""
import contextlib
import io
import json
import re
import sys
import tempfile
import types
from collections import Counter
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _path in (str(HERE), str(ROOT / "scripts"), str(ROOT / "tools"), str(HERE.parent / "adapters")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import beta_read as br  # noqa: E402
import chance_test  # noqa: E402
import gate_score  # noqa: E402
import score_negotiation as sn  # noqa: E402

R = 400   # resamples in the proofs where the clusters are many enough to draw (the module's own is 10,000)
S = 400   # shuffles in the proofs (the module's own is 10,000)
CD = gate_score._adapter("contradoc").SPEC
ST = gate_score._adapter("scitab").SPEC
FLAG_CD, CLEAR_CD = CD.label("FLAG"), CD.label("CLEAR")


def caught(call, kinds=(ValueError,)):
    try:
        call()
    except kinds as exc:
        return str(exc) or type(exc).__name__
    return None


# ---------------------------------------------------------------------------
# invented sets and rows for the scoring core


def cd_set(folder, n):
    path = Path(folder) / ("cd_set_%d.json" % n)
    path.write_text(json.dumps({"contradoc": [{"document_id": "d%02d" % i, "item_id": "i%02d" % i, "group": "d%02d" % i}
                                              for i in range(n)]}), encoding="utf-8")
    return path


def st_set(folder, tables, per_table, name="st"):
    path = Path(folder) / ("%s_set.json" % name)
    path.write_text(json.dumps({"scitab": [{"document_id": "t%02d" % t, "item_ids": ["t%02d-c%d" % (t, c) for c in range(per_table)]}
                                           for t in range(tables)]}), encoding="utf-8")
    return path


def cd_rows(n, right, abstain=0):
    """n documents, gold alternating; the first `right` answered right, then `abstain` ABSTAIN, then wrong."""
    rows = []
    for i in range(n):
        gold = FLAG_CD if i % 2 else CLEAR_CD
        label = gold if i < right else ("ABSTAIN" if i < right + abstain else (CLEAR_CD if gold == FLAG_CD else FLAG_CD))
        rows.append({"item_id": "i%02d" % i, "cluster": "d%02d" % i, "label": label, "gold": gold})
    return rows


def st_rows(tables, per_table, golds, wrong_every=0, nei_every=0, seed=0):
    rows, k = [], seed
    for t in range(tables):
        for c in range(per_table):
            gold = golds[(t * per_table + c) % len(golds)]
            k += 1
            label = gold
            if wrong_every and k % wrong_every == 0:
                label = "refutes" if gold == "supports" else "supports"
            if nei_every and k % nei_every == 0:
                label = "not enough info"
            rows.append({"item_id": "t%02d-c%d" % (t, c), "cluster": "t%02d" % t, "label": label, "gold": gold})
    return rows


def arm(rows, empty=None, record=None):
    return {"rows": rows, "empty": empty or {}, "record": record or {}, "no_score": None}


# ---------------------------------------------------------------------------
# the scoring core


def proof_level_and_constants():
    """k = 1, 1 - 0.05/2 = 0.975 split over the two named claims, each two-sided at 1 - 0.025/2; 10,000
    resamples at seed 20261109 and 10,000 shuffles at seed 20261121, the composed modules' own; the report
    carries them; a k other than 1 is refused before anything is written or logged."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = cd_set(tmp, 6)
        rep = br.score("cd", set_file, {"system": arm(cd_rows(6, 5)), "b1": arm(cd_rows(6, 3))}, resamples=R, shuffles=S)
        out = Path(tmp) / "r.json"
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = br.main(["read", "--reading", "cd", "--set-file", str(set_file), "--keys", "k.json", "--b3-runs", "x.json",
                            "--k", "2", "--out", str(out)])
        refused_k = caught(lambda: br.read("cd", set_file, [], out, k=2))
        written = out.exists() or (Path(tmp) / "r.json.k1.log").exists()
    lv = rep["level"]
    ok = (br.K == 1 and abs(br.LEVEL - 0.975) < 1e-12 and br.CLAIMS == ("system against B1", "system against the cloud")
          and abs(br.CLAIM_ALPHA - 0.0125) < 1e-12 and abs(br.CLAIM_LEVEL - (1 - 0.025 / 2)) < 1e-12
          and (br.RESAMPLES, br.BOOTSTRAP_SEED, br.SHUFFLES, br.CHANCE_SEED) == (10000, 20261109, 10000, 20261121)
          and (sn.RESAMPLES, sn.SEED, chance_test.SHUFFLES, chance_test.SEED) == (10000, 20261109, 10000, 20261121)
          and lv["k"] == 1 and lv["claims"] == list(br.CLAIMS) and lv["claim_interval_level"] == br.CLAIM_LEVEL
          and rep["interval"]["seed"] == 20261109 and code == 4 and refused_k and "k is 1" in refused_k and not written)
    return ok, "k %d, level %.4f, claims %d, per-claim level %.4f; CLI --k 2 exit %s, read(k=2) %r, nothing written %s" % (
        br.K, br.LEVEL, len(br.CLAIMS), br.CLAIM_LEVEL, code, refused_k, not written)


def proof_statistic_on_summed_parts_is_the_measure():
    """score_negotiation._combine sums Counter parts (weights too), and the statistic on the full sum is
    gate_score.measure on the same rows: ContraDoc accuracy with ABSTAIN, SciTab 2-class with
    not-enough-info answers and 3-class."""
    cases = {"cd": ("contradoc", None, cd_rows(10, 6, abstain=2)),
             "st_a": ("scitab", "2-class", st_rows(4, 3, ["supports", "refutes"], wrong_every=4, nei_every=5)),
             "st_b": ("scitab", "3-class", st_rows(4, 3, ["supports", "refutes", "not enough info"], wrong_every=3))}
    got = {}
    for name, (bench, setting, rows) in cases.items():
        clusters, parts = br.cluster_parts(rows)
        full = sn._combine(parts, [1] * len(parts))
        want = gate_score.measure(bench, [(r["label"], r["gold"]) for r in rows], setting)
        weights = [2] + [0] * (len(parts) - 2) + [1]
        weighted_rows = [(r["label"], r["gold"]) for r in rows if r["cluster"] == clusters[0]] * 2 + \
            [(r["label"], r["gold"]) for r in rows if r["cluster"] == clusters[-1]]
        stat = br.statistic(bench, setting)
        got[name] = (isinstance(full, Counter) and full == Counter((r["label"], r["gold"]) for r in rows)
                     and stat(full) == want and stat(sn._combine(parts, weights)) == gate_score.measure(bench, weighted_rows, setting))
    return all(got.values()), "full sum equals the rows and the statistic equals gate_score.measure: %s" % got


def proof_bca_of_record():
    """Each arm's interval is score_negotiation.bca at the per-claim alpha and seed 20261109, each claim's
    is _pair_bca at the same alpha, on one Counter part a cluster; the per-claim interval holds the 0.05
    one inside it."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = st_set(tmp, 12, 3)
        golds = ["supports", "refutes"]
        sys_rows, b1_rows = st_rows(12, 3, golds, wrong_every=5), st_rows(12, 3, golds, wrong_every=2, seed=1)
        rep = br.score("st_a", set_file, {"system": arm(sys_rows), "b1": arm(b1_rows)}, resamples=R, shuffles=50)
    stat = br.statistic("scitab", "2-class")
    _c, parts = br.cluster_parts(sys_rows)
    _c, other = br.cluster_parts(b1_rows)
    est, lo, hi, _u = sn.bca(stat, parts, alpha=0.0125, resamples=R, seed=20261109)
    d_est, d_lo, d_hi, _u2 = sn._pair_bca(stat, list(zip(parts, other)), 0.0125, resamples=R)
    _e, lo05, hi05, _u3 = sn.bca(stat, parts, alpha=0.05, resamples=R, seed=20261109)
    arm_int, claim_int = rep["arms"]["system"]["interval"]["interval"], rep["claims"]["b1"]["interval"]["interval"]
    ok = (arm_int == [round(lo, 6), round(hi, 6)] and rep["arms"]["system"]["interval"]["value"] == round(est, 6)
          and claim_int == [round(d_lo, 6), round(d_hi, 6)] and rep["claims"]["b1"]["interval"]["value"] == round(d_est, 6)
          and lo <= lo05 <= hi05 <= hi and lo <= est <= hi)
    return ok, "arm %s (bca %s), claim %s (_pair_bca %s), 0.05 interval [%.4f, %.4f] inside" % (
        arm_int, [round(lo, 6), round(hi, 6)], claim_int, [round(d_lo, 6), round(d_hi, 6)], lo05, hi05)


def proof_chance_at_cluster_level():
    """ContraDoc's chance is chance_test.permutation_p and paired_p as they are; SciTab's shuffle keeps
    each table's labels in that table and moves some, its sign flip swaps whole tables only, and with one
    item a table the flip is chance_test.paired_p exactly."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = cd_set(tmp, 10)
        s, b = cd_rows(10, 8), cd_rows(10, 5)
        rep = br.score("cd", set_file, {"system": arm(s), "b1": arm(b)}, resamples=R, shuffles=S)
    fn = br._measure_fn("contradoc", None)
    pred, gold, _c = br._aligned(s)
    other, _g, _c2 = br._aligned(b)
    _o, p = chance_test.permutation_p(pred, gold, fn, S, 20261121)
    _d, pp = chance_test.paired_p(pred, other, gold, fn, S, 20261121)
    cd_ok = rep["arms"]["system"]["chance"]["p"] == round(p, 6) and rep["claims"]["b1"]["chance"]["p"] == round(pp, 6)
    rows = st_rows(3, 4, ["supports", "refutes"], wrong_every=3)
    pred, gold, clusters = br._aligned(rows)
    seen = []

    def probe(p_, g_):
        seen.append(list(p_))
        return br._measure_fn("scitab", "2-class")(p_, g_)
    br.within_cluster_p(pred, gold, clusters, probe, 60, 20261121)
    by_table = lambda labels: {c: sorted(l for l, cc in zip(labels, clusters) if cc == c) for c in set(clusters)}
    kept = all(by_table(x) == by_table(pred) for x in seen[1:])
    moved = any(x != pred for x in seen[1:])
    other_rows = st_rows(3, 4, ["supports", "refutes"], wrong_every=2, seed=1)
    other_pred = br._aligned(other_rows)[0]
    swaps = []

    def probe2(a_, g_):
        swaps.append(list(a_))
        return br._measure_fn("scitab", "2-class")(a_, g_)
    br.cluster_paired_p(pred, other_pred, gold, clusters, probe2, 60, 20261121)
    whole = True
    for a_ in swaps[2::2]:   # the system side of each arrangement
        for c in set(clusters):
            idx = [i for i, cc in enumerate(clusters) if cc == c]
            mine = [a_[i] == pred[i] for i in idx]
            theirs = [a_[i] == other_pred[i] for i in idx]
            whole = whole and (all(mine) or all(theirs))
    single = [f"c{i}" for i in range(len(pred))]
    flip = br.cluster_paired_p(pred, other_pred, gold, single, br._measure_fn("scitab", "2-class"), 300, 20261121)
    direct = chance_test.paired_p(pred, other_pred, gold, br._measure_fn("scitab", "2-class"), 300, 20261121)
    ok = cd_ok and kept and moved and whole and flip == direct
    return ok, ("ContraDoc p equal to chance_test %s; SciTab shuffle within tables %s, moved %s; whole-table flips %s; "
                "one item a table equals paired_p %s" % (cd_ok, kept, moved, whole, flip == direct))


def proof_coverage_first():
    """Over 5 percent not answered gives no figure, its count and reason said; exactly 5 percent keeps
    the figure; a missing item and an ABSTAIN both count; a claim against an arm with no figure is no
    score; an arm whose rows miss a set item is refused."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = cd_set(tmp, 20)
        system = cd_rows(20, 19)
        b1_over = cd_rows(20, 17, abstain=1)
        b1_over_empty = {"i18": br.MISSING}
        rep = br.score("cd", set_file, {"system": arm(system), "b1": arm(b1_over, b1_over_empty),
                                       "cloud": arm(cd_rows(20, 18, abstain=1))}, resamples=R, shuffles=50)
        refused = caught(lambda: br.score("cd", set_file, {"system": arm(system[:-1])}, resamples=R, shuffles=50))
    b1, cloud = rep["arms"]["b1"], rep["arms"]["cloud"]
    ok = (isinstance(b1["figure"], str) and b1["figure"].startswith("no score: 2 of 20 not answered (10.0 percent)")
          and b1["empty_by_reason"] == {"abstain": 1, "missing": 1} and "interval" not in b1
          and isinstance(cloud["figure"], float) and cloud["not_answered"] == 1
          and rep["claims"]["b1"]["result"] == "no score: b1 has no figure" and "bar" in rep["claims"]["cloud"]
          and refused and "exactly the set file's items" in refused)
    return ok, "over 5 percent: %r; at 5 percent figure %s; claim against B1 %r; short rows refused %r" % (
        b1["figure"], cloud["figure"], rep["claims"]["b1"].get("result"), refused)


def proof_bars_in_words():
    """The bars are the point differences of section 10, in words, never passed, met or beaten; every
    report carries the indicator-only line and the small sample; compute's bar_a sits beside as
    information."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = cd_set(tmp, 20)
        yes = br.score("cd", set_file, {"system": arm(cd_rows(20, 18)), "b1": arm(cd_rows(20, 14)), "cloud": arm(cd_rows(20, 19))},
                       resamples=R, shuffles=50)
        no = br.score("cd", set_file, {"system": arm(cd_rows(20, 17)), "b1": arm(cd_rows(20, 16)), "cloud": arm(cd_rows(20, 20))},
                      resamples=R, shuffles=50)
    words = [r["claims"][o]["bar"] for r in (yes, no) for o in ("b1", "cloud")]
    banned = [w for w in words + [yes["indicator"]] if re.search(r"\b(pass\w*|met|meet\w*|beat\w*)\b", w, re.I)]
    ok = (words == ["at least 10 points above B1", "at most 10 points below the cloud",
                    "not at least 10 points above B1", "not at most 10 points below the cloud"]
          and not banned and "BETA_PREREG section 4" in yes["indicator"] and "small sample: 20 items in 20 documents" in yes["small_sample"]
          and yes["percentile_information"]["above_b1"]["bar_a"] in (True, False)
          and "information only" in yes["percentile_information"]["note"])
    return ok, "bar words %s; banned words %s; small sample %r" % (words, banned, yes["small_sample"])


def proof_empties_and_small_classes():
    """Each arm's empty count by reason, its id listing and the "N of M empty" line (section 6); a SciTab
    class below 5 gold rows gives its count only."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = st_set(tmp, 4, 4)
        golds = ["supports", "refutes", "supports", "refutes"] * 3 + ["not enough info"] * 3 + ["supports"]
        rows = [{"item_id": "t%02d-c%d" % (t, c), "cluster": "t%02d" % t, "label": golds[t * 4 + c], "gold": golds[t * 4 + c]}
                for t in range(4) for c in range(4)]
        rows[0] = dict(rows[0], label="ABSTAIN")
        rep = br.score("st_b", set_file, {"system": arm(rows, {"t00-c0": "no_reply"}), "b1": arm(rows)}, resamples=R, shuffles=50)
    s = rep["arms"]["system"]
    ok = (s["empty_by_reason"] == {"no_reply": 1} and s["empty_ids"] == ["t00-c0"] and s["empty_line"] == "1 of 16 empty (6.2 percent)"
          and isinstance(s["figure"], str)
          and rep["arms"]["b1"]["empty_line"] == "1 of 16 empty (6.2 percent)" and rep["arms"]["b1"]["empty_by_reason"] == {"abstain": 1})
    with tempfile.TemporaryDirectory() as tmp:
        set_file = st_set(tmp, 10, 4)
        golds = ["supports", "refutes"] * 18 + ["not enough info"] * 3 + ["supports"]
        rows = [{"item_id": "t%02d-c%d" % (t, c), "cluster": "t%02d" % t, "label": golds[t * 4 + c], "gold": golds[t * 4 + c]}
                for t in range(10) for c in range(4)]
        rep2 = br.score("st_b", set_file, {"system": arm(rows), "b1": arm(rows)}, resamples=R, shuffles=50)
    per = rep2["arms"]["system"]["per_class"]
    ok = ok and per["not enough info"] == {"gold_rows": 3, "note": "below 5 rows: its count only"} and "f1" in per["supports"]
    return ok, "empties %s, listing %s, line %r; per class %s" % (s["empty_by_reason"], s["empty_ids"], s["empty_line"], per)


def proof_empty_counts_wrong():
    """Every item not answered is ABSTAIN, wrong, in every arm: a missing ContraDoc item whose gold is no
    contradiction, though its loader row says no contradiction, lowers the accuracy, its BCa interval and
    its chance figure; so do B1 and cloud rows with no reply; it still counts as not answered."""
    with tempfile.TemporaryDirectory() as tmp:
        set_file = cd_set(tmp, 20)
        rows = cd_rows(20, 20)
        negative = next(r["item_id"] for r in rows if r["gold"] == CLEAR_CD)
        kw = dict(resamples=R, shuffles=50)
        base_rep = br.score("cd", set_file, {"system": arm(rows), "b1": arm(rows), "cloud": arm(rows)}, **kw)
        rep = br.score("cd", set_file, {"system": arm(rows, {negative: br.MISSING}), "b1": arm(rows, {negative: "no_reply"}),
                                       "cloud": arm(rows, {negative: "no_reply"})}, **kw)
    got = {a: (rep["arms"][a]["figure"], rep["arms"][a]["interval"]["value"], rep["arms"][a]["chance"]["figure"],
               rep["arms"][a]["not_answered"]) for a in br.ARMS}
    info = rep["percentile_information"]["arms"]
    ok = (all(base_rep["arms"][a]["figure"] == 1.0 for a in br.ARMS)
          and all(v == (0.95, 0.95, 0.95, 1) for v in got.values())
          and all(info[a]["value"] == 0.95 for a in br.ARMS))
    return ok, "all right 1.0; one negative-gold item not answered in each arm: %s; compute %s" % (
        got, {a: info[a]["value"] for a in br.ARMS})


# ---------------------------------------------------------------------------
# the loaders, on the cloud reference checks' fixture


@contextlib.contextmanager
def memory_scorer(tables, gold, reads):
    """item_table and benchmark_labels from tables held in memory under key paths that exist on no disk:
    any key read but the scorer's fails. The adapters are the real ones."""
    import doc_judge
    import score_corpus as real
    import cloud_reference_steering_checks as stc
    from_label = {v: k for k, v in stc.B1_LABEL.items()}

    def item_table(key):
        reads.append(("item_table", str(key)))
        return json.loads(json.dumps(tables[str(key)]))

    def labels(key, folder, arm="B1", scoring=None):
        reads.append(("benchmark_labels", str(key)))
        out = []
        for item in tables[str(key)]["items"]:
            path = Path(folder) / "labels" / (item["item_id"] + ".json")
            if not path.is_file():
                continue
            label = json.loads(path.read_text(encoding="utf-8"))["label"]
            out.append({"item_id": item["item_id"], "gold_class": gold[item["item_id"]], "b1_class": from_label.get(label, "ABSTAIN")})
        return {"availability": "labelled", "arm": arm, "items": out}
    scorer = types.SimpleNamespace(item_table=item_table, benchmark_labels=labels, _adapter_for=real._adapter_for)
    with patch.object(doc_judge, "_score_corpus", lambda: scorer), patch.object(doc_judge, "load_prompts", lambda path: None):
        yield


@contextlib.contextmanager
def loader_fixture():
    """Three ContraDoc documents declared as contradoc_val34 (a fixture declaration), a gate run of both
    groups (read as B1's replay pass), a judge_direct-only and a judge_reason-only cloud run, and
    in-memory keys. The fake client answers judge_direct right and judge_reason wrong."""
    import cloud_reference_checks as base
    import cloud_reference_steering_checks as stc
    with base.sandbox() as box:
        tmp = Path(box.tmp)
        set_file, prompts = base.gate_files(tmp)
        frozen = base.frozen_fixture(tmp)
        declared = base.declared_sets_file(tmp, set_file, "declared.json", name="contradoc_val34")
        with patch.object(gate_score, "CLOUD_SETS_PATH", declared), patch.object(gate_score, "_frozen_set_paths", lambda: frozen):
            for name, groups in (("both", ("judge_direct", "judge_reason")), ("direct", ("judge_direct",)),
                                 ("reason", ("judge_reason",))):
                base.go_gate(box, stc.GateClient(), set_file, prompts, name=name, gate_set_name="contradoc_val34", groups=groups)
            gold = dict(stc.GOLD, i03="CLEAR")
            tables = {str(tmp / "nokeys" / (d + ".json")): {"document_id": d, "benchmark": "contradoc",
                                                             "items": [{"item_id": i, "document_id": d, "rule_id": "R1", "benchmark": "contradoc"}]}
                      for d, i in dict(base.GATE_DOCS, cd03="i03").items()}
            reads = []
            with memory_scorer(tables, gold, reads):
                yield types.SimpleNamespace(tmp=tmp, set_file=set_file, prompts=prompts, runs=box.runs, reads=reads,
                                            keys=[k for k in tables if not k.endswith("cd03.json")], all_keys=list(tables))


def proof_b1_loader():
    """B1 from bundles' replay passes: every set item a row in the adapter's label space, the group by
    choose_group (judge_direct, all right); a set item no pass holds is missing (ABSTAIN, not answered),
    so both groups fall past D-241's floor and B1 gets no figure, said so; one item in two passes is
    refused."""
    with loader_fixture() as f:
        by_key = br.keys_by_document(f.keys)
        with tempfile.TemporaryDirectory() as out:
            got = br.b1_arm("contradoc", [(f.prompts, f.runs / "both")], by_key, f.set_file, None, out)
            twice = caught(lambda: br.b1_arm("contradoc", [(f.prompts, f.runs / "both")] * 2, by_key, f.set_file, None, out))
            bigger = f.tmp / "four_set_ids.json"
            value = json.loads(f.set_file.read_text(encoding="utf-8"))
            value["contradoc"].append({"document_id": "cd03", "item_id": "i03", "group": "cd03"})
            bigger.write_text(json.dumps(value), encoding="utf-8")
            four = br.b1_arm("contradoc", [(f.prompts, f.runs / "both")], br.keys_by_document(f.all_keys), bigger, None, out)
    import cloud_reference_steering_checks as stc
    right = sum(r["label"] == CD.label(stc.GOLD[r["item_id"]]) for r in got["rows"])
    rec = four["record"]["groups"]
    ok = (got["record"]["group"] == "judge_direct" and right == 3 and len(got["rows"]) == 3 and got["empty"] == {}
          and got["record"]["groups"]["judge_reason"]["value"] == 0.0 and twice and "answered twice" in twice
          and four["rows"] is None and "no B1 group is a comparator" in four["no_score"]
          and rec["judge_direct"]["not_answered"] == 1 and rec["judge_direct"]["abstain"] == 1)
    return ok, "group %s, right %d of %d; twice %r; a set item no pass holds: %r, groups %s" % (
        got["record"]["group"], right, len(got["rows"]), twice, four["no_score"], rec)


def proof_cloud_loader():
    """The cloud arm reads each group from its own run folder: both run, choose_group's pick; one run,
    that group alone, said plainly, the other recorded "not run" (never read as all-abstain); none run,
    no figure, said so. Reading a one-group run as the other group would give all ABSTAIN."""
    with loader_fixture() as f:
        by_key = br.keys_by_document(f.keys)
        both = br.cloud_arm("contradoc", f.prompts, {"judge_direct": f.runs / "direct", "judge_reason": f.runs / "reason"},
                            by_key, f.set_file, None)
        direct = br.cloud_arm("contradoc", f.prompts, {"judge_direct": f.runs / "direct"}, by_key, f.set_file, None)
        reason = br.cloud_arm("contradoc", f.prompts, {"judge_reason": f.runs / "reason"}, by_key, f.set_file, None)
        none = br.cloud_arm("contradoc", f.prompts, {}, by_key, f.set_file, None)
        trap = gate_score.cloud_arm("contradoc", f.prompts, f.runs / "direct", by_key, f.set_file, "judge_reason", steering=False)
    ok = (both["record"]["group"] == "judge_direct" and both["record"]["groups"]["judge_reason"]["value"] == 0.0
          and direct["record"]["group"] == "judge_direct" and direct["record"]["groups"]["judge_reason"] == "not run"
          and "judge_direct alone (D-556)" in direct["record"]["one_group"] and len(direct["rows"]) == 3
          and reason["record"]["group"] == "judge_reason" and reason["record"]["groups"]["judge_direct"] == "not run"
          and none["rows"] is None and "not run" in none["no_score"]
          and all(r["label"] == "ABSTAIN" for r in trap))
    return ok, "both: %s; direct alone: %s, %r; reason alone: %s; none: %r; the trap reads %d of 3 ABSTAIN" % (
        both["record"]["group"], direct["record"]["group"], direct["record"].get("one_group"), reason["record"]["group"],
        none["no_score"], sum(r["label"] == "ABSTAIN" for r in trap))


def proof_shimmer_loader():
    """Shimmer's arm through gate_score.system_arm and the real scorer on synthetic B3 runs: every set item
    a row, an item with no run counted missing and ABSTAIN on both benchmarks (a ContraDoc one whose gold is no contradiction too);
    batch entries map to runs by their seal, a paired B1 entry left to B1, an entry of another benchmark
    or a second entry for one document refused, an entry with no run counted."""
    import adapter_checks as ac
    import miss_diagnosis
    det = ac._det()
    unit = "u01-p-00001"
    out = {}
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        ac._incomplete_run(folder / "contradoc", "d-a", completion=ac._completion(), pairing=ac._units_pairing([unit]),
                           bus_lines=[ac._bus_line("PRACTICE_AUDITOR", "d-a", [], ac._MODEL_BACKEND, ac._MODEL_ID)])
        keys = {}
        for doc, gold in (("d-a", CLEAR_CD), ("d-b", CLEAR_CD)):
            keys[doc] = folder / ("%s_key.json" % doc)
            keys[doc].write_text(json.dumps({"benchmark": "contradoc", "document": doc + ".md", "items": [
                {"item_id": "i-" + doc, "rule_id": "CONV-CDOC-01", "gold": gold}]}), encoding="utf-8")
        set_file = folder / "cd_set.json"
        set_file.write_text(json.dumps({"contradoc": [{"item_id": "i-d-a", "document_id": "d-a"},
                                                      {"item_id": "i-d-b", "document_id": "d-b"}]}), encoding="utf-8")
        by_key = br.keys_by_document(list(keys.values()))
        cd = br.shimmer_arm("contradoc", {"d-a": folder / "contradoc" / "d-a"}, by_key, set_file, folder / "out_cd")
        extra = {det.CELL_CLAIMS_KEY: [{"rule_id": "CONV-holds", "decisions": [{"unit_id": unit, "decided": "holds", "settled": True}]}]}
        ac._incomplete_run(folder / "scitab", "d-s", completion=ac._completion(), pairing=dict(ac._units_pairing([unit]), **extra),
                           bus_lines=[ac._bus_line("PRACTICE_AUDITOR", "d-s", [], ac._MODEL_BACKEND, ac._MODEL_ID)])
        st_keys = {"d-s": folder / "s_key.json", "d-t": folder / "t_key.json"}
        st_keys["d-s"].write_text(json.dumps({"benchmark": "scitab", "document": "d-s.md", "items": [
            {"item_id": "i-CONV-holds", "rule_id": "CONV-holds", "gold": "supports"},
            {"item_id": "i-CONV-silent", "rule_id": "CONV-silent", "gold": "refutes"}]}), encoding="utf-8")
        st_keys["d-t"].write_text(json.dumps({"benchmark": "scitab", "document": "d-t.md", "items": [
            {"item_id": "i-t1", "rule_id": "CONV-t1", "gold": "refutes"}]}), encoding="utf-8")
        st_set_file = folder / "st_set.json"
        st_set_file.write_text(json.dumps({"scitab": [{"document_id": "d-s", "item_ids": ["i-CONV-holds", "i-CONV-silent"]},
                                                      {"document_id": "d-t", "item_ids": ["i-t1"]}]}), encoding="utf-8")
        st = br.shimmer_arm("scitab", {"d-s": folder / "scitab" / "d-s"}, br.keys_by_document(list(st_keys.values())), st_set_file,
                            folder / "out_st")
        out["outside"] = caught(lambda: br.shimmer_arm("contradoc", {"d-z": folder}, by_key, set_file, folder / "o2"))
        # batch entries
        session = folder / "session"
        for name, item, arm_ in (("00_x", "contradoc_d-a", "B3"), ("01_x", "contradoc_d-a", "B1"), ("02_x", "contradoc_d-b", "B3")):
            (session / "batch" / name).mkdir(parents=True)
            (session / "batch" / name / "seal_entry.json").write_text(json.dumps({"item": item, "arm": arm_}), encoding="utf-8")
        fake = lambda given, workdir: {"run_dir": (Path(given) / "run") if Path(given).name == "00_x" else None, "reason": "none"}
        with patch.object(miss_diagnosis, "resolve_run", fake):
            runs, no_run = br.b3_runs([session], "contradoc", folder / "w")
            out["other benchmark"] = caught(lambda: br.b3_runs([session], "scitab", folder / "w"))
            (session / "batch" / "03_x").mkdir()
            (session / "batch" / "03_x" / "seal_entry.json").write_text(json.dumps({"item": "contradoc_d-a", "arm": "B3"}), encoding="utf-8")
            out["twice"] = caught(lambda: br.b3_runs([session], "contradoc", folder / "w"))
    cd_rows_ = {r["item_id"]: r["label"] for r in cd["rows"]}
    st_rows_ = {r["item_id"]: r["label"] for r in st["rows"]}
    ok = (cd_rows_ == {"i-d-a": CLEAR_CD, "i-d-b": "ABSTAIN"} and cd["empty"] == {"i-d-b": "missing"}
          and st_rows_ == {"i-CONV-holds": "supports", "i-CONV-silent": "ABSTAIN", "i-t1": "ABSTAIN"} and st["empty"] == {"i-t1": "missing"}
          and out["outside"] and "outside the set file" in out["outside"]
          and list(runs) == ["d-a"] and no_run == 1 and out["other benchmark"] and "neither a scitab B3" in out["other benchmark"]
          and out["twice"] and "two B3 batch entries" in out["twice"])
    return ok, "ContraDoc %s, empty %s; SciTab %s, empty %s; entries %s, no run %d; refusals %s" % (
        cd_rows_, cd["empty"], st_rows_, st["empty"], sorted(runs), no_run, out)


def proof_read_end_to_end():
    """read on the fixture: k = 1 logged before any score; the declared set checked; the keys read by the
    scorer only (they exist on no disk); three arms on the same items; the report written once (a second
    read refused, the file unchanged); the CLI prints counts and figures, no item id, label or gold."""
    import cloud_reference_steering_checks as stc
    with loader_fixture() as f:
        listed = gate_score.set_items(f.set_file, "contradoc")[1]
        injected = {"rows": [{"item_id": i, "cluster": d, "label": CD.label(stc.GOLD[i]), "gold": CD.label(stc.GOLD[i])}
                             for i, d in listed.items()], "empty": {}, "record": {}, "no_score": None}
        out = f.tmp / "report.json"
        log = f.tmp / "k1.log"
        order = []
        real_score = br.score

        def watched(*a, **kw):
            order.append(("score", log.is_file() and "k=1" in log.read_text(encoding="utf-8")))
            return real_score(*a, **kw)
        runs_file = f.tmp / "runs.json"
        runs_file.write_text("{}", encoding="utf-8")
        argv = ["read", "--reading", "cd", "--set-file", str(f.set_file), "--keys", *f.keys, "--b3-runs", str(runs_file),
                "--b1-pass", str(f.prompts), str(f.runs / "both"), "--cloud-prompts", str(f.prompts),
                "--cloud-direct", str(f.runs / "direct"), "--cloud-reason", str(f.runs / "reason"), "--k", "1",
                "--out", str(out), "--log", str(log)]
        printed = io.StringIO()
        with patch.object(br, "shimmer_arm", lambda *a, **kw: dict(injected, record={})), patch.object(br, "score", watched), \
                contextlib.redirect_stdout(printed):
            code = br.main(argv)
        first = out.read_bytes() if out.exists() else b""
        err = io.StringIO()
        with patch.object(br, "shimmer_arm", lambda *a, **kw: dict(injected, record={})), contextlib.redirect_stderr(err), \
                contextlib.redirect_stdout(io.StringIO()):
            again = br.main(argv)
        unchanged = out.read_bytes() == first
        report = json.loads(first.decode("utf-8")) if first else {}
        scorer_reads = len(f.reads)
        log_first = log.read_text(encoding="utf-8").splitlines()[0] if log.is_file() else ""
    text = printed.getvalue()
    leaks = [w for w in list(listed) + list(listed.values()) + [FLAG_CD, CLEAR_CD] if w in text]
    arms = report.get("arms", {})
    ok = (code == 0 and order == [("score", True)] and again == 4 and "written once" in err.getvalue() and unchanged
          and arms.get("system", {}).get("figure") == 1.0 and arms.get("b1", {}).get("record", {}).get("group") == "judge_direct"
          and arms.get("cloud", {}).get("record", {}).get("group") == "judge_direct"
          and report["claims"]["b1"]["bar"] == "not at least 10 points above B1"
          and report["claims"]["cloud"]["bar"] == "at most 10 points below the cloud"
          and report["k_log"] == log_first
          and "k=1" in report["k_log"] and scorer_reads > 0 and not leaks and "beta_read k=1" in text)
    return ok, "exit %s, k logged before the score %s, second read exit %s unchanged %s, arms %s, scorer reads %d, printed ids %s" % (
        code, order, again, unchanged, {a: v.get("figure") for a, v in arms.items()}, scorer_reads, leaks)


def proof_refusal_prints_no_id():
    """main() prints a refusal with no id: a composed function's "item <id> ..." message (as
    gate_score._check and system_arm word theirs) is printed with the id replaced, and a stray batch entry
    is named by its position, not its folder name."""
    secret = ["i-secret-07", "cd00", "b5e327d171a55131a6b67e3aedb4e62fcfa05340bbf0acb58d333d648b93ca51", "07_stray_entry"]
    printed = {}
    with tempfile.TemporaryDirectory() as tmp:
        set_file = cd_set(tmp, 2)

        def boom(*a, **kw):
            raise ValueError("arm b1 gives item %s another gold or cluster (%s, %s)" % tuple(secret[:3]))
        argv = ["read", "--reading", "cd", "--set-file", str(set_file), "--keys", "k.json", "--b3-runs", "r.json", "--k", "1",
                "--out", str(Path(tmp) / "o.json")]
        err = io.StringIO()
        with patch.object(br, "read", boom), contextlib.redirect_stderr(err):
            code = br.main(argv)
        printed["composed"] = (code, err.getvalue())
        session = Path(tmp) / "session" / "batch" / secret[3]
        session.mkdir(parents=True)
        (session / "seal_entry.json").write_text(json.dumps({"item": "scitab_x", "arm": "B3"}), encoding="utf-8")
        why = caught(lambda: br.b3_runs([Path(tmp) / "session"], "contradoc", Path(tmp) / "w"))
    text = printed["composed"][1]
    leaks = [s for s in secret if s in text or (why and s in why)]
    ok = (printed["composed"][0] == 4 and text.startswith("beta_read stopped: ValueError: arm <id> gives item <id> another gold")
          and not leaks and why and "position 1" in why)
    return ok, "printed %r; stray entry %r; ids leaked %s" % (text.strip(), why, leaks)


PROOFS = [proof_level_and_constants, proof_statistic_on_summed_parts_is_the_measure, proof_bca_of_record,
          proof_chance_at_cluster_level, proof_coverage_first, proof_bars_in_words, proof_empties_and_small_classes,
          proof_empty_counts_wrong, proof_b1_loader, proof_cloud_loader, proof_shimmer_loader, proof_read_end_to_end, proof_refusal_prints_no_id]


def main():
    failed = 0
    for proof in PROOFS:
        try:
            ok, detail = proof()
        except Exception as exc:   # a proof that cannot run is a failure, never a pass
            ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
        failed += not ok
        print("%s %s: %s" % ("PASS" if ok else "FAIL", proof.__name__, detail))
    print("%d of %d beta_read proofs pass" % (len(PROOFS) - failed, len(PROOFS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
