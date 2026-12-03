"""Executed proofs of QUOTE-CHECKED-A (D-1150, D-1152 phase A), gate checks 818 to 821, on fixtures only.

Each proof runs on the shipped code, then neutralised (it must fail), then restored (it must pass again). No real
run, set, key, output, durable or config file is written; fixture declarations live in a temporary folder.

    py -3.12 -X utf8 scripts/shimmer_system_checks.py 818|819|820|821
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "scripts", ROOT / "tools", ROOT / "tools" / "loop", ROOT / "benchmark" / "baselines"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import shimmer_system as ss  # noqa: E402

RULE = "R1"
LABELS = {"FLAG", "CLEAR"}
TEXT = ("The committee approved the budget of 1,000 dollars on Monday.\n"
        "The Board met again in May at the central office, notwithstanding objections.")
Q_OK = "The Board met again in May"


class Proof(AssertionError):
    pass


def need(ok, what):
    if not ok:
        raise Proof(what)


def three_steps(proof, neutralise):
    """(ok, detail): proof passes, fails under `neutralise` (a context manager), passes again restored."""
    try:
        first = proof()
    except Proof as exc:
        return False, "the shipped proof failed: %s" % exc
    try:
        with neutralise():
            proof()
        return False, "NO_OBSERVED_EFFECT: the neutralised proof still passed"
    except Proof as exc:
        caught = str(exc)
    try:
        proof()
    except Proof as exc:
        return False, "the restored proof failed: %s" % exc
    return True, "%s; neutralised it failed (%s), restored it passed" % (first, caught)


@contextlib.contextmanager
def patched(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


def fixture_config(folder, **change):
    data = json.loads(ss.CONFIG_PATH.read_text(encoding="utf-8"))
    for key, value in change.items():
        if key == "extra_entry_key":
            data["systems"]["quote_checked"]["extra"] = value
        elif key == "rule_sha":
            data["systems"]["quote_checked"]["rule_source_sha256"] = value
        else:
            data[key] = value
    path = Path(folder) / ("shimmer_system_%d.json" % len(list(Path(folder).glob("*.json"))))
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def boot_exit(path):
    sink = io.StringIO()
    try:
        ss.boot(path, stream=sink)
    except SystemExit as exc:
        return exc.code, sink.getvalue()
    return None, sink.getvalue()


# ---------------------------------------------------------------------------
# 818 the shipped key


def check_818():
    with tempfile.TemporaryDirectory(prefix="shimmer_system_818_") as tmp:
        state = {"path": None}

        def proof():
            path = state["path"]
            need(ss.current(path) == ss.QUOTE_CHECKED, "the declared system is %r, not quote_checked" % ss.current(path))
            need(ss.boot(path, stream=io.StringIO()) == ss.QUOTE_CHECKED, "boot did not return quote_checked")
            rec = ss.record(path)
            need(rec["selected"] == ss.SELECTED_LINE and rec["decision"] == "D-1150", "the selection line is not carried")
            need(sorted(ss.declared(None, path)["arms"]) == ["B1", "B3"], "quote_checked does not run B3 and B1")
            return "config/shimmer_system.json declares system quote_checked (B3 and B1, D-1150, selection line carried)"

        @contextlib.contextmanager
        def neutralise():
            state["path"] = fixture_config(tmp, system=ss.FROZEN_BASELINE)
            try:
                yield
            finally:
                state["path"] = None

        ok, detail = three_steps(proof, neutralise)
        if not ok:
            return ok, detail
        refusals = {"an unknown value": fixture_config(tmp, system="plain"),
                    "an extra top-level key": fixture_config(tmp, extra=1),
                    "an extra entry key": fixture_config(tmp, extra_entry_key=1),
                    "a drifted rule source": fixture_config(tmp, rule_sha="0" * 64)}
        bad = Path(tmp) / "unreadable.json"
        bad.write_text("{not json", encoding="utf-8")
        refusals["an unreadable file"] = bad
        for what, path in refusals.items():
            code, text = boot_exit(path)
            if code != ss.REFUSED_EXIT or "shimmer_system refused" not in text:
                return False, "%s was not refused with exit 9 at boot (exit %r)" % (what, code)
        # the frozen baseline is declared, bootable, and never composed
        frozen = fixture_config(tmp, system=ss.FROZEN_BASELINE)
        code, _text = boot_exit(frozen)
        if code is not None:
            return False, "a frozen_baseline declaration did not boot"
        try:
            ss.compose_item("FLAG", "CLEAR", True, LABELS, path=frozen)
            return False, "the frozen baseline was composed"
        except ss.Refused:
            pass
        return True, detail + "; unknown value, extra keys, drifted rule source and unreadable file exit 9 at boot; frozen_baseline boots and is never composed"


# ---------------------------------------------------------------------------
# 819 the rule: quote_read's own code


def finding(n, rule=RULE, **fields):
    return dict({"record_verdict": "irregular", "source_rule_id": rule, "unit_id": "u01", "item_id": "A:%d" % n}, **fields)


A = "ABSTAIN"
# item: (pipeline label, B1 label, findings, final, gate detail)
CASES = {
    "s_unreadable": (A, "FLAG", [], "FLAG", "no finding"),
    "differs_passing": ("FLAG", "CLEAR", [finding(1, quote=Q_OK)], "FLAG", "(no relation)"),
    "differs_no_finding": ("FLAG", "CLEAR", [], "CLEAR", "no finding"),
    "differs_no_passing": ("FLAG", "CLEAR", [finding(1, quote="The treasurer resigned in April")], "CLEAR", "no passing finding"),
    "equal": ("CLEAR", "CLEAR", [], "CLEAR", "no finding"),
    "b_unreadable": ("FLAG", A, [], "FLAG", "no finding"),
    "both_unreadable": (A, A, [], A, "no finding"),
    "eleven_chars": ("FLAG", "CLEAR", [finding(1, quote="met again i")], "CLEAR", "no passing finding"),
    "one_token": ("FLAG", "CLEAR", [finding(1, quote="notwithstanding")], "CLEAR", "no passing finding"),
    "claim_quote_b_not_in_text": ("FLAG", "CLEAR", [finding(1, relation="claim_not_met", text_screened=True, quote=Q_OK,
                                                            quote_b="The rule's own claim text")], "FLAG", "claim_not_met"),
    "case_change": ("FLAG", "CLEAR", [finding(1, quote="the board met again in may")], "CLEAR", "no passing finding"),
    "number_format": ("FLAG", "CLEAR", [finding(1, quote="budget of 1000 dollars")], "CLEAR", "no passing finding"),
}


def write_run(root, doc, findings):
    folder = Path(root) / ("run_" + doc)
    (folder / "logs").mkdir(parents=True)
    body = {"backend": "api", "model": "m", "payload": {"doc_id": doc, "agent": "A", "items": findings}}
    (folder / "logs" / "agent_bus.jsonl").write_text(json.dumps({"body": body}) + "\n", encoding="utf-8")
    return folder


def rule_world(tmp):
    qr = ss.rule_module()
    runs, table, texts = {}, {}, Path(tmp) / "texts"
    texts.mkdir()
    s_rows, b_rows = [], []
    for k, (s, b, found, _final, _detail) in CASES.items():
        doc, item = "d_" + k, "i_" + k
        if found or k != "differs_no_finding":
            runs[doc] = write_run(tmp, doc, found)
        (texts / (doc + ".md")).write_text(TEXT, encoding="utf-8")
        table[item] = (doc, RULE)
        s_rows.append({"item_id": item, "cluster": doc, "label": qr.ABSTAIN if s == A else s, "gold": "FLAG"})
        b_rows.append({"item_id": item, "cluster": doc, "label": qr.ABSTAIN if b == A else b, "gold": "FLAG"})
    return runs, table, texts, {"rows": s_rows, "empty": {}}, {"rows": b_rows, "empty": {}}


def check_819():
    qr = ss.rule_module()
    with tempfile.TemporaryDirectory(prefix="shimmer_system_819_") as tmp:
        runs, table, texts, system, b1 = rule_world(tmp)
        calls = []
        real_build = qr.build_quote_arm

        def recording(*a, **kw):
            calls.append(1)
            return real_build(*a, **kw)

        def proof():
            calls.clear()
            with patched(qr, "build_quote_arm", recording):
                detail, _seen = ss.gate(table, runs, texts)
                passes = ss.passes_of(detail)
                rows, counts, _cov = ss.compose_rows(system, b1, LABELS, passes, detail)
                singles = {k: ss.compose_item(system["rows"][n]["label"], b1["rows"][n]["label"], passes["i_" + k], LABELS)
                           for n, k in enumerate(CASES)}
            need(calls, "shimmer_system did not compose through quote_read.build_quote_arm")
            direct, _c, _v = real_build(system, b1, LABELS, passes, detail)
            final = {r["item_id"]: r["label"] for r in rows}
            need(final == {r["item_id"]: r["label"] for r in direct}, "the composed rows differ from build_quote_arm's")
            for k, (_s, _b, _f, want, want_detail) in CASES.items():
                got = final["i_" + k]
                need(got == (qr.ABSTAIN if want == A else want), "%s: final %s, the rule gives %s" % (k, got, want))
                need(detail["i_" + k] == want_detail, "%s: gate %s, expected %s" % (k, detail["i_" + k], want_detail))
                need(singles[k] == got, "%s: compose_item %s differs from the rows %s" % (k, singles[k], got))
            need(counts["rule2_took_b1"] == 6 and counts["rule2_kept_shimmer"] == 2,
                 "rule 2 counts kept %d took %d" % (counts["rule2_kept_shimmer"], counts["rule2_took_b1"]))
            return "all %d rule cases give quote_read.build_quote_arm's finals through shimmer_system (kept 2, took B1 6)" % len(CASES)

        return three_steps(proof, lambda: patched(qr, "finding_passes", lambda record, text: True))


# ---------------------------------------------------------------------------
# 820 light_run under the declared system


def check_820():
    import light_run as lr
    frozen_commit = ss.declared(ss.FROZEN_BASELINE)["commit"]
    with tempfile.TemporaryDirectory(prefix="shimmer_system_820_") as tmp:
        frozen_cfg = fixture_config(tmp, system=ss.FROZEN_BASELINE)
        unknown_cfg = fixture_config(tmp, system="plain")

        def refused(call):
            try:
                call()
            except lr.LightRefusal:
                return True
            return False

        def main_refuses_one_arm():
            out = io.StringIO()

            def no(*_a, **_k):
                raise Proof("a one-arm run reached git or a launch")
            with patched(lr, "git", no), patched(lr, "launch", no), contextlib.redirect_stdout(out):
                code = lr.main(["run", "--commit", "HEAD", "--pin", str(Path(tmp) / "no_pin.json"), "--install-lock",
                                "x", "--staged", "x", "--items", "a", "--arms", "B3"])
            return code == 3 and "Refused" in out.getvalue()

        def proof():
            need(main_refuses_one_arm(), "light_run run --arms B3 was not refused before any git call or launch")
            need(refused(lambda: lr.system_decision("B3", None)), "a B3-only decision was not refused")
            arms, rec = lr.system_decision(None, "c" * 40)
            need(arms == ["B3", "B1"] and rec["system"] == ss.QUOTE_CHECKED and rec["mode"] == "system",
                 "the default arms are not the declared system's")
            arms, rec = lr.system_decision("B3,B1", "c" * 40)
            need(rec["mode"] == "system" and rec["config_sha256"] == ss.config_sha256(), "B3,B1 did not plan as the system")
            arms, rec = lr.system_decision("B1", None, component_reason="B1 top-up of recorded B3")
            need(rec["mode"] == "component", "a named component run was not admitted")
            need(refused(lambda: lr.system_decision("B3,B1", None, component_reason="r")), "a two-arm component was admitted")
            need(refused(lambda: lr.system_decision("B3", "c" * 40, frozen_reason="r")), "the frozen baseline ran at another commit")
            arms, rec = lr.system_decision("B3", frozen_commit, frozen_reason="reproduce a recorded figure")
            need(rec["mode"] == "frozen_baseline", "the frozen baseline did not plan at its commit")
            need(refused(lambda: lr.system_decision("B3", frozen_commit, path=frozen_cfg)),
                 "under system frozen_baseline a run without a reason was admitted")
            need(refused(lambda: lr.system_decision("B3", None, path=unknown_cfg)), "an unknown system was admitted")
            with patched(ss, "CONFIG_PATH", unknown_cfg), contextlib.redirect_stderr(io.StringIO()):
                try:
                    lr.main(["run", "--commit", "HEAD", "--pin", "p", "--install-lock", "x", "--items", "a"])
                    need(False, "light_run started under an unknown system")
                except SystemExit as exc:
                    need(exc.code == ss.REFUSED_EXIT, "an unknown system did not exit 9 (%r)" % exc.code)
            rec = dict(ss.record(), mode="system", reason=None)
            plan = lr.make_plan("r", "c" * 40, {"a.py": b"x"}, b"code", "set", [{"id": "i"}], b"items",
                                json.dumps({"frozen_source": {}}).encode(), ["B3", "B1"], None,
                                {"name": "n", "mount": "/m", "region": "r"}, {}, 60, system=rec)
            need(plan["system"] == rec, "the plan does not carry the system record")
            return ("light_run refuses --arms B3 before any git call or launch, plans B3,B1 as the system, admits a "
                    "named --component and the frozen baseline only at %s; the plan carries the system; an unknown "
                    "system exits 9" % frozen_commit[:8])

        def skip_rule(arms_text, commit=None, frozen_reason=None, component_reason=None, path=None):
            return [a for a in (arms_text or "B3,B1").split(",") if a], dict(ss.record(), mode="system", reason=None)

        return three_steps(proof, lambda: patched(lr, "system_decision", skip_rule))


# ---------------------------------------------------------------------------
# 821 the reader


def check_821():
    import fallback_read as fr
    import system_read as sr
    qr = ss.rule_module()
    with tempfile.TemporaryDirectory(prefix="shimmer_system_821_") as tmp:
        runs, table, texts, system, b1 = rule_world(tmp)
        listed = {r["item_id"]: r["cluster"] for r in system["rows"]}
        detail, seen = ss.gate(table, runs, texts)
        prepared = qr.add_quote(fr.prepared("cd", listed, system, b1), system, b1, ss.passes_of(detail), seen, detail)
        bare_runs = {d: write_run(Path(tmp) / "bare", d, [finding(1, claim="x")]) for d in runs}
        bare_detail, bare_seen = ss.gate(table, bare_runs, texts)
        bare = qr.add_quote(fr.prepared("cd", listed, system, b1), system, b1, ss.passes_of(bare_detail), bare_seen, bare_detail)
        composed_rows, _c, _v = ss.compose_rows(system, b1, LABELS, ss.passes_of(detail), detail)
        want = fr.gate_score.measure(prepared["benchmark"], fr._pairs(composed_rows), prepared["setting"])
        pipeline = fr.gate_score.measure(prepared["benchmark"], fr._pairs(prepared["arms"]["shimmer"]), prepared["setting"])
        need(abs(want - pipeline) > 1e-9, "BADFIXTURE: the composed and pipeline figures are equal")

        def proof():
            rep, _pc, _pd = qr.score_quote_sets([prepared, dict(bare, reading="st_a")], resamples=50)
            report = {"sets": rep, "pooled": None, "pooled_quote_gate": None}
            lines = sr.system_lines(report, ss.record())
            need(lines[0].startswith("system: Shimmer (quote-checked) (quote_checked; D-1150)") and ss.SELECTED_LINE in lines[0],
                 "the first line does not name the system with its selection line")
            head = [l for l in lines if l.startswith("set cd Shimmer (quote-checked): ")]
            need(len(head) == 1 and head[0].startswith("set cd Shimmer (quote-checked): %.4f" % want),
                 "the headline is not the composed figure %.4f: %s" % (want, head))
            i = lines.index(head[0])
            need(lines[i + 1].startswith("  kept the pipeline's label on 2 of 8 differing items, took B1's on 6; rule 1 took B1 for 2"),
                 "the kept and taken counts are not beside the headline: %s" % lines[i + 1])
            need(any(l.startswith("  pipeline alone: %.4f" % pipeline) for l in lines), "the pipeline alone is not beside it")
            need(any(l.startswith("  bare model (B1): ") for l in lines), "B1 is not beside it")
            need(any(l.startswith("set st_a Shimmer (quote-checked): not scored: no quote fields; shown in its place: (c) fallback")
                     for l in lines), "a set with no quote fields does not show (c) in its place with the reason")
            old = "\n".join(qr.summary_lines(report))
            need("(d) quote gate and fallback" in old and "plain Shimmer minus B1" in old,
                 "the recorded reader's arm names changed")
            text = "\n".join(lines)
            need(chr(0x2014) not in text and "i_" not in text, "an em dash or an item id was printed")
            return "system_read prints Shimmer (quote-checked) %.4f first with its counts, pipeline alone %.4f and B1 beside" % (want, pipeline)

        def pipeline_headline(s, resamples=None):
            entry = real_entry(s, resamples or 50)
            if entry.get("scored"):
                entry = dict(entry, figure=fr._r(fr.gate_score.measure(s["benchmark"], fr._pairs(s["arms"]["shimmer"]), s["setting"])))
            return entry

        real_entry = qr.quote_entry
        ok, detail_line = three_steps(proof, lambda: patched(qr, "quote_entry", pipeline_headline))
        if not ok:
            return ok, detail_line
        # the v2 readers install after their own known samples; the frozen baseline is not composed by the reader
        got = sr.install()
        if got is not qr or fr.label_set.__name__ != "label_set_declared":
            return False, "system_read.install did not install the v2 label set on the declared rule module"
        frozen = fixture_config(tmp, system=ss.FROZEN_BASELINE)
        with patched(ss, "CONFIG_PATH", frozen), contextlib.redirect_stderr(io.StringIO()):
            if sr.main(["read", "--k", "1", "--out", str(Path(tmp) / "r.json")]) != 4:
                return False, "system_read composed under frozen_baseline"
        return True, detail_line + "; v2 label set and B1 floor installed after their known samples; frozen_baseline refused"


CHECKS = {818: check_818, 819: check_819, 820: check_820, 821: check_821}


def check(number):
    try:
        ok, detail = CHECKS[number]()
    except Proof as exc:
        ok, detail = False, str(exc)
    return ("PASS" if ok else "FAIL"), detail


if __name__ == "__main__":
    status, text = check(int(sys.argv[1]))
    print("%s %s %s" % (status, sys.argv[1], text))
    sys.exit(0 if status == "PASS" else 1)
