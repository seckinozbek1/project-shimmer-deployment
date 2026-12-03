#!/usr/bin/env python3
"""NEWPOOLS scoring wrapper: three more readings for fallback_read, quote_read and the cloud arm (NEWPOOLS_PREREG
sections 3 to 5, 10 to 14 and 20). It edits no file and holds no scoring of its own.

beta_read.READINGS knows only cd (contradoc_val34), st_a (scitab_val2c) and st_b (semtab_b30), so
gate_score.declared_set refuses the new set files. This wrapper registers, at run time and in this process
only (a documented, minimal runtime registration, never a file edit), three copies of existing readings:

    np_cd   a copy of cd,   set newpools_cd_fresh60 (ContraDoc, accuracy, cluster document)
    np_st   a copy of st_a, set newpools_st_big     (SciTab, two-class macro-F1, cluster table, or paper)
    np_sem  a copy of st_a, set newpools_semtab_big (SEM-TAB-FACTS big, fed as part dev, two-class macro-F1,
                                                     cluster table, or article; NEWPOOLS_PREREG section 20)

then calls fallback_read.main or quote_read.main unchanged, so one call scores the sets it is given together and the
pooled figures (item-weighted and set-equal) come from fallback_read's own code over exactly those sets. Section
20 keeps SEM-TAB out of the section 5 primary figure: np_sem is therefore read in a call of its own, never in the
call that pools np_cd and np_st. beta_read.py, fallback_read.py
and quote_read.py are held to their pinned SHA-256 before any of them is imported; any other file is refused.

SEM-TAB clusters (section 20 says articles, 45): the set file lists tables (81, one run each); a table-to-article map
is not in it. When one is given (--article-map FILE, JSON {table document id: article id}, optionally under the key
"document_to_article") the np_sem rows of every arm are put under their article the same way; without it np_sem
clusters are tables and a line says so.

Active-learning round 1 (D-1161, docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md sections 3 to 5) is read
the np_sem way under a reading of its own, so np_sem's checks stay as they were:

    al1_sem a copy of st_a, set al1_semtab_r2 (SEM-TAB-FACTS, 216 statements in 47 tables, 23 articles,
                                               AL1_SET_R2.json 587f5ba4; declared in config/cloud_reference_sets.json
                                               with its own counts and id pins)

Each SEM-TAB reading holds its own article count (expected_articles: np_sem EXPECTED_ARTICLES 45, al1_sem
AL1_EXPECTED_ARTICLES 23); an article map giving any other count for that reading's set is refused.

ContraDoc fresh (D-1208, D-1211, docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md sections 2, 3, 9.1 and 9.3) runs
its cloud arm on the first N of the sealed order, so each N is a reading of its own, read the np_cd way (document
clusters); np_cd keeps newpools_cd_fresh60:

    np_cd_first20 a copy of cd, set cd_fresh_60_first20 (ContraDoc, 20 documents, 20 items, set_ids 51b31926)
    np_cd_first40 a copy of cd, set cd_fresh_60_first40 (ContraDoc, 40 documents, 40 items, set_ids c741126d)

ContraDoc with the new Shimmer (D-1273, D-1277; docs/loop/stages/drafts/CONTRADOC_NEWSHIMMER_PREREG_20261203.md
sections 2 and 8) reads documents _41 to _54 of the same sealed order, never run or read before, under a reading of
its own (its declared set entry and id pins come from role B's set file, TO_FILL 4 of that prereg):

    np_cd_n41_14  a copy of cd, set cd_fresh_60_n41_14 (ContraDoc, 14 documents, 14 items)

SciTab clusters (section 12 says 12 papers). A table-to-paper map is not in the set file; when one is given
(--paper-map FILE, JSON {table document id: paper id}, optionally under the key "document_to_paper") the np_st
rows of every arm are put under their paper (a runtime remap of the prepared set; the interval, McNemar and
sign tests then cluster by paper). Without it np_st clusters are tables and a line says so.

    py -3.12 -X utf8 benchmark/baselines/newpools_read.py [--paper-map MAP.json] [--article-map MAP.json] fallback read ARGS...
    py -3.12 -X utf8 benchmark/baselines/newpools_read.py [--paper-map MAP.json] [--article-map MAP.json] quote read ARGS...
        ARGS are fallback_read's and quote_read's own (--reading np_cd|np_st|np_sem blocks, or --plan PLAN.json);
        quote_read prints arms (a) to (c) as fallback_read does, then (d), so it is the one call for all four.
    py -3.12 -X utf8 benchmark/baselines/newpools_read.py [--paper-map MAP.json] cloud
        --reading np_cd|np_st|np_sem|al1_sem|np_cd_first20|np_cd_first40|np_cd_n41_14 --set-file SET_IDS --keys KEY [KEY ...] --cloud-prompts B1_PROMPTS
        (--cloud-run RUN | --cloud-direct RUN --cloud-reason RUN)          (the block repeats for each set)
        --k 1 --out REPORT.json [--log LOG]

The cloud arm is read by beta_read.cloud_arm: a run folder holding both groups (judge_direct and judge_reason,
rows told apart by their group field) is given once with --cloud-run and read for each group. It is
descriptive, never a bar: full coverage (ABSTAIN and empty count wrong) with coverage beside it, and a 95
percent BCa cluster interval. Prints counts and figures only; writes one JSON report and refuses to overwrite it.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

PINNED = {
    "beta_read.py": "eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67",   # the file of commit cf07f9bd
    "fallback_read.py": "21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa",
    "quote_read.py": "dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc",
}


def check_pins(folder=None, pins=None):
    """Refuse (ValueError) unless each pinned file in `folder` has its pinned SHA-256. Run before any is imported."""
    folder = Path(folder or HERE)
    for name, want in (pins or PINNED).items():
        try:
            got = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        except OSError:
            raise ValueError("%s cannot be read: no NEWPOOLS reading" % name)
        if got != want:
            raise ValueError("%s is not the pinned file (SHA-256 %s...): no NEWPOOLS reading" % (name, want[:8]))


check_pins()

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402  (unchanged)
import quote_read as qr  # noqa: E402  (unchanged)

beta_read = fr.beta_read
gate_score = fr.gate_score
sn = fr.sn
metrics = fr.metrics

SCHEMA = "newpools-read-v1"
# new reading: (the existing reading it copies, its declared set)
NEW_READINGS = {"np_cd": ("cd", "newpools_cd_fresh60"), "np_st": ("st_a", "newpools_st_big"),
                "np_sem": ("st_a", "newpools_semtab_big"), "al1_sem": ("st_a", "al1_semtab_r2"),
                "np_cd_first20": ("cd", "cd_fresh_60_first20"), "np_cd_first40": ("cd", "cd_fresh_60_first40"),
                "np_cd_n41_14": ("cd", "cd_fresh_60_n41_14")}
EXPECTED = {"np_cd": ("contradoc", None), "np_st": ("scitab", "2-class"), "np_sem": ("scitab", "2-class"),
            "al1_sem": ("scitab", "2-class"), "np_cd_first20": ("contradoc", None), "np_cd_first40": ("contradoc", None),
            "np_cd_n41_14": ("contradoc", None)}
SAMPLES = {"np_cd": "60 documents, 60 items (NEWPOOLS_PREREG section 2, development-side leftovers of an earlier list)",
           "np_st": "118 claims in 32 tables (12 papers; NEWPOOLS_PREREG section 2)",
           "np_sem": "409 statements in 81 tables (45 articles; NEWPOOLS_PREREG sections 2 and 20; SEM-TAB-FACTS manual train, part dev, two-class)",
           "al1_sem": "216 statements in 47 tables (23 articles; ACTIVE_LEARNING_ROUND1_PREREG section 3, AL1_SET_R2.json 587f5ba4; SEM-TAB-FACTS, two-class)",
           "np_cd_first20": "20 documents, 20 items (CONTRADOC_FRESH_PREREG sections 2, 3 and 9.1, the first 20 of the sealed order, set_ids 51b31926; D-1211)",
           "np_cd_first40": "40 documents, 40 items (CONTRADOC_FRESH_PREREG sections 2, 3 and 9.1, the first 40 of the sealed order, set_ids c741126d; D-1211)",
           "np_cd_n41_14": "14 documents, 14 items (CONTRADOC_NEWSHIMMER_PREREG sections 2 and 8, cd_fresh_60_41 to _54 of the sealed order, never run or read before; D-1273, D-1277)"}
EXPECTED_PAPERS = 12
EXPECTED_ARTICLES = 45
AL1_EXPECTED_ARTICLES = 23
ST_READING = "np_st"
SEM_READING = "np_sem"
AL1_SEM_READING = "al1_sem"
SEM_READINGS = (SEM_READING, AL1_SEM_READING)
# where each SEM-TAB reading's article count is stated
ARTICLE_SOURCES = {SEM_READING: "NEWPOOLS_PREREG section 20", AL1_SEM_READING: "the AL1 pre-registration section 3"}


def expected_articles(reading):
    """The article count a SEM-TAB reading's set must have under the article map (read at call time)."""
    return {SEM_READING: EXPECTED_ARTICLES, AL1_SEM_READING: AL1_EXPECTED_ARTICLES}[reading]


