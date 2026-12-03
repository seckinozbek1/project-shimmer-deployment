#!/usr/bin/env python3
"""Fixture test of newpools_read.py on hand-made data in temporary folders (no real set, run, output, durable,
config or key is read or written; the declared-set configuration is a temporary fixture file).

    py -3.12 -X utf8 benchmark/baselines/newpools_read_checks.py
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import types
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _path in (str(HERE), str(ROOT / "scripts"), str(ROOT / "tools"), str(HERE.parent / "adapters")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import newpools_read as npr  # noqa: E402
import fallback_read as fr  # noqa: E402
import quote_read as qr  # noqa: E402

beta_read = npr.beta_read
gate_score = npr.gate_score
ABSTAIN = fr.ABSTAIN
FAILED = []
COUNT = [0]
R = 300


def check(name, ok, detail=""):
    COUNT[0] += 1
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)))
    if not ok:
        FAILED.append(name)


def close(a, b):
    return a is not None and abs(a - b) < 1e-6


def caught(call):
    try:
        call()
    except ValueError as exc:
        return str(exc) or "ValueError"
    return None


# ---------------------------------------------------------------------------
# registration and pins


def test_registration():
    before = {k: json.dumps(v, sort_keys=True) for k, v in beta_read.READINGS.items() if k in ("cd", "st_a", "st_b")}
    npr.register()
    npr.register()   # idempotent
    t = beta_read.READINGS
    cd, st = t["np_cd"], t["np_st"]
    check("np_cd is registered for newpools_cd_fresh60", cd["set_name"] == "newpools_cd_fresh60" and cd["benchmark"] == "contradoc"
          and cd["setting"] is None and cd["cluster"] == "document", cd)
    check("np_st is registered for newpools_st_big, two-class", st["set_name"] == "newpools_st_big" and st["benchmark"] == "scitab"
          and st["setting"] == "2-class" and st["cluster"] == "table" and st["answer_form"] == t["st_a"]["answer_form"], st)
    check("the copies change only the set name and the sample line",
          {k: v for k, v in cd.items() if k not in ("set_name", "sample")} == {k: v for k, v in t["cd"].items() if k not in ("set_name", "sample")}
          and {k: v for k, v in st.items() if k not in ("set_name", "sample")} == {k: v for k, v in t["st_a"].items() if k not in ("set_name", "sample")})
    check("the copies are independent of the sources", cd is not t["cd"] and st is not t["st_a"])
    after = {k: json.dumps(v, sort_keys=True) for k, v in t.items() if k in ("cd", "st_a", "st_b")}
    check("the three beta readings are untouched", before == after)
    check("the readings are choices of both CLIs", "np_cd" in fr._set_parser().format_help() and "np_st" in qr._set_parser().format_help())
    with patch.dict(beta_read.READINGS, {"np_cd": dict(cd, set_name="other")}):
        check("a reading registered otherwise is refused", "already registered" in (caught(npr.register) or ""))
    saved = beta_read.READINGS["st_a"]
    with patch.dict(beta_read.READINGS, {"st_a": dict(saved, setting="3-class")}):
        check("a source reading with another class setting is refused", bool(caught(npr.register)))
    npr.unregister()
    check("unregister removes only the two copies", "np_cd" not in beta_read.READINGS and "cd" in beta_read.READINGS)
    npr.register()


def test_pins():
    check("the real files are the pinned ones", npr.check_pins() is None)
    check("the pin table names beta_read, fallback_read and quote_read", sorted(npr.PINNED) == ["beta_read.py", "fallback_read.py", "quote_read.py"])
    check("fallback_read's own pin of beta_read and quote_read's pin of fallback_read agree with the wrapper",
          fr.BETA_READ_SHA256 == npr.PINNED["beta_read.py"] and qr.FALLBACK_READ_SHA256 == npr.PINNED["fallback_read.py"])
    with tempfile.TemporaryDirectory() as tmp:
        for name in npr.PINNED:
            shutil.copyfile(HERE / name, Path(tmp) / name)
        check("an exact copy passes", npr.check_pins(tmp) is None)
        for name in npr.PINNED:
            path = Path(tmp) / name
            original = path.read_bytes()
            path.write_bytes(original + b"\n# changed\n")
            why = caught(lambda: npr.check_pins(tmp))
            check("a changed %s is refused" % name, why is not None and name in why and "not the pinned file" in why, why)
            path.write_bytes(original)
        (Path(tmp) / "quote_read.py").unlink()
        check("a missing pinned file is refused", "cannot be read" in (caught(lambda: npr.check_pins(tmp)) or ""))
    out = io.StringIO()
    with patch.object(npr, "check_pins", lambda *a, **k: (_ for _ in ()).throw(ValueError("beta_read.py is not the pinned file"))), \
            contextlib.redirect_stdout(out), tempfile.TemporaryDirectory() as tmp, patch.object(sys, "stderr", io.StringIO()) as err:
        code = npr.main(["cloud", "--reading", "np_cd", "--set-file", "S", "--keys", "k", "--cloud-prompts", "P",
                         "--cloud-run", "R", "--k", "1", "--out", str(Path(tmp) / "o.json")])
    check("the cloud command refuses on a changed pinned file (exit 4, nothing written)",
          code == 4 and "not the pinned file" in err.getvalue() and not list(Path(tmp).glob("*")), err.getvalue())


# ---------------------------------------------------------------------------
# the two sets scored in one call


CD_LABELS = {"FLAG", "CLEAR"}
ST_LABELS = {"supports", "refutes"}


def cd_rows(n, right, abstain=0):
    out = []
    for i in range(n):
        gold = "FLAG" if i % 3 == 0 else "CLEAR"
        wrong = "CLEAR" if gold == "FLAG" else "FLAG"
        label = gold if i < right else wrong
        if n - abstain <= i:
            label = ABSTAIN
        out.append({"item_id": "c%02d" % i, "cluster": "doc%02d" % i, "label": label, "gold": gold})
    return out


def st_rows(tables, per, right, abstain=0):
    out, k = [], 0
    for t in range(tables):
        for j in range(per):
            gold = "supports" if (k % 2 == 0) else "refutes"
            wrong = "refutes" if gold == "supports" else "supports"
            label = gold if k < right else wrong
            if tables * per - abstain <= k:
                label = ABSTAIN
            out.append({"item_id": "s%02d" % k, "cluster": "tab%d" % t, "label": label, "gold": gold})
            k += 1
    return out


PAPERS = {"tab0": "pA", "tab1": "pA", "tab2": "pB", "tab3": "pB", "tab4": "pC", "tab5": "pC"}
ARTICLES = {"tab0": "aA", "tab1": "aB", "tab2": "aB", "tab3": "aC", "tab4": "aC", "tab5": "aC"}


def fixture_arms(reading):
    if reading == "np_cd":
        return ({"rows": cd_rows(12, 8, abstain=2), "empty": {"c10": "missing", "c11": "missing"}},
                {"rows": cd_rows(12, 6), "empty": {}})
    if reading == "np_sem":
        return ({"rows": st_rows(6, 2, 8, abstain=1), "empty": {"s11": "missing"}}, {"rows": st_rows(6, 2, 6), "empty": {}})
    return ({"rows": st_rows(6, 2, 9, abstain=1), "empty": {"s11": "missing"}}, {"rows": st_rows(6, 2, 7), "empty": {}})


def build_fixture(spec, work):
    """fallback_read.prepare_set's role, from invented rows: the arms by reading, then fr.prepared (the
    wrapper's remap sits on it when a paper map is installed)."""
    reading = spec["reading"]
    system, b1 = fixture_arms(reading)
    listed = {r["item_id"]: r["cluster"] for r in system["rows"]}
    return fr.prepared(reading, listed, system, b1)