_originals = {"prepared": fr.prepared, "add_quote": qr.add_quote}
_state = {"map": None, "article_map": None}


# ---------------------------------------------------------------------------
# the runtime registration


def register():
    """Add np_cd, np_st, np_sem, al1_sem, np_cd_first20, np_cd_first40 and np_cd_n41_14 to beta_read.READINGS as copies of cd and st_a with the set name changed (and
    the sample line that names the set). Idempotent; refused if a source reading is not what the copy assumes."""
    table = beta_read.READINGS
    for name, (source, set_name) in NEW_READINGS.items():
        src = table[source]
        if (src["benchmark"], src["setting"]) != EXPECTED[name]:
            raise ValueError("reading %s is not the benchmark and class setting its NEWPOOLS copy expects" % source)
        entry = copy.deepcopy(src)
        entry["set_name"] = set_name
        entry["sample"] = SAMPLES[name]
        if name in table and table[name] != entry:
            raise ValueError("reading %s is already registered otherwise" % name)
        table[name] = entry
    return {n: table[n] for n in NEW_READINGS}


def unregister():
    for name in NEW_READINGS:
        beta_read.READINGS.pop(name, None)


# ---------------------------------------------------------------------------
# paper clusters (np_st) and article clusters (np_sem)


def load_paper_map(path, key="document_to_paper", what="paper"):
    """{table document id: paper id} from a JSON file (flat, or under "document_to_paper"). The same reader gives
    the np_sem article map (key "document_to_article")."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(value, dict) and isinstance(value.get(key), dict):
        value = value[key]
    if not isinstance(value, dict) or not value:
        raise ValueError("the %s map is not a non-empty {table: %s} object" % (what, what))
    for k, v in value.items():
        if not (isinstance(k, str) and k and isinstance(v, str) and v):
            raise ValueError("the %s map holds a table or a %s that is not a non-empty text" % (what, what))
    return dict(value)


def load_article_map(path):
    return load_paper_map(path, "document_to_article", "article")


def _map_of(reading):
    if reading in SEM_READINGS:
        return _state["article_map"]
    return {ST_READING: _state["map"]}.get(reading)


def _paper_of(cluster, reading=ST_READING):
    m = _map_of(reading)
    if cluster not in m:
        if reading in SEM_READINGS:
            raise ValueError("a table of the set has no article in the article map")
        raise ValueError("a table of the set has no paper in the paper map")
    return m[cluster]


def _remap_rows(rows, reading=ST_READING):
    return [dict(r, cluster=_paper_of(r["cluster"], reading)) for r in rows]


def _remap_set(s):
    """The prepared set with every arm's clusters changed from tables to papers (np_st with a paper map) or to
    articles (np_sem or al1_sem with an article map); every other set, and each set without its map, as it is."""
    reading = s["reading"]
    if reading not in (ST_READING,) + SEM_READINGS or _map_of(reading) is None:
        return s
    arms = {name: _remap_rows(rows, reading) for name, rows in s["arms"].items()}
    listed = {i: _paper_of(c, reading) for i, c in s["listed"].items()}
    units = len(set(listed.values()))
    if reading == ST_READING:
        if units != EXPECTED_PAPERS:
            raise ValueError("the paper map gives %d papers for the set, NEWPOOLS_PREREG section 12 says %d" % (units, EXPECTED_PAPERS))
        return dict(s, arms=arms, listed=listed, cluster="paper")
    want = expected_articles(reading)
    if units != want:
        raise ValueError("the article map gives %d articles for the set, %s says %d" % (units, ARTICLE_SOURCES[reading], want))
    return dict(s, arms=arms, listed=listed, cluster="article")


def _prepared(reading, listed, system, b1):
    return _remap_set(_originals["prepared"](reading, listed, system, b1))


def _add_quote(prepared_set, system, b1, passes, any_quote, relations=None):
    s = _originals["add_quote"](prepared_set, system, b1, passes, any_quote, relations)
    if s["reading"] in (ST_READING,) + SEM_READINGS and _map_of(s["reading"]) is not None and "quote" in s["arms"]:
        s = dict(s, arms=dict(s["arms"], quote=_remap_rows(s["arms"]["quote"], s["reading"])))
    return s


def _hook():
    fr.prepared = _prepared
    qr.add_quote = _add_quote


def _unhook_if_idle():
    if _state["map"] is None and _state["article_map"] is None:
        fr.prepared = _originals["prepared"]
        qr.add_quote = _originals["add_quote"]


def install_paper_map(path_or_map):
    """From now on np_st's prepared sets (fallback_read.prepared, quote_read.add_quote) cluster by paper."""
    _state["map"] = load_paper_map(path_or_map) if not isinstance(path_or_map, dict) else dict(path_or_map)
    _hook()


def uninstall_paper_map():
    _state["map"] = None
    _unhook_if_idle()


def install_article_map(path_or_map):
    """From now on np_sem's prepared sets cluster by article."""
    _state["article_map"] = load_article_map(path_or_map) if not isinstance(path_or_map, dict) else dict(path_or_map)
    _hook()


def uninstall_article_map():
    _state["article_map"] = None
    _unhook_if_idle()


def cluster_note():
    if _state["map"] is None:
        return "np_st clusters are tables, not papers: no table-to-paper map was given (NEWPOOLS_PREREG section 12 asks for papers)"
    return "np_st clusters are papers (%d tables under %d papers from the map)" % (
        len(_state["map"]), len(set(_state["map"].values())))


def article_note(reading=SEM_READING):
    if _state["article_map"] is None:
        return "%s clusters are tables, not articles: no table-to-article map was given (%s asks for articles)" % (
            reading, ARTICLE_SOURCES[reading])
    return "%s clusters are articles (%d tables under %d articles from the map)" % (
        reading, len(_state["article_map"]), len(set(_state["article_map"].values())))


# ---------------------------------------------------------------------------
# the cloud arm


class _Parser(__import__("argparse").ArgumentParser):
    def error(self, message):
        raise ValueError("cloud arguments: %s" % message)