def build_fixture_quote(spec, work):
    base = build_fixture(spec, work)
    # arm (d) is built on the rows as the real loaders give them, clustered by table or document
    system, b1 = fixture_arms(spec["reading"])
    passes = {r["item_id"]: (i % 2 == 0) for i, r in enumerate(sorted(base["arms"]["shimmer"], key=lambda r: r["item_id"]))}
    return qr.add_quote(base, system, b1, passes, True)


def fake_declared(set_file, benchmark, name, path=None):
    return {"name": name, "set_sha256": "f" * 64, "benchmark": benchmark}


def test_both_sets_one_call():
    npr.register()
    specs = [{"reading": "np_cd", "set_file": "S1", "keys": ["k"], "b3_session": [], "b3_runs": "r", "b1_pass": [["p", "r"]]},
             {"reading": "np_st", "set_file": "S2", "keys": ["k"], "b3_session": [], "b3_runs": "r", "b1_pass": [["p", "r"]]}]
    with tempfile.TemporaryDirectory() as tmp, patch.object(gate_score, "declared_set", fake_declared), \
            contextlib.redirect_stdout(io.StringIO()):
        out = Path(tmp) / "fallback.json"
        rep = fr.read(specs, out, k=1, resamples=R, build=build_fixture)
        qout = Path(tmp) / "quote.json"
        qrep = qr.read(specs, qout, k=1, resamples=R, build=build_fixture_quote)
        logged = (out.with_name(out.name + ".k1.log")).read_text(encoding="utf-8")
    check("fallback_read scores np_cd and np_st in one call", [s["reading"] for s in rep["sets"]] == ["np_cd", "np_st"]
          and [s["set_name"] for s in rep["sets"]] == ["newpools_cd_fresh60", "newpools_st_big"], [s["reading"] for s in rep["sets"]])
    p = rep["pooled"]
    check("pooled over both sets with both pooled figures", p is not None and p["sets"] == ["np_cd", "np_st"] and p["items"] == 24
          and p["item_weighted"]["value"] is not None and p["set_equal"]["value"] is not None
          and "lower bound above -3 points" in p["item_weighted"]["margin"], p)
    cd, st = rep["sets"]
    d_cd = cd["fallback_minus_b1"]["value"]
    d_st = st["fallback_minus_b1"]["value"]
    check("the pooled set-equal figure is the mean of the two set figures", close(p["set_equal"]["value"], (d_cd + d_st) / 2))
    check("the pooled item-weighted figure lies between the two set figures",
          min(d_cd, d_st) - 1e-9 <= p["item_weighted"]["value"] <= max(d_cd, d_st) + 1e-9, (d_cd, d_st, p["item_weighted"]["value"]))
    check("the two set blocks are logged k=1 before any score", logged.count("k=1") == 2 and "reading=np_cd" in logged and "reading=np_st" in logged)
    check("each set keeps its own measure", cd["benchmark"] == "contradoc" and st["benchmark"] == "scitab" and st["class_setting"] == "2-class")
    check("McNemar only for ContraDoc", "mcnemar_exact" in cd and "mcnemar_exact" not in st)
    check("coverage printed beside each arm", all("coverage_line" in a for s in rep["sets"] for a in s["arms"].values()))
    check("quote_read scores both sets with (a) to (d) and pooled (c) and (d)",
          [s["reading"] for s in qrep["sets"]] == ["np_cd", "np_st"] and all(s["quote_gate"]["scored"] for s in qrep["sets"])
          and qrep["pooled"] is not None and qrep["pooled_quote_gate"] is not None
          and qrep["pooled_quote_gate"]["sets"] == ["np_cd", "np_st"], list(qrep))
    text = "\n".join(qr.summary_lines(qrep))
    check("quote_read summary has pooled lines for (c) and (d)", "pooled item-weighted" in text and "pooled set-equal" in text and "(d) minus B1" in text)
    check("no em dash and no item id in the printed lines", chr(0x2014) not in text and not re.search(r"\b[cs]\d\d\b", text), text)
    check("each set's name is the declared one in the report", [d["name"] for d in rep["declared_sets"]] == ["newpools_cd_fresh60", "newpools_st_big"])
    # the CLI path: one block per set, np_cd and np_st accepted by both parsers
    argv = ["--reading", "np_cd", "--set-file", "S1", "--keys", "k1", "--b3-runs", "r.json", "--b1-pass", "p1", "r1",
            "--reading", "np_st", "--set-file", "S2", "--keys", "k2", "--b3-runs", "r2.json", "--b1-pass", "p2", "r2"]
    s1 = fr._specs_from_argv(argv)
    s2 = qr._specs_from_argv(argv)
    check("both CLIs take the two readings in one call", [s["reading"] for s in s1] == ["np_cd", "np_st"] == [s["reading"] for s in s2])
    seen = {}
    with patch.object(fr, "read", lambda specs_, out_, **kw: seen.update(specs=specs_, out=out_, kw=kw) or (_ for _ in ()).throw(ValueError("stop"))), \
            contextlib.redirect_stdout(io.StringIO()), patch.object(sys, "stderr", io.StringIO()):
        code = npr.main(["fallback", "read"] + argv + ["--k", "1", "--out", "x.json"])
    check("the wrapper forwards a fallback call with both set blocks to fallback_read.main",
          code == 4 and [s["reading"] for s in seen.get("specs", [])] == ["np_cd", "np_st"] and seen["kw"].get("k") == 1, seen)
    seen.clear()
    with patch.object(qr, "read", lambda specs_, out_, **kw: seen.update(specs=specs_) or (_ for _ in ()).throw(ValueError("stop"))), \
            contextlib.redirect_stdout(io.StringIO()), patch.object(sys, "stderr", io.StringIO()):
        code = npr.main(["quote", "read"] + argv + ["--k", "1", "--out", "x.json"])
    check("the wrapper forwards a quote call to quote_read.main", code == 4 and len(seen.get("specs", [])) == 2, seen)
    with patch.object(sys, "stderr", io.StringIO()):
        check("a first word other than fallback, quote or cloud is refused", npr.main(["score"]) == 4)
    return rep, qrep


# ---------------------------------------------------------------------------
# paper clusters