def _cloud_specs_from_argv(rest):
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
        p = _Parser(prog="newpools_read.py cloud (one set)", add_help=False, allow_abbrev=False)
        p.add_argument("--reading", required=True)
        p.add_argument("--set-file", required=True)
        p.add_argument("--keys", nargs="+", required=True)
        p.add_argument("--cloud-prompts", required=True)
        p.add_argument("--cloud-run")
        p.add_argument("--cloud-direct")
        p.add_argument("--cloud-reason")
        ns = p.parse_args(block)
        if ns.cloud_run and (ns.cloud_direct or ns.cloud_reason):
            raise ValueError("give --cloud-run alone, or --cloud-direct and --cloud-reason")
        runs = ({g: ns.cloud_run for g in beta_read.GROUPS} if ns.cloud_run else
                {g: r for g, r in (("judge_direct", ns.cloud_direct), ("judge_reason", ns.cloud_reason)) if r})
        if not runs:
            raise ValueError("a cloud run folder is needed for each set")
        specs.append({"reading": ns.reading, "set_file": ns.set_file, "keys": ns.keys, "prompts": ns.cloud_prompts, "runs": runs})
    return specs


def cloud_entry(reading, set_file, cloud, resamples=None):
    """One set's cloud figures from beta_read.cloud_arm's {rows, empty, record, no_score}: full coverage (ABSTAIN
    and every empty count wrong), coverage beside it, a 95 percent BCa cluster interval. Descriptive."""
    resamples = resamples or beta_read.RESAMPLES
    spec = beta_read.READINGS[reading]
    benchmark, setting = spec["benchmark"], spec["setting"]
    entry = {"reading": reading, "set_name": spec["set_name"], "benchmark": benchmark, "class_setting": setting,
             "record": cloud["record"], "bar": "none: descriptive only"}
    rows = cloud.get("rows")
    if rows is None:
        entry["figure"] = "no score: %s" % (cloud.get("no_score") or "no rows")
        return entry
    _sha, listed = gate_score.set_items(set_file, benchmark)
    if sorted(r["item_id"] for r in rows) != sorted(listed):
        raise ValueError("the cloud rows are not exactly the set file's items")
    not_answered = set(cloud.get("empty") or {}) | {r["item_id"] for r in rows if r["label"] == metrics.ABSTAIN}
    rows = [dict(r, label=metrics.ABSTAIN) if r["item_id"] in not_answered else dict(r) for r in rows]
    cluster = spec["cluster"]
    if reading in (ST_READING,) + SEM_READINGS and _map_of(reading) is not None:
        rows = _remap_rows(rows, reading)
        cluster = "paper" if reading == ST_READING else "article"
    n = len(rows)
    pairs = [(r["label"], r["gold"]) for r in rows]
    _clusters, parts = beta_read.cluster_parts(rows)
    est, lo, hi, undefined = sn.bca(beta_read.statistic(benchmark, setting), parts, alpha=fr.ALPHA, resamples=resamples,
                                    seed=beta_read.BOOTSTRAP_SEED)
    entry.update(items=n, cluster=cluster, clusters=len(parts), not_answered=len(not_answered),
                 coverage=fr._r((n - len(not_answered)) / n),
                 coverage_line="%.1f percent readable" % (100 * (n - len(not_answered)) / n),
                 figure=fr._r(gate_score.measure(benchmark, pairs, setting)),
                 interval={"value": fr._r(est), "interval": [fr._r(lo), fr._r(hi)], "level": fr.LEVEL, "undefined_mass": undefined,
                           "resamples": resamples, "seed": beta_read.BOOTSTRAP_SEED,
                           "method": "BCa cluster bootstrap (score_negotiation.bca), one part a cluster"})
    return entry


def read_cloud(specs, out, *, k=None, log=None, resamples=None, load=None):
    """The cloud arm of each set once: k = 1 logged before any score, the report written once."""
    if k != fr.K:
        raise ValueError("one look per set (k = 1): k is 1, not %r" % (k,))
    if not specs:
        raise ValueError("no set given")
    beta_read._settled()
    check_pins()
    out = Path(out)
    if out.exists():
        raise ValueError("the report file exists: a reading is written once")
    seen, lines, declared = set(), [], []
    for spec in specs:
        reading = spec.get("reading")
        if reading not in NEW_READINGS or reading not in beta_read.READINGS:
            raise ValueError("the reading is np_cd or np_st, or np_sem or al1_sem, or np_cd_first20, np_cd_first40 or np_cd_n41_14")
        if reading in seen:
            raise ValueError("a reading is given once")
        seen.add(reading)
        r = beta_read.READINGS[reading]
        d = gate_score.declared_set(spec["set_file"], r["benchmark"], r["set_name"])
        declared.append(d)
        lines.append("%s newpools_read cloud k=1 reading=%s set=%s set_sha256=%s logged before any score" % (
            time.strftime("%Y-%m-%dT%H:%M:%S%z"), reading, r["set_name"], d["set_sha256"]))
    log = Path(log) if log else out.with_name(out.name + ".k1.log")
    with open(log, "a", encoding="utf-8") as stream:
        for line in lines:
            stream.write(line + "\n")
        stream.flush()
    for line in lines:
        print(line)
    sets = []
    for spec in specs:
        r = beta_read.READINGS[spec["reading"]]
        by_key = beta_read.keys_by_document(spec["keys"])
        cloud = (load or beta_read.cloud_arm)(r["benchmark"], spec["prompts"], {g: Path(p) for g, p in spec["runs"].items()},
                                              by_key, spec["set_file"], r["setting"])
        sets.append(cloud_entry(spec["reading"], spec["set_file"], cloud, resamples))
    sem = [sp["reading"] for sp in specs if sp["reading"] in SEM_READINGS]
    notes = {"article_note": "; ".join(article_note(r) for r in sem)} if sem else {}
    report = {"schema": SCHEMA, "arm": "cloud (descriptive, never a bar)", "rule": "NEWPOOLS_PREREG section 10",
              "k_log": lines, "log_file": str(log), "cluster_note": cluster_note(),
              "measure": "full coverage: ABSTAIN and empty count wrong; coverage beside",
              "sets": sets, "declared_sets": declared, **notes,
              "modules": {"benchmark/baselines/newpools_read.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                          **{"benchmark/baselines/" + n: h for n, h in PINNED.items()}}}
    with open(out, "x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report


def cloud_summary_lines(report):
    lines = [report["cluster_note"]]
    if report.get("article_note"):
        lines.append(report["article_note"])
    for s in report["sets"]:
        rec = s["record"]
        group = rec.get("group")
        if isinstance(s["figure"], str):
            lines.append("cloud %s (%s): %s" % (s["reading"], s["set_name"], s["figure"]))
            continue
        iv = s["interval"]
        lines.append("cloud %s (%s, %d items in %d %ss), group %s: %.4f, coverage %s, %d percent interval %s (descriptive, no bar)" % (
            s["reading"], s["set_name"], s["items"], s["clusters"], s["cluster"], group, s["figure"], s["coverage_line"],
            round(100 * iv["level"]), iv["interval"]))
        if rec.get("one_group"):
            lines.append("  " + rec["one_group"])
    return lines


# ---------------------------------------------------------------------------
# command line


def _strip_option(argv, name):
    """(argv without `name VALUE`, the value or None)."""
    argv = list(argv)
    if name in argv:
        i = argv.index(name)
        if i + 1 >= len(argv):
            raise ValueError("%s needs a value" % name)
        value = argv[i + 1]
        del argv[i:i + 2]
        return argv, value
    return argv, None


def _plan_readings(rest):
    """The readings a --plan file names (an unreadable plan names none: fallback_read and quote_read refuse it)."""
    if "--plan" not in rest or rest.index("--plan") + 1 >= len(rest):
        return set()
    try:
        plan = json.loads(Path(rest[rest.index("--plan") + 1]).read_text(encoding="utf-8"))
        return {str(x.get("reading")) for x in plan["sets"]}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return set()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        argv, paper_map = _strip_option(argv, "--paper-map")
        argv, article_map = _strip_option(argv, "--article-map")
        if not argv or argv[0] not in ("fallback", "quote", "cloud"):
            raise ValueError("the first word is fallback, quote or cloud")
        tool, rest = argv[0], argv[1:]
        register()
        if paper_map:
            install_paper_map(paper_map)
        if article_map:
            install_article_map(article_map)
        named = _plan_readings(rest)
        if "np_st" in rest or ("--plan" in rest and not (named and named <= set(SEM_READINGS))):
            print("newpools_read: " + cluster_note())
        for sem in SEM_READINGS:
            if sem in rest or sem in named:
                print("newpools_read: " + article_note(sem))
        print("newpools_read: pinned %s" % ", ".join("%s %s" % (n, h[:8]) for n, h in PINNED.items()))
        if tool == "fallback":
            return fr.main(rest)
        if tool == "quote":
            return qr.main(rest)
        rest, k = _strip_option(rest, "--k")
        rest, out = _strip_option(rest, "--out")
        rest, log = _strip_option(rest, "--log")
        if out is None or k is None:
            raise ValueError("give --k and --out")
        report = read_cloud(_cloud_specs_from_argv(rest), out, k=int(k), log=log)
    except SystemExit:
        raise
    except Exception as exc:
        print("newpools_read stopped: %s" % beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    for line in cloud_summary_lines(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