def test_clusters():
    npr.register()
    specs = [{"reading": "np_cd", "set_file": "S1"}, {"reading": "np_st", "set_file": "S2"}]
    with tempfile.TemporaryDirectory() as tmp, patch.object(gate_score, "declared_set", fake_declared), \
            contextlib.redirect_stdout(io.StringIO()):
        plain = fr.read(specs, Path(tmp) / "plain.json", k=1, resamples=R, build=build_fixture)
        mapfile = Path(tmp) / "map.json"
        mapfile.write_text(json.dumps({"document_to_paper": PAPERS}), encoding="utf-8")
        check("without a map np_st clusters are tables and the line says so",
              plain["sets"][1]["cluster"] == "table" and plain["sets"][1]["clusters"] == 6
              and "clusters are tables, not papers" in npr.cluster_note())
        with patch.object(npr, "EXPECTED_PAPERS", 3):
            npr.install_paper_map(mapfile)
            try:
                mapped = fr.read(specs, Path(tmp) / "mapped.json", k=1, resamples=R, build=build_fixture)
                qm = qr.read(specs, Path(tmp) / "qmapped.json", k=1, resamples=R, build=build_fixture_quote)
                note = npr.cluster_note()
                prep = build_fixture({"reading": "np_st"}, None)
                prep_cd = build_fixture({"reading": "np_cd"}, None)
            finally:
                npr.uninstall_paper_map()
    st = mapped["sets"][1]
    check("with a map np_st clusters are papers", st["cluster"] == "paper" and st["clusters"] == 3 and "papers" in note, (st["cluster"], st["clusters"], note))
    check("every arm of np_st is under its paper", all(r["cluster"] in {"pA", "pB", "pC"} for arm in prep["arms"].values() for r in arm)
          and set(prep["listed"].values()) == {"pA", "pB", "pC"})
    check("np_cd keeps its documents", mapped["sets"][0]["cluster"] == "document" and mapped["sets"][0]["clusters"] == 12
          and all(r["cluster"].startswith("doc") for arm in prep_cd["arms"].values() for r in arm))
    check("the paired interval is taken over papers, not tables",
          st["fallback_minus_b1"]["clusters"] == 3 and plain["sets"][1]["fallback_minus_b1"]["clusters"] == 6)
    check("the point estimates do not depend on the clustering",
          close(st["fallback_minus_b1"]["value"], plain["sets"][1]["fallback_minus_b1"]["value"])
          and st["arms"] == plain["sets"][1]["arms"])
    check("the pooled bootstrap runs over the clusters of both sets (12 documents and 3 papers)",
          mapped["pooled"]["item_weighted"]["clusters"] == 15 and plain["pooled"]["item_weighted"]["clusters"] == 18,
          (mapped["pooled"]["item_weighted"]["clusters"], plain["pooled"]["item_weighted"]["clusters"]))
    qs = qm["sets"][1]["quote_gate"]
    check("arm (d) of np_st is clustered by paper too", qs["scored"] and qs["quote_minus_b1"]["clusters"] == 3
          and qm["pooled_quote_gate"]["item_weighted"]["clusters"] == 15, qs.get("quote_minus_b1"))
    check("restored after uninstall", fr.prepared is npr._originals["prepared"] and qr.add_quote is npr._originals["add_quote"]
          and npr._state["map"] is None)
    # refusals
    npr.install_paper_map({"tab0": "pA"})
    try:
        why = caught(lambda: build_fixture({"reading": "np_st"}, None))
    finally:
        npr.uninstall_paper_map()
    check("a map that leaves a table out is refused", why is not None and "no paper" in why, why)
    npr.install_paper_map(PAPERS)
    try:
        why = caught(lambda: build_fixture({"reading": "np_st"}, None))   # EXPECTED_PAPERS is 12
    finally:
        npr.uninstall_paper_map()
    check("a paper count other than 12 is refused", why is not None and "section 12 says 12" in why, why)
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "bad.json"
        bad.write_text(json.dumps({"t": 5}), encoding="utf-8")
        check("a malformed map is refused", bool(caught(lambda: npr.load_paper_map(bad))))
        flat = Path(tmp) / "flat.json"
        flat.write_text(json.dumps(PAPERS), encoding="utf-8")
        check("a flat map is read", npr.load_paper_map(flat) == PAPERS)
    pa = beta_read.READINGS["np_st"]
    check("the registered np_st reading itself is unchanged by a map", pa["cluster"] == "table")


# ---------------------------------------------------------------------------
# np_sem: SEM-TAB-FACTS big (NEWPOOLS_PREREG section 20)


def test_sem():
    npr.register()
    t = beta_read.READINGS
    sem, st = t["np_sem"], t["np_st"]
    check("np_sem is registered for newpools_semtab_big, scitab, two-class, table clusters",
          sem["set_name"] == "newpools_semtab_big" and sem["benchmark"] == "scitab" and sem["setting"] == "2-class"
          and sem["cluster"] == "table" and sem["answer_form"] == t["st_a"]["answer_form"], sem)
    check("np_sem differs from st_a only in set name and sample line",
          {k: v for k, v in sem.items() if k not in ("set_name", "sample")} == {k: v for k, v in t["st_a"].items() if k not in ("set_name", "sample")}
          and sem is not t["st_a"] and sem is not st and sem["set_name"] != st["set_name"])
    check("np_sem is a choice of both CLIs and of the cloud command", "np_sem" in fr._set_parser().format_help()
          and "np_sem" in qr._set_parser().format_help() and "np_sem" in npr.NEW_READINGS)
    check("np_cd and np_st are as before", t["np_cd"]["set_name"] == "newpools_cd_fresh60" and st["set_name"] == "newpools_st_big"
          and st["cluster"] == "table" and t["np_cd"]["cluster"] == "document")
    with patch.dict(beta_read.READINGS, {"np_sem": dict(sem, set_name="other")}):
        check("np_sem registered otherwise is refused", "already registered" in (caught(npr.register) or ""))
    # a call with np_sem alone: scored through fallback_read and quote_read, no pooled figure
    specs = [{"reading": "np_sem", "set_file": "S3", "keys": ["k"], "b3_session": [], "b3_runs": "r", "b1_pass": [["p", "r"]]}]
    with tempfile.TemporaryDirectory() as tmp, patch.object(gate_score, "declared_set", fake_declared), \
            contextlib.redirect_stdout(io.StringIO()):
        rep = fr.read(specs, Path(tmp) / "sem.json", k=1, resamples=R, build=build_fixture)
        qrep = qr.read(specs, Path(tmp) / "semq.json", k=1, resamples=R, build=build_fixture_quote)
        three = [dict(specs[0], reading=n) for n in ("np_cd", "np_st", "np_sem")]
        both = fr.read(three, Path(tmp) / "three.json", k=1, resamples=R, build=build_fixture)
        logged = (Path(tmp) / "sem.json.k1.log").read_text(encoding="utf-8")
    e = rep["sets"][0]
    check("np_sem alone is scored with its own name and figures", e["reading"] == "np_sem" and e["set_name"] == "newpools_semtab_big"
          and e["benchmark"] == "scitab" and e["class_setting"] == "2-class" and e["items"] == 12
          and e["fallback_minus_b1"]["value"] is not None and "mcnemar_exact" not in e, e)
    check("np_sem alone has no pooled figure, so it is never inside the section 5 pooled figure",
          rep["pooled"] is None and qrep["pooled"] is None and qrep["pooled_quote_gate"] is None)
    q = qrep["sets"][0]["quote_gate"]
    check("np_sem has arm (d) with counts", q["scored"] and "quote_minus_b1" in q and "counts" in q, q)
    check("a call that held np_sem beside np_cd and np_st would pool all three (hence a call of its own)",
          both["pooled"]["sets"] == ["np_cd", "np_st", "np_sem"], both["pooled"])
    check("the np_sem block is logged k=1 before the score, under its set name",
          logged.count("k=1") == 1 and "reading=np_sem" in logged and "set=newpools_semtab_big" in logged, logged)
    # clusters: tables without a map, articles with one
    with patch.object(npr, "EXPECTED_ARTICLES", 3):
        plain = build_fixture({"reading": "np_sem"}, None)
        check("without a map np_sem clusters are tables and the line says so",
              set(plain["listed"].values()) == {"tab%d" % i for i in range(6)} and plain["cluster"] == "table"
              and "np_sem clusters are tables, not articles" in npr.article_note())
        npr.install_article_map(ARTICLES)
        try:
            prep = build_fixture({"reading": "np_sem"}, None)
            prep_st = build_fixture({"reading": "np_st"}, None)
            prep_cd = build_fixture({"reading": "np_cd"}, None)
            with tempfile.TemporaryDirectory() as tmp, patch.object(gate_score, "declared_set", fake_declared), \
                    contextlib.redirect_stdout(io.StringIO()):
                qm = qr.read(specs, Path(tmp) / "semq.json", k=1, resamples=R, build=build_fixture_quote)
            note = npr.article_note()
        finally:
            npr.uninstall_article_map()
    check("with a map np_sem clusters are articles", prep["cluster"] == "article" and set(prep["listed"].values()) == {"aA", "aB", "aC"}
          and all(r["cluster"] in {"aA", "aB", "aC"} for arm in prep["arms"].values() for r in arm) and "articles" in note, note)
    check("the article map leaves np_st and np_cd alone", prep_st["cluster"] == "table" and len(set(prep_st["listed"].values())) == 6
          and prep_cd["cluster"] == "document" and all(r["cluster"].startswith("doc") for arm in prep_cd["arms"].values() for r in arm))
    check("arm (d) of np_sem is clustered by article too", qm["sets"][0]["quote_gate"]["quote_minus_b1"]["clusters"] == 3
          and qm["sets"][0]["cluster"] == "article")
    check("the point estimates do not depend on the clustering", prep["arms"]["shimmer"] and
          [r["label"] for r in prep["arms"]["shimmer"]] == [r["label"] for r in plain["arms"]["shimmer"]])
    check("restored after uninstall", fr.prepared is npr._originals["prepared"] and qr.add_quote is npr._originals["add_quote"]
          and npr._state["article_map"] is None)
    # the two maps are independent: a paper map does not cluster np_sem, an article map does not cluster np_st
    with patch.object(npr, "EXPECTED_PAPERS", 3), patch.object(npr, "EXPECTED_ARTICLES", 3):
        npr.install_paper_map(PAPERS)
        try:
            a = build_fixture({"reading": "np_sem"}, None)
            b = build_fixture({"reading": "np_st"}, None)
            npr.install_article_map(ARTICLES)
            try:
                c = build_fixture({"reading": "np_sem"}, None)
                d = build_fixture({"reading": "np_st"}, None)
            finally:
                npr.uninstall_article_map()
            hooked = fr.prepared is npr._prepared
            e2 = build_fixture({"reading": "np_st"}, None)
        finally:
            npr.uninstall_paper_map()
    check("a paper map does not cluster np_sem", a["cluster"] == "table" and b["cluster"] == "paper")
    check("both maps together cluster each set by its own", c["cluster"] == "article" and d["cluster"] == "paper")
    check("removing one map keeps the other's hook, removing both restores",
          hooked and e2["cluster"] == "paper" and fr.prepared is npr._originals["prepared"])
    # refusals
    npr.install_article_map({"tab0": "aA"})
    try:
        why = caught(lambda: build_fixture({"reading": "np_sem"}, None))
    finally:
        npr.uninstall_article_map()
    check("an article map that leaves a table out is refused", why is not None and "no article" in why, why)
    npr.install_article_map(ARTICLES)
    try:
        why = caught(lambda: build_fixture({"reading": "np_sem"}, None))   # EXPECTED_ARTICLES is 45
    finally:
        npr.uninstall_article_map()
    check("an article count other than 45 is refused", why is not None and "section 20 says 45" in why, why)
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "bad.json"
        bad.write_text(json.dumps({"t": 5}), encoding="utf-8")
        check("a malformed article map is refused", bool(caught(lambda: npr.load_article_map(bad))))
        wrapped = Path(tmp) / "w.json"
        wrapped.write_text(json.dumps({"document_to_article": ARTICLES}), encoding="utf-8")
        flat = Path(tmp) / "f.json"
        flat.write_text(json.dumps(ARTICLES), encoding="utf-8")
        check("a wrapped and a flat article map are read", npr.load_article_map(wrapped) == ARTICLES == npr.load_article_map(flat))
    # the CLI: --article-map is taken before the tool word and the np_sem note is printed
    seen = {}
    amap = None
    with tempfile.TemporaryDirectory() as tmp:
        amap = Path(tmp) / "a.json"
        amap.write_text(json.dumps(ARTICLES), encoding="utf-8")
        argv = ["--reading", "np_sem", "--set-file", "S3", "--keys", "k3", "--b3-session", "sess", "--b1-pass", "p", "r"]
        printed = io.StringIO()
        with patch.object(qr, "read", lambda specs_, out_, **kw: seen.update(specs=specs_, hooked=fr.prepared is npr._prepared)
                          or (_ for _ in ()).throw(ValueError("stop"))), \
                contextlib.redirect_stdout(printed), patch.object(sys, "stderr", io.StringIO()):
            code = npr.main(["--article-map", str(amap), "quote", "read"] + argv + ["--k", "1", "--out", "x.json"])
        npr.uninstall_article_map()
    check("the wrapper takes --article-map, hooks np_sem and prints the article line",
          code == 4 and [s["reading"] for s in seen.get("specs", [])] == ["np_sem"] and seen.get("hooked")
          and "np_sem clusters are articles" in printed.getvalue(), printed.getvalue())
    printed = io.StringIO()
    with patch.object(qr, "read", lambda specs_, out_, **kw: (_ for _ in ()).throw(ValueError("stop"))), \
            contextlib.redirect_stdout(printed), patch.object(sys, "stderr", io.StringIO()):
        npr.main(["quote", "read"] + argv + ["--k", "1", "--out", "x.json"])
    check("without a map the line says np_sem clusters are tables", "np_sem clusters are tables, not articles" in printed.getvalue()
          and "np_st clusters" not in printed.getvalue(), printed.getvalue())
    # a plan file: the np_sem line for a plan naming np_sem, no np_st line when the plan names np_sem alone
    with tempfile.TemporaryDirectory() as tmp:
        plan = Path(tmp) / "plan.json"
        plan.write_text(json.dumps({"sets": [{"reading": "np_sem", "set_file": "S3", "keys": ["k"], "b3_session": ["s"], "b1_pass": [["p", "r"]]}]}), encoding="utf-8")
        printed = io.StringIO()
        with patch.object(qr, "read", lambda specs_, out_, **kw: seen.update(plan_specs=specs_) or (_ for _ in ()).throw(ValueError("stop"))),                 contextlib.redirect_stdout(printed), patch.object(sys, "stderr", io.StringIO()):
            code = npr.main(["quote", "read", "--plan", str(plan), "--k", "1", "--out", "x.json"])
        plan2 = Path(tmp) / "plan2.json"
        plan2.write_text(json.dumps({"sets": [{"reading": "np_cd", "set_file": "S1", "keys": ["k"], "b3_runs": "r", "b1_pass": [["p", "r"]]},
                                              {"reading": "np_st", "set_file": "S2", "keys": ["k"], "b3_runs": "r", "b1_pass": [["p", "r"]]}]}), encoding="utf-8")
        printed2 = io.StringIO()
        with patch.object(qr, "read", lambda specs_, out_, **kw: seen.update(plan_specs2=specs_) or (_ for _ in ()).throw(ValueError("stop"))),                 contextlib.redirect_stdout(printed2), patch.object(sys, "stderr", io.StringIO()):
            code2 = npr.main(["quote", "read", "--plan", str(plan2), "--k", "1", "--out", "x.json"])
    check("a plan naming np_sem alone prints the article line and no np_st line, and reaches quote_read",
          code == 4 and [s["reading"] for s in seen.get("plan_specs", [])] == ["np_sem"]
          and "np_sem clusters are tables" in printed.getvalue() and "np_st clusters" not in printed.getvalue(), printed.getvalue())
    check("a plan naming np_cd and np_st prints the np_st line as before and no np_sem line",
          code2 == 4 and [s["reading"] for s in seen.get("plan_specs2", [])] == ["np_cd", "np_st"]
          and "np_st clusters are tables" in printed2.getvalue() and "np_sem" not in printed2.getvalue(), printed2.getvalue())
    # the cloud arm for np_sem
    rows = [dict(r, cluster="tab%d" % (i // 2)) for i, r in enumerate(st_rows(6, 2, 8))]
    fake_cloud = {"rows": rows, "empty": {}, "record": {"group": "judge_direct", "groups": {}}, "no_score": None}
    with patch.object(gate_score, "set_items", lambda sf, b: ("x", {r["item_id"]: r["cluster"] for r in rows})):
        e_t = npr.cloud_entry("np_sem", "unused", fake_cloud, R)
        npr.install_article_map(ARTICLES)
        try:
            e_a = npr.cloud_entry("np_sem", "unused", fake_cloud, R)
            e_st = npr.cloud_entry("np_st", "unused", fake_cloud, R)
        finally:
            npr.uninstall_article_map()
    check("the np_sem cloud entry is a descriptive figure on tables, then on articles",
          e_t["cluster"] == "table" and e_t["clusters"] == 6 and e_a["cluster"] == "article" and e_a["clusters"] == 3
          and close(e_t["figure"], e_a["figure"]) and e_t["set_name"] == "newpools_semtab_big" and e_t["bar"] == "none: descriptive only")
    check("an article map does not change the np_st cloud entry", e_st["cluster"] == "table" and e_st["clusters"] == 6)
    rep2 = {"sets": [e_a], "cluster_note": npr.cluster_note(), "article_note": "np_sem clusters are articles (x)"}
    lines = npr.cloud_summary_lines(rep2)
    check("the cloud summary names the article line and no id", any("np_sem clusters are articles" in l for l in lines)
          and any(l.startswith("cloud np_sem") for l in lines) and chr(0x2014) not in "\n".join(lines))
    check("read_cloud accepts np_sem and refuses a reading outside the three", "np_cd or np_st" in (
        caught(lambda: npr.read_cloud([{"reading": "cd", "set_file": "x"}], Path(tempfile.gettempdir()) / "np_never_written.json", k=1)) or ""))


# ---------------------------------------------------------------------------
# the cloud arm from one two-group folder


@contextlib.contextmanager
def cloud_fixture():
    """Three ContraDoc documents declared as newpools_cd_fresh60 (a fixture declaration), one gate run holding both
    groups, and in-memory keys, as beta_read_checks does for contradoc_val34."""
    import cloud_reference_checks as base
    import cloud_reference_steering_checks as stc
    import beta_read_checks as brc
    with base.sandbox() as box:
        tmp = Path(box.tmp)
        set_file, prompts = base.gate_files(tmp)
        frozen = base.frozen_fixture(tmp)
        declared = base.declared_sets_file(tmp, set_file, "declared.json", name="newpools_cd_fresh60")
        with patch.object(gate_score, "CLOUD_SETS_PATH", declared), patch.object(gate_score, "_frozen_set_paths", lambda: frozen):
            base.go_gate(box, stc.GateClient(), set_file, prompts, name="both", gate_set_name="newpools_cd_fresh60",
                         groups=("judge_direct", "judge_reason"))
            gold = dict(stc.GOLD, i03="CLEAR")
            tables = {str(tmp / "nokeys" / (d + ".json")): {"document_id": d, "benchmark": "contradoc",
                                                             "items": [{"item_id": i, "document_id": d, "rule_id": "R1", "benchmark": "contradoc"}]}
                      for d, i in base.GATE_DOCS.items()}
            reads = []
            with brc.memory_scorer(tables, gold, reads):
                yield types.SimpleNamespace(tmp=tmp, set_file=set_file, prompts=prompts, runs=box.runs, keys=list(tables), reads=reads)


def test_cloud_arm():
    npr.register()
    with cloud_fixture() as f:
        run = f.runs / "both"
        meas = json.loads((run / "replay_measurement.json").read_text(encoding="utf-8"))
        groups_field = meas.get("groups")
        check("the fixture run holds both groups in one folder", groups_field == ["judge_direct", "judge_reason"]
              and {r["group"] for r in meas["rows"]} == {"judge_direct", "judge_reason"}, groups_field)
        by_key = beta_read.keys_by_document(f.keys)
        cloud = beta_read.cloud_arm("contradoc", f.prompts, {g: run for g in beta_read.GROUPS}, by_key, f.set_file, None)
        check("beta_read.cloud_arm reads the same folder for both groups", cloud["record"]["group"] in beta_read.GROUPS
              and set(cloud["record"]["groups"]) == {"judge_direct", "judge_reason"}
              and all(isinstance(v, dict) for v in cloud["record"]["groups"].values()) and len(cloud["rows"]) == 3, cloud["record"])
        out = f.tmp / "cloud_report.json"
        specs = npr._cloud_specs_from_argv(["--reading", "np_cd", "--set-file", str(f.set_file), "--keys", *f.keys,
                                            "--cloud-prompts", str(f.prompts), "--cloud-run", str(run)])
        check("--cloud-run gives the one folder to both groups", specs[0]["runs"] == {"judge_direct": str(run), "judge_reason": str(run)})
        with contextlib.redirect_stdout(io.StringIO()):
            rep = npr.read_cloud(specs, out, k=1, resamples=R)
        s = rep["sets"][0]
        check("the cloud report is a figure with coverage and a 95 percent interval", isinstance(s["figure"], float)
              and s["coverage"] == 1.0 and s["interval"]["level"] == 0.95 and len(s["interval"]["interval"]) == 2
              and s["items"] == 3 and s["clusters"] == 3, s)
        check("the cloud figure is the chosen group's (judge_direct is right on the fixture)", s["record"]["group"] == "judge_direct"
              and s["figure"] == 1.0, s["record"])
        check("the cloud arm is marked descriptive, no bar", s["bar"] == "none: descriptive only" and "never a bar" in rep["arm"])
        check("the cloud read is logged k=1 before the score", out.with_name(out.name + ".k1.log").read_text(encoding="utf-8").count("k=1") == 1)
        lines = "\n".join(npr.cloud_summary_lines(rep))
        ids = ["cd00", "cd01", "cd02", "i00", "i01", "i02"]
        check("the printed cloud lines hold counts and figures, no id", not [i for i in ids if i in lines] and "descriptive, no bar" in lines
              and chr(0x2014) not in lines, lines)
        check("an existing cloud report is refused", "exists" in (caught(lambda: npr.read_cloud(specs, out, k=1, resamples=R)) or ""))
        check("k other than 1 is refused", "k is 1" in (caught(lambda: npr.read_cloud(specs, f.tmp / "o2.json", k=2)) or ""))
        check("a reading other than np_cd or np_st is refused", "np_cd or np_st" in (
            caught(lambda: npr.read_cloud([dict(specs[0], reading="cd")], f.tmp / "o3.json", k=1)) or ""))
        # a wrong group folder: a one-group run read for both groups is not read as both
        # through main (the CLI), a second report path
        out2 = f.tmp / "cli_report.json"
        argv = ["cloud", "--reading", "np_cd", "--set-file", str(f.set_file), "--keys", *f.keys, "--cloud-prompts", str(f.prompts),
                "--cloud-run", str(run), "--k", "1", "--out", str(out2)]
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            code = npr.main(argv)
        check("the CLI reads the cloud arm and prints figures only", code == 0 and "cloud np_cd" in printed.getvalue()
              and not [i for i in ids if i in printed.getvalue()] and out2.is_file(), printed.getvalue())
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            again = npr.main(argv)
        check("a second CLI cloud read is refused", again == 4 and "written once" in err.getvalue(), err.getvalue())
        # the paper map reaches the cloud arm for np_st only
        npr.install_paper_map(PAPERS)
        try:
            rows = [dict(r, cluster="tab%d" % (i // 2)) for i, r in enumerate(st_rows(6, 2, 8))]
            fake_cloud = {"rows": rows, "empty": {}, "record": {"group": "judge_direct", "groups": {}}, "no_score": None}
            with patch.object(gate_score, "set_items", lambda sf, b: ("x", {r["item_id"]: r["cluster"] for r in rows})):
                with patch.object(npr, "EXPECTED_PAPERS", 3):
                    e = npr.cloud_entry("np_st", "unused", fake_cloud, R)
                e2 = npr.cloud_entry("np_st", "unused", dict(fake_cloud, rows=rows), R)
        finally:
            npr.uninstall_paper_map()
        check("the paper map clusters the np_st cloud interval by paper", e["cluster"] == "paper" and e["clusters"] == 3
              and e["items"] == 12 and 0 < e["figure"] < 1, e)
        check("np_st cloud figure does not depend on the clustering", close(e["figure"], e2["figure"]))
    nogroup = {"rows": None, "empty": {}, "record": {"group": None, "groups": {}}, "no_score": "the cloud arm was not run: no group run"}
    e = npr.cloud_entry("np_cd", "unused", nogroup, R)
    check("a cloud arm with no group run says no score, never all-abstain", e["figure"].startswith("no score: the cloud arm was not run"), e)


# ---------------------------------------------------------------------------
# al1_sem: active-learning round 1 read the np_sem way under a reading and a declared set of its own


AL1_TABLES, AL1_ARTICLES, AL1_ITEMS = 47, 23, 216


def al1_fixture_rows():
    """47 invented tables (28 of 5 items, 19 of 4: 216 items) under 23 invented articles, as AL1's counts."""
    rows, article_of, k = [], {}, 0
    for t in range(AL1_TABLES):
        table = "t%02d" % t
        article_of[table] = "a%02d" % (t % AL1_ARTICLES)
        for _ in range(5 if t < 28 else 4):
            gold = "supports" if k % 2 == 0 else "refutes"
            rows.append({"item_id": "i%03d" % k, "cluster": table, "label": gold, "gold": gold})
            k += 1
    return rows, article_of


def al1_prepared(reading, rows):
    listed = {r["item_id"]: r["cluster"] for r in rows}
    return fr.prepared(reading, listed, {"rows": rows, "empty": {}}, {"rows": [dict(r) for r in rows], "empty": {}})


def al1_set_file(folder, rows, name="set_ids.json"):
    by_doc = {}
    for r in rows:
        by_doc.setdefault(r["cluster"], []).append(r["item_id"])
    path = Path(folder) / name
    path.write_text(json.dumps({"scitab": [{"document_id": d, "item_ids": ids} for d, ids in sorted(by_doc.items())]}),
                    encoding="utf-8")
    return path


def al1_declared_config(folder, rows, shipped_raw):
    """A fixture copy of the shipped declarations: the closed sets and newpools_semtab_big as shipped, and
    al1_semtab_r2 with the shipped counts but pins over the fixture ids (the real pins are over real ids)."""
    value = json.loads(shipped_raw)
    al1 = next(s for s in value["sets"] if s["name"] == "al1_semtab_r2")
    docs = sorted({r["cluster"] for r in rows})
    items = [r["item_id"] for r in rows]
    al1 = dict(al1, pins=[{"over": over, "forms": [form], "sha256": gate_score.id_list_digest(ids, form)}
                          for over, ids in (("document_ids", docs), ("item_ids", items)) for form in ("joined", "lines")])
    value["sets"] = [s for s in value["sets"] if s["name"] == "newpools_semtab_big"] + [al1]
    path = Path(folder) / "declared.json"
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def test_al1_sem():
    npr.register()
    t = beta_read.READINGS
    al1 = t["al1_sem"]
    check("al1_sem is registered for al1_semtab_r2, scitab, two-class, table clusters",
          al1["set_name"] == "al1_semtab_r2" and al1["benchmark"] == "scitab" and al1["setting"] == "2-class"
          and al1["cluster"] == "table", al1)
    check("al1_sem differs from st_a only in set name and sample line, and np_sem is as before",
          {k: v for k, v in al1.items() if k not in ("set_name", "sample")} == {k: v for k, v in t["st_a"].items() if k not in ("set_name", "sample")}
          and al1 is not t["st_a"] and t["np_sem"]["set_name"] == "newpools_semtab_big")
    check("the article counts: np_sem 45 (NEWPOOLS_PREREG section 20), al1_sem 23 (the AL1 pre-registration)",
          npr.expected_articles("np_sem") == 45 and npr.expected_articles("al1_sem") == 23)
    rows, amap = al1_fixture_rows()
    # proof 1: the AL1 set is accepted under its 23 articles
    npr.install_article_map(amap)
    try:
        why = None
        try:
            prep = al1_prepared("al1_sem", rows)
        except ValueError as exc:
            prep, why = None, str(exc)
        # proof 2a: np_sem still demands 45: the same 23-article map is refused for np_sem
        np_why = caught(lambda: al1_prepared("np_sem", rows))
        # proof 3a: a wrong article count for al1_sem is refused (one article folded into another: 22)
        npr.install_article_map(dict(amap, **{k: "a00" for k, v in amap.items() if v == "a01"}))
        al1_wrong = caught(lambda: al1_prepared("al1_sem", rows))
    finally:
        npr.uninstall_article_map()
    check("AL1 proof 1: al1_sem with the 23-article map is accepted and clusters by article",
          prep is not None and prep["cluster"] == "article" and len(set(prep["listed"].values())) == AL1_ARTICLES
          and len(prep["listed"]) == AL1_ITEMS, why)
    check("AL1 proof 2a: np_sem still refuses a map that gives 23 articles (it demands 45)",
          np_why is not None and "gives 23 articles" in np_why and "section 20 says 45" in np_why, np_why)
    check("AL1 proof 3a: al1_sem refuses a map that gives 22 articles",
          al1_wrong is not None and "gives 22 articles" in al1_wrong and "says 23" in al1_wrong, al1_wrong)
    # the declared sets: the shipped entries, then declared_set on fixture files
    shipped = gate_score.cloud_sets()["sets"]
    big, a1 = shipped.get("newpools_semtab_big") or {}, shipped.get("al1_semtab_r2") or {}
    check("AL1 proof 2b: the shipped newpools_semtab_big still declares 81 documents and 409 items",
          (big.get("documents"), big.get("items"), len(big.get("pins") or [])) == (81, 409, 4), big)
    check("the shipped al1_semtab_r2 declares 47 documents, 216 items and four id pins",
          (a1.get("documents"), a1.get("items"), sorted((p["over"], tuple(p["forms"])) for p in a1.get("pins") or []))
          == (47, 216, [("document_ids", ("joined",)), ("document_ids", ("lines",)), ("item_ids", ("joined",)), ("item_ids", ("lines",))]), a1)
    with tempfile.TemporaryDirectory() as tmp:
        cfg = al1_declared_config(tmp, rows, gate_score.CLOUD_SETS_PATH.read_text(encoding="utf-8"))
        good = al1_set_file(tmp, rows)
        short = al1_set_file(tmp, rows[:-1], "short.json")
        with patch.object(gate_score, "frozen_set_ids", lambda: (set(), set())):
            ok_why, got = None, None
            try:
                got = gate_score.declared_set(good, "scitab", "al1_semtab_r2", path=cfg)
            except ValueError as exc:
                ok_why = str(exc)
            big_why = caught(lambda: gate_score.declared_set(good, "scitab", "newpools_semtab_big", path=cfg))
            short_why = caught(lambda: gate_score.declared_set(short, "scitab", "al1_semtab_r2", path=cfg))
    check("AL1 proof 1b: a 216-item, 47-table set file is accepted as al1_semtab_r2",
          got is not None and got["name"] == "al1_semtab_r2", ok_why)
    check("AL1 proof 2c: the same file is refused as newpools_semtab_big (81 documents, 409 items)",
          big_why is not None and "holds 216 items in 47 documents" in big_why and "holds 409 in 81" in big_why, big_why)
    check("AL1 proof 3b: a file one item short is refused as al1_semtab_r2 by its count",
          short_why is not None and "holds 215 items in 47 documents" in short_why and "holds 216 in 47" in short_why, short_why)


# ---------------------------------------------------------------------------
# np_cd_first20 and np_cd_first40: the ContraDoc fresh cloud subsets read the np_cd way under readings and declared
# sets of their own (D-1211); np_cd keeps newpools_cd_fresh60


CD_FIRST = {"np_cd_first20": ("cd_fresh_60_first20", 20), "np_cd_first40": ("cd_fresh_60_first40", 40)}


def cd_first_set_file(folder, n, name):
    """n invented ContraDoc documents, one item each, as a set file."""
    path = Path(folder) / name
    path.write_text(json.dumps({"contradoc": [{"item_id": "cf%02d" % i, "document_id": "df%02d" % i} for i in range(n)]}),
                    encoding="utf-8")
    return path


def cd_first_declared_config(folder, shipped_raw):
    """A fixture copy of the shipped declarations: the closed sets and newpools_cd_fresh60 as shipped, and the two
    subsets with their shipped counts but pins over the fixture ids (the real pins are over real ids)."""
    value = json.loads(shipped_raw)
    keep = [s for s in value["sets"] if s["name"] == "newpools_cd_fresh60"]
    for set_name, n in CD_FIRST.values():
        entry = next(s for s in value["sets"] if s["name"] == set_name)
        docs = ["df%02d" % i for i in range(n)]
        items = ["cf%02d" % i for i in range(n)]
        keep.append(dict(entry, pins=[{"over": over, "forms": [form], "sha256": gate_score.id_list_digest(ids, form)}
                                      for over, ids in (("document_ids", docs), ("item_ids", items)) for form in ("joined", "lines")]))
    value["sets"] = keep
    path = Path(folder) / "declared_cd.json"
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def test_cd_first():
    npr.register()
    t = beta_read.READINGS
    for reading, (set_name, n) in CD_FIRST.items():
        e = t[reading]
        check("%s is registered for %s, contradoc, document clusters" % (reading, set_name),
              e["set_name"] == set_name and e["benchmark"] == "contradoc" and e["setting"] is None and e["cluster"] == "document", e)
        check("%s differs from cd only in set name and sample line" % reading,
              {k: v for k, v in e.items() if k not in ("set_name", "sample")} == {k: v for k, v in t["cd"].items() if k not in ("set_name", "sample")}
              and e is not t["cd"])
    check("CD proof 2a: np_cd is still bound to newpools_cd_fresh60 with its 60-document sample line",
          t["np_cd"]["set_name"] == "newpools_cd_fresh60" and t["np_cd"]["sample"].startswith("60 documents"), t["np_cd"])
    check("both CLIs take the two subset readings", "np_cd_first20" in fr._set_parser().format_help()
          and "np_cd_first40" in qr._set_parser().format_help())
    # the cloud arm asks declared_set for each reading's own set
    asked = []

    def record(set_file, benchmark, name, path=None):
        asked.append((benchmark, name))
        raise ValueError("stop after the name")

    with tempfile.TemporaryDirectory() as tmp, patch.object(gate_score, "declared_set", record):
        for reading in ("np_cd", "np_cd_first20", "np_cd_first40"):
            caught(lambda: npr.read_cloud([{"reading": reading, "set_file": "S", "keys": ["k"], "prompts": "P", "runs": {}}],
                                          Path(tmp) / ("%s.json" % reading), k=1))
    check("CD proof 1a: the cloud arm reads np_cd_first20 and np_cd_first40 as their own sets, np_cd as newpools_cd_fresh60",
          asked == [("contradoc", "newpools_cd_fresh60"), ("contradoc", "cd_fresh_60_first20"), ("contradoc", "cd_fresh_60_first40")], asked)
    # the shipped entries
    shipped = gate_score.cloud_sets()["sets"]
    old = shipped.get("newpools_cd_fresh60") or {}
    check("CD proof 2b: the shipped newpools_cd_fresh60 still declares 60 documents and 60 items",
          (old.get("documents"), old.get("items"), len(old.get("pins") or [])) == (60, 60, 4), old)
    for set_name, n in CD_FIRST.values():
        e = shipped.get(set_name) or {}
        check("the shipped %s declares %d documents, %d items and four id pins" % (set_name, n, n),
              (e.get("benchmark"), e.get("documents"), e.get("items"), sorted((p["over"], tuple(p["forms"])) for p in e.get("pins") or []))
              == ("contradoc", n, n, [("document_ids", ("joined",)), ("document_ids", ("lines",)), ("item_ids", ("joined",)), ("item_ids", ("lines",))]), e)
    # declared_set on fixture files
    with tempfile.TemporaryDirectory() as tmp:
        cfg = cd_first_declared_config(tmp, gate_score.CLOUD_SETS_PATH.read_text(encoding="utf-8"))
        f20, f40 = cd_first_set_file(tmp, 20, "first20.json"), cd_first_set_file(tmp, 40, "first40.json")
        short = cd_first_set_file(tmp, 19, "short.json")
        with patch.object(gate_score, "frozen_set_ids", lambda: (set(), set())):
            got = {}
            for set_name, path in (("cd_fresh_60_first20", f20), ("cd_fresh_60_first40", f40)):
                try:
                    got[set_name] = gate_score.declared_set(path, "contradoc", set_name, path=cfg)["name"]
                except ValueError as exc:
                    got[set_name] = "refused: %s" % exc
            old20 = caught(lambda: gate_score.declared_set(f20, "contradoc", "newpools_cd_fresh60", path=cfg))
            cross = caught(lambda: gate_score.declared_set(f20, "contradoc", "cd_fresh_60_first40", path=cfg))
            short_why = caught(lambda: gate_score.declared_set(short, "contradoc", "cd_fresh_60_first20", path=cfg))
    check("CD proof 1b: a 20-document file is accepted as cd_fresh_60_first20 and a 40-document file as cd_fresh_60_first40",
          got == {"cd_fresh_60_first20": "cd_fresh_60_first20", "cd_fresh_60_first40": "cd_fresh_60_first40"}, got)
    check("CD proof 2c: the 20-document file is refused as newpools_cd_fresh60 (60 documents, 60 items)",
          old20 is not None and "holds 20 items in 20 documents" in old20 and "holds 60 in 60" in old20, old20)
    check("CD proof 3a: the 20-document file is refused as cd_fresh_60_first40 by its count",
          cross is not None and "holds 20 items in 20 documents" in cross and "holds 40 in 40" in cross, cross)
    check("CD proof 3b: a file one document short is refused as cd_fresh_60_first20 by its count",
          short_why is not None and "holds 19 items in 19 documents" in short_why and "holds 20 in 20" in short_why, short_why)


# ---------------------------------------------------------------------------
# np_cd_n41_14: ContraDoc with the new Shimmer on cd_fresh_60_41 to _54 (CONTRADOC_NEWSHIMMER_PREREG sections 2 and 8),
# read the np_cd way under a reading and a declared set of its own; its shipped set entry is TO_FILL 4 there, so the
# declared_set proofs use a fixture entry (14 documents, 14 items, pins over fixture ids)

N41 = ("np_cd_n41_14", "cd_fresh_60_n41_14", 14)


def n41_declared_config(folder, shipped_raw):
    """A fixture copy of the shipped declarations with a cd_fresh_60_n41_14 entry shaped like cd_fresh_60_first20's
    (14 documents, 14 items, pins over the fixture ids df00 to df13 and cf00 to cf13)."""
    value = json.loads(shipped_raw)
    _reading, set_name, n = N41
    model = next(s for s in value["sets"] if s["name"] == "cd_fresh_60_first20")
    docs = ["df%02d" % i for i in range(n)]
    items = ["cf%02d" % i for i in range(n)]
    entry = dict(model, name=set_name, documents=n, items=n, source="fixture: CONTRADOC_NEWSHIMMER_PREREG sections 2 and 8",
                 pins=[{"over": over, "forms": [form], "sha256": gate_score.id_list_digest(ids, form)}
                       for over, ids in (("document_ids", docs), ("item_ids", items)) for form in ("joined", "lines")])
    value["sets"] = [s for s in value["sets"] if s["name"] in ("cd_fresh_60_first20",)] + [entry]
    path = Path(folder) / "declared_n41.json"
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def test_cd_n41():
    npr.register()
    reading, set_name, n = N41
    t = beta_read.READINGS
    e = t[reading]
    check("N41 proof 1: %s is registered for %s, contradoc, document clusters, 14 documents in its sample line" % (reading, set_name),
          e["set_name"] == set_name and e["benchmark"] == "contradoc" and e["setting"] is None and e["cluster"] == "document"
          and e["sample"].startswith("14 documents, 14 items"), e)
    check("N41 proof 2: %s differs from cd only in set name and sample line" % reading,
          {k: v for k, v in e.items() if k not in ("set_name", "sample")} == {k: v for k, v in t["cd"].items() if k not in ("set_name", "sample")}
          and e is not t["cd"])
    check("N41 proof 3: the earlier first-N readings keep their sets",
          (t["np_cd_first20"]["set_name"], t["np_cd_first40"]["set_name"]) == ("cd_fresh_60_first20", "cd_fresh_60_first40"))
    check("N41 proof 4: both CLIs take the reading", reading in fr._set_parser().format_help() and reading in qr._set_parser().format_help())
    asked = []

    def record(set_file, benchmark, name, path=None):
        asked.append((benchmark, name))
        raise ValueError("stop after the name")

    with tempfile.TemporaryDirectory() as tmp, patch.object(gate_score, "declared_set", record):
        why = caught(lambda: npr.read_cloud([{"reading": reading, "set_file": "S", "keys": ["k"], "prompts": "P", "runs": {}}],
                                            Path(tmp) / "n41.json", k=1))
    check("N41 proof 5: the cloud arm asks for cd_fresh_60_n41_14 itself", asked == [("contradoc", set_name)], (asked, why))
    with tempfile.TemporaryDirectory() as tmp:
        cfg = n41_declared_config(tmp, gate_score.CLOUD_SETS_PATH.read_text(encoding="utf-8"))
        f14, f20 = cd_first_set_file(tmp, n, "n41.json"), cd_first_set_file(tmp, 20, "first20.json")
        with patch.object(gate_score, "frozen_set_ids", lambda: (set(), set())):
            try:
                got = gate_score.declared_set(f14, "contradoc", set_name, path=cfg)["name"]
            except ValueError as exc:
                got = "refused: %s" % exc
            twenty = caught(lambda: gate_score.declared_set(f20, "contradoc", set_name, path=cfg))
            back = caught(lambda: gate_score.declared_set(f14, "contradoc", "cd_fresh_60_first20", path=cfg))
    check("N41 proof 6: a 14-document file is accepted as cd_fresh_60_n41_14 under a declared entry", got == set_name, got)
    check("N41 proof 7: a 20-document file is refused as cd_fresh_60_n41_14 by its count",
          twenty is not None and "holds 20 items in 20 documents" in twenty and "holds 14 in 14" in twenty, twenty)
    check("N41 proof 8: the 14-document file is refused as cd_fresh_60_first20",
          back is not None and "holds 14 items in 14 documents" in back, back)
    with tempfile.TemporaryDirectory() as tmp:
        npr.unregister()
        try:
            gone = caught(lambda: npr.read_cloud([{"reading": reading, "set_file": "S", "keys": ["k"], "prompts": "P", "runs": {}}],
                                                 Path(tmp) / "gone.json", k=1))
        finally:
            npr.register()
    check("N41 proof 9 (neutralised registration): without register the reading is refused by name",
          gone is not None and "np_cd_n41_14" in gone, gone)


# ---------------------------------------------------------------------------


def main():
    test_registration()
    test_pins()
    test_both_sets_one_call()
    test_clusters()
    test_cloud_arm()
    test_sem()
    test_al1_sem()
    test_cd_first()
    test_cd_n41()
    print("%d of %d checks failed" % (len(FAILED), COUNT[0]) if FAILED else "all %d checks ran clean" % COUNT[0])
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
