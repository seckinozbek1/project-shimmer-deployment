"""AGREE and FINAL of the paired reading (D-1377; design sections 6.1 steps 4 to 6, 6.3, 7, 8.1).
Python standard library only. No model, no network. Counts only on stdout and in hand-backs; item ids, item hashes,
pair ids, reasons and answer text stay in the control folder.

    agree  --run-root DIR --handback OUT
        Checks every seat 1 and seat 2 session (6.3), un-blinds through the map, lists the disputed cells and writes
        the third seat's folders (whole pairs, sides balanced per arm pair, 3 or 4 items per session) and settings.
    final  --run-root DIR --handback OUT --counts-out OUT2 [--old-readings F ...] [--reps N] [--bt-reps N]
        Checks every session again (third seat included), settles each disputed cell (majority of three, a three-way
        split is tie and unsettled), writes control\\PAIRED_FINAL.jsonl and the lead-facing PAIRED_COUNTS.json.
    old-convert --verdicts F --map M --reading LABEL --reader 1|2|final --arm-names JSON --out F
        Converts one old single-answer reading (verdict lines with file, item, a to e yes/no/unclear, and its blind
        map) into the normalised rows V6 reads."""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paired_common import (ARMS, CRITERIA, VALUES, Refused, arm_pairs, dump_json, load_json, read_jsonl,  # noqa: E402
                           run_main, sha_file, stream, write_all_exclusive)
import paired_sessions  # noqa: E402
import paired_stats as st  # noqa: E402
from paired_prep import balanced_first, partition, render_pair, render_session, split  # noqa: E402
from paired_common import kit_commit  # noqa: E402

REASON_MAX = 200
DONE_CRIT_RE = re.compile(r"^\s*([a-e])\s*:\s*A\s+(\d+)\s*,\s*B\s+(\d+)\s*,\s*tie\s+(\d+)\s*$", re.I)


class Ctx:
    def __init__(self, run_root):
        self.root = Path(run_root)
        self.control = self.root / "control"
        self.map_bytes = (self.control / "PAIRED_MAP.json").read_bytes()
        self.map = json.loads(self.map_bytes.decode("utf-8"))
        self.build = (self.control / "BUILD_ID.txt").read_text(encoding="utf-8").strip()
        from paired_common import sha_bytes
        if sha_bytes(self.map_bytes)[:16] != self.build:
            raise Refused("the map does not hash to the build id")
        self.pairs = self.map["pairs"]
        self.hash = self.map["item_hash"]
        self.items = self.map["items_used"]


# ---------------------------------------------------------------- hand-back checks (6.3)

def parse_exit(path):
    if not path.is_file():
        raise Refused("an exit record is missing")
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    code, err, hashes = None, None, {}
    lines = text.split("\n")
    k = 0
    while k < len(lines):
        line = lines[k].strip()
        m = re.match(r"^exit\s+(-?\d+)\s*$", line)
        if m:
            code = int(m.group(1))
        m = re.match(r"^is_error\s+(true|false)\s*$", line)
        if m:
            err = m.group(1) == "true"
        m = re.match(r"^SHA256 hash of (.+):$", line)
        if m and k + 1 < len(lines):
            hexs = lines[k + 1].strip().replace(" ", "").lower()
            if re.fullmatch(r"[0-9a-f]{64}", hexs):
                hashes[Path(m.group(1)).name.lower()] = hexs
            k += 1
        k += 1
    return code, err, hashes


def parse_done(path):
    if not path.is_file():
        raise Refused("a DONE.md is missing")
    out = {"crit": {}}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if not s:
            continue
        m = re.match(r"^build\s*:\s*(\S+)$", s, re.I)
        if m:
            out["build"] = m.group(1)
            continue
        m = re.match(r"^pairs judged\s*:\s*(\d+)$", s, re.I)
        if m:
            out["pairs"] = int(m.group(1))
            continue
        m = re.match(r"^lines per verdict file\s*:\s*([\d\s]+)$", s, re.I)
        if m:
            out["lines"] = [int(x) for x in m.group(1).split()]
            continue
        m = DONE_CRIT_RE.match(s)
        if m:
            out["crit"][m.group(1).lower()] = (int(m.group(2)), int(m.group(3)), int(m.group(4)))
            continue
        raise Refused("DONE.md holds a line outside its form")
    if "build" not in out or "pairs" not in out or "lines" not in out or sorted(out["crit"]) != list(CRITERIA):
        raise Refused("DONE.md lacks a required line")
    return out


def read_session(ctx, name, session):
    """{pair id: {criterion: "A"|"B"|"tie"}}, reasons cut; every check of design 6.3."""
    d = ctx.root / "readers" / name
    pairs_md = d / "PAIRS.md"
    if not pairs_md.is_file() or ("build: %s" % ctx.build) not in pairs_md.read_text(encoding="utf-8"):
        raise Refused("a PAIRS.md is missing or of another build")
    item_hashes = [ctx.hash[i] for i in session["items"]]
    want_pairs = set(session["pairs"])
    files = sorted(p.name for p in d.glob("VERDICTS_*.jsonl"))
    if sorted("VERDICTS_%s.jsonl" % h for h in item_hashes) != files:
        raise Refused("the verdict files are not exactly one per item of the session")
    got, cut, counts = {}, 0, {c: Counter() for c in CRITERIA}
    line_counts = []
    for h in item_hashes:
        f = d / ("VERDICTS_%s.jsonl" % h)
        rows = read_jsonl(f)
        line_counts.append(len(rows))
        for row in rows:
            if not isinstance(row, dict) or row.get("build") != ctx.build:
                raise Refused("a verdict line is of another build or not an object")
            pid = row.get("pair")
            if pid not in want_pairs:
                raise Refused("a verdict line names a pair not in the session")
            if row.get("item") != h or ctx.hash[ctx.pairs[pid]["item"]] != h:
                raise Refused("a verdict line names the wrong item")
            if pid in got:
                raise Refused("a pair is judged twice in one session")
            if any(row.get(c) not in VALUES for c in CRITERIA):
                raise Refused("a verdict line holds a value outside A, B, tie")
            for c in CRITERIA:
                why = row.get("why_" + c)
                if isinstance(why, str) and len(why) > REASON_MAX:
                    cut += 1
                counts[c][row[c]] += 1
            got[pid] = {c: row[c] for c in CRITERIA}
    if set(got) != want_pairs:
        raise Refused("a pair of the session is not judged")
    done = parse_done(d / "DONE.md")
    if done["build"] != ctx.build or done["pairs"] != len(got) or done["lines"] != line_counts:
        raise Refused("DONE.md does not match the verdict files")
    for c in CRITERIA:
        if done["crit"][c] != (counts[c]["A"], counts[c]["B"], counts[c]["tie"]):
            raise Refused("DONE.md criterion counts do not match the verdict files")
    code, err, hashes = parse_exit(ctx.control / "exit" / ("%s.txt" % name))
    if code != 0:
        raise Refused("a session exit code is not 0")
    if err is not False:
        raise Refused("a session carries an error flag or none was recorded")
    for p in [pairs_md, d / "DONE.md"] + [d / ("VERDICTS_%s.jsonl" % h) for h in item_hashes]:
        want = hashes.get(p.name.lower())
        if want is None or want != sha_file(p):
            raise Refused("a file differs from its SHA-256 recorded at session end")
    return got, cut


def orient(ctx, session, raw):
    """{pair id: {criterion: X|Y|tie}} from raw A/B/tie and the session's A-side arms."""
    out = {}
    for pid, vs in raw.items():
        p = ctx.pairs[pid]
        a_is_x = session["a_arm"][pid] == p["x"]
        out[pid] = {c: ("tie" if v == "tie" else ("X" if (v == "A") == a_is_x else "Y")) for c, v in vs.items()}
    return out


def seat_verdicts(ctx, sessions, seat, kind):
    merged, cut, raw_all = {}, 0, {}
    for name, s in sorted(sessions.items()):
        if s["seat"] != seat or s["kind"] != kind:
            continue
        raw, c = read_session(ctx, name, s)
        cut += c
        for pid in raw:
            if pid in merged:
                raise Refused("a pair is judged twice by one seat")
        merged.update(orient(ctx, s, raw))
        raw_all.update({pid: (s["a_arm"][pid], raw[pid]) for pid in raw})
    return merged, cut, raw_all


def shown_pids(ctx):
    return sorted(pid for pid, p in ctx.pairs.items() if not p["auto_tie"])


# ---------------------------------------------------------------- agree

def disputes(s1, s2, pids):
    return {pid: [c for c in CRITERIA if s1[pid][c] != s2[pid][c]] for pid in pids
            if any(s1[pid][c] != s2[pid][c] for c in CRITERIA)}


def agree(run_root, handback):
    ctx = Ctx(run_root)
    sessions = ctx.map["sessions"]
    s1, c1, _ = seat_verdicts(ctx, sessions, "S1", "main")
    s2, c2, _ = seat_verdicts(ctx, sessions, "S2", "main")
    pids = shown_pids(ctx)
    if sorted(s1) != pids or sorted(s2) != pids:
        raise Refused("a seat did not judge every shown pair")
    for seat in ("S1", "S2"):
        seat_verdicts(ctx, sessions, seat, "swap")
    disp = disputes(s1, s2, pids)
    seed, salt = ctx.map["master_seed"], ctx.map["salt"]
    rendered = load_json(ctx.control / "RENDERED.json")
    cfg = load_json(ctx.control / "CONFIG.json")
    # sides balanced per arm pair (design 6.1 step 4); every stream salted (review HIGH 1)
    rs = stream(seed, "third", salt)
    a_arm = {}
    for (x, y) in arm_pairs():
        mine = sorted(pid for pid in disp if (ctx.pairs[pid]["x"], ctx.pairs[pid]["y"]) == (x, y))
        firsts = balanced_first(rs, mine)
        for pid in mine:
            a_arm[pid] = x if pid in firsts else y
    items = sorted({ctx.pairs[pid]["item"] for pid in disp})
    ri = stream(seed, "third:items", salt)
    ri.shuffle(items)
    by_item = {i: sorted(pid for pid in disp if ctx.pairs[pid]["item"] == i) for i in items}
    for i in items:
        stream(seed, "third:pairs:" + ctx.hash[i], salt).shuffle(by_item[i])
    chars = [len(rendered["contexts"][ctx.hash[i]]) + sum(ctx.pairs[p]["len_x"] + ctx.pairs[p]["len_y"] + 120
                                                          for p in by_item[i]) for i in items]
    scfg = cfg.get("session") or {}
    chunks = split(items, partition(chars, int(scfg.get("max_session_chars", 480000))))
    third = {}
    for k, its in enumerate(chunks):
        name = "T_K%02d" % (k + 1)
        third[name] = {"seat": "T", "kind": "third", "items": its,
                       "pairs": [p for i in its for p in by_item[i]], "a_arm": {p: a_arm[p] for i in its
                                                                                for p in by_item[i]}}
    files = {}
    readers = ctx.root / "readers"
    existing = [p for p in readers.iterdir() if p.is_dir()]
    third_dirs = [readers / n for n in third]
    rule = (ctx.control / "RULE.md").read_bytes()
    third_chars = {}
    for name, s in third.items():
        blocks = []
        for i in s["items"]:
            h = ctx.hash[i]
            blocks.append("## Item %s\n\n%s\n" % (h, rendered["contexts"][h]))
            for pid in s["pairs"]:
                p = ctx.pairs[pid]
                if p["item"] != i:
                    continue
                aa = s["a_arm"][pid]
                bb = p["y"] if aa == p["x"] else p["x"]
                blocks.append(render_pair(pid, h, rendered["answers"]["%s|%s" % (aa, h)],
                                          rendered["answers"]["%s|%s" % (bb, h)]))
        text = render_session(name, ctx.build, blocks)
        third_chars[name] = len(text)
        d = readers / name
        files[d / "PAIRS.md"] = text
        files[d / "PAIRED_READING_RULE.md"] = rule
        files[d / ("REQUEST_ROLE_S_PAIRED_%s.md" % name)] = paired_sessions.reader_request(name, d, ctx.build)
        others = [x for x in existing + third_dirs if x != d]
        files[ctx.control / "settings" / ("role_settings_S_reader_%s.json" % name)] = dump_json(
            paired_sessions.reader_settings(d, ctx.root, cfg, others))
    files[ctx.control / "THIRD.json"] = dump_json({"build": ctx.build, "sessions": third,
                                                   "disputes": {p: v for p, v in sorted(disp.items())}})
    commit, clean = kit_commit()
    hb = {"schema": "paired-agree-handback-v1", "build": ctx.build, "kit_commit": commit, "kit_clean": clean,
          "complete": True, "sessions_validated": {n: len(s["pairs"]) for n, s in sorted(sessions.items())},
          "shown_pairs": len(pids), "pairs_with_dispute": len(disp),
          "disputed_cells": {c: sum(1 for v in disp.values() if c in v) for c in CRITERIA},
          "reasons_cut": c1 + c2,
          "third_sessions": {n: {"items": len(s["items"]), "pairs": len(s["pairs"]), "chars": third_chars[n]}
                             for n, s in sorted(third.items())}}
    files[Path(handback)] = dump_json(hb)
    write_all_exclusive(files)
    return hb


# ---------------------------------------------------------------- final

def keyed(ctx, by_pid, crit):
    return {(ctx.pairs[pid]["item"], ctx.pairs[pid]["x"], ctx.pairs[pid]["y"]): v[crit] for pid, v in by_pid.items()}


def with_auto(ctx, by_pid):
    out = dict(by_pid)
    for pid, p in ctx.pairs.items():
        if p["auto_tie"]:
            out[pid] = {c: "tie" for c in CRITERIA}
    return out




def final(run_root, handback, counts_out, old_files=(), reps=10000, bt_reps=2000, seckin_dir=None):
    ctx = Ctx(run_root)
    sessions = dict(ctx.map["sessions"])
    s1, cut1, raw1 = seat_verdicts(ctx, sessions, "S1", "main")
    s2, cut2, raw2 = seat_verdicts(ctx, sessions, "S2", "main")
    sw1, cut_sw1, _ = seat_verdicts(ctx, sessions, "S1", "swap")
    sw2, cut_sw2, _ = seat_verdicts(ctx, sessions, "S2", "swap")
    cut_third = 0
    pids = shown_pids(ctx)
    if sorted(s1) != pids or sorted(s2) != pids:
        raise Refused("a seat did not judge every shown pair")
    disp = disputes(s1, s2, pids)
    third_path = ctx.control / "THIRD.json"
    t = {}
    if disp:
        if not third_path.is_file():
            raise Refused("disputes exist but the third seat was not built")
        th = load_json(third_path)
        if th["build"] != ctx.build or th["disputes"] != {p: v for p, v in sorted(disp.items())}:
            raise Refused("the third seat's record does not match the disputes")
        for name, s in sorted(th["sessions"].items()):
            raw, cut = read_session(ctx, name, s)
            cut_third += cut
            t.update(orient(ctx, s, raw))
        if sorted(t) != sorted(disp):
            raise Refused("the third seat did not judge every disputed pair")
    fin, settled = {}, {}
    unsettled = Counter()
    for pid in pids:
        fin[pid], settled[pid] = {}, {}
        for c in CRITERIA:
            a, b = s1[pid][c], s2[pid][c]
            if a == b:
                fin[pid][c], settled[pid][c] = a, "agree"
            else:
                v = t[pid][c]
                if v in (a, b):
                    fin[pid][c], settled[pid][c] = v, "third"
                else:
                    fin[pid][c], settled[pid][c] = "tie", "unsettled"
                    unsettled[c] += 1
    fin_all = with_auto(ctx, fin)
    rows = []
    for pid in sorted(ctx.pairs):
        p = ctx.pairs[pid]
        rows.append(json.dumps({"pair": pid, "item": ctx.hash[p["item"]], "x": p["x"], "y": p["y"],
                                "auto_tie": p["auto_tie"], "seat1": s1.get(pid), "seat2": s2.get(pid),
                                "third": t.get(pid), "final": fin_all[pid],
                                "settled_by": settled.get(pid, {c: "auto_tie" for c in CRITERIA})},
                               sort_keys=True))
    items = ctx.items
    seed, salt = ctx.map["master_seed"], ctx.map["salt"]
    s1_all, s2_all = with_auto(ctx, s1), with_auto(ctx, s2)
    old = load_old(old_files)
    per = {}
    for c in CRITERIA:
        F, A1, A2 = keyed(ctx, fin_all, c), keyed(ctx, s1_all, c), keyed(ctx, s2_all, c)
        a_list = [s1[p][c] for p in pids]
        b_list = [s2[p][c] for p in pids]
        tie_share = sum(1 for p in pids if fin[p][c] == "tie") / len(pids) if pids else None
        rng = stream(seed, "bootstrap:" + c, salt)
        n_it = len(items)
        samples = [[rng.randrange(n_it) for _ in range(n_it)] for _ in range(reps)]
        noncloud = [a for a in ARMS if a != "cloud"]

        def boot(per_item):
            vals = sorted(sum(per_item[k] for k in s) / n_it for s in samples)
            return pct(vals)

        pairs_out = {}
        for (x, y) in arm_pairs():
            rate = st.win_rate(F, items, x, y)
            per_item = [st.pair_scores(F, [i], x, y)[0] for i in items]
            lo, hi = boot(per_item)
            mine = [p for p in pids if (ctx.pairs[p]["x"], ctx.pairs[p]["y"]) == (x, y)]
            restricted = {k: v for k, v in F.items() if (k[1], k[2]) == (x, y) and ratio_ok(ctx, k)}
            pairs_out["%s|%s" % (x, y)] = {
                "wtl": st.wtl(F, items, x, y), "rate": [rate, lo, hi],
                "seat1": st.win_rate(A1, items, x, y), "seat2": st.win_rate(A2, items, x, y),
                "agreement": st.agreement([s1[p][c] for p in mine], [s2[p][c] for p in mine]),
                "rate_within_1_5_length": st.win_rate(restricted, items, x, y),
                "degenerate": lo is None or lo == hi or rate in (0.0, 1.0),
                "same_family": "cloud" in (x, y),
                "label": "same-family reader, may favour the cloud" if "cloud" in (x, y) else ""}
        mva, mvn = {}, {}
        for a in ARMS:
            per_item = st.arm_item_scores(F, items, a, ARMS)
            mva[a] = ([st.mean_vs(F, items, a, ARMS)] + list(boot([per_item[i] for i in items]))
                      + [st.mean_vs(A1, items, a, ARMS), st.mean_vs(A2, items, a, ARMS)])
            if a != "cloud":
                per_item = st.arm_item_scores(F, items, a, noncloud)
                mvn[a] = [st.mean_vs(F, items, a, noncloud)] + list(boot([per_item[i] for i in items]))
        bt_main = st.davidson(F, items)
        bt = {"converged": bt_main[2], "prior": st.BT_PRIOR, "tol": st.BT_TOL, "cap": st.BT_CAP}
        if bt_main[2]:
            draws, not_conv = {a: [] for a in ARMS}, 0
            for s in samples[:bt_reps]:
                v, its = st.resampled(F, [items[k] for k in s])
                r = st.davidson(v, its)
                if not r[2]:
                    not_conv += 1
                    continue
                for a in ARMS:
                    draws[a].append(r[0][a])
            for a in ARMS:
                bt[a] = [bt_main[0][a]] + list(pct(sorted(draws[a])))
            bt["resamples_not_converged"] = not_conv
        v1 = st.drift(A1, A2, items, ARMS)
        v1p = max(abs(st.win_rate(A1, items, x, y) - st.win_rate(A2, items, x, y)) for (x, y) in arm_pairs())
        v2 = {"seat1": st.v2_change({p: s1[p][c] for p in sw1}, {p: sw1[p][c] for p in sw1}),
              "seat2": st.v2_change({p: s2[p][c] for p in sw2}, {p: sw2[p][c] for p in sw2})}
        v3 = {"seat1": v3_share(ctx, raw1, c, items, seed, reps, salt),
              "seat2": v3_share(ctx, raw2, c, items, seed, reps, salt)}
        per[c] = {"kappa": st.kappa(a_list, b_list), "agreement": st.agreement(a_list, b_list),
                  "tie_share_final": tie_share, "disputed": sum(1 for v in disp.values() if c in v),
                  "unsettled": unsettled[c], "V1": v1, "V1_pairs": v1p, "V2": v2, "V3": v3,
                  "V4": v4_longer(ctx, fin, c),
                  "V5": {"seat1": st.v5_circular(A1, items), "seat2": st.v5_circular(A2, items),
                         "final": st.v5_circular(F, items), "random_share": 0.25},
                  "V6": v6(old, c), "pairs": pairs_out, "mean_vs_all": mva, "mean_vs_noncloud": mvn, "bt": bt}
        if not bt_main[2]:
            per[c]["bt"]["note"] = "not converged: Bradley-Terry figures withheld"
        if bt_main[2]:
            v5f = per[c]["V5"]["final"]
            if v5f[1] and v5f[0] / v5f[1] > 0.25:
                per[c]["bt"]["note"] = "circular verdicts above chance: the ordering is not to be relied on"
    lines = st.method_lines(per["e"]["V1"], per["e"]["tie_share_final"], per["e"]["kappa"])
    counts = {"schema": "paired-counts-v2", "label": "paired reading D-1377, development, beside",
              "build": ctx.build, "readers": "two blind Opus high seats, third Opus high seat on disputes",
              "items_used": len(items), "items_dropped_by_scrub": len(ctx.map["items_dropped_by_scrub"]),
              "pairs": len(ctx.pairs), "auto_tie": len(ctx.pairs) - len(pids), "complete": True,
              "no_text_answers": {a: sum(1 for k, v in ctx.map["kinds"].items() if k.startswith(a + "|")
                                         and v == "none") for a in ARMS},
              "unparsed_answers": {a: sum(1 for k, v in ctx.map["kinds"].items() if k.startswith(a + "|")
                                          and v == "unparsed") for a in ARMS},
              "scrub_replaced_answers": ctx.map["scrub_replaced_answers"],
              "sources_sha256": ctx.map["sources_sha256"], "item_set_sha256": ctx.map["item_set_sha256"],
              "rule_sha256": ctx.map["rule_sha256"], "master_seed_from": "rule_sha256, salted per stream",
              "reasons_cut": cut1 + cut2 + cut_sw1 + cut_sw2 + cut_third,
              "bootstrap_resamples": reps, "bt_resamples": min(bt_reps, reps),
              "lines": lines, "lines_sentence": "The paired reading " + st.lines_sentence(lines) + ".",
              "fixed_sentences": FIXED_SENTENCES, "per_criterion": per}
    commit, clean = kit_commit()
    counts["kit_commit"], counts["kit_clean"] = commit, clean
    hb = {"schema": "paired-final-handback-v1", "build": ctx.build, "kit_commit": commit, "kit_clean": clean,
          "complete": True, "pairs": len(ctx.pairs), "unsettled": dict(unsettled), "lines": lines}
    cfg = load_json(ctx.control / "CONFIG.json")
    seckin = Path(seckin_dir or cfg.get("seckin_dir") or Path(cfg["roles_root"]) / "_seckin")
    write_all_exclusive({ctx.control / "PAIRED_FINAL.jsonl": "\n".join(rows) + "\n",
                         Path(counts_out): json.dumps(counts, indent=1, sort_keys=True) + "\n",
                         Path(handback): dump_json(hb),
                         ctx.control / "REQUEST_ROLE_S_PAIRED_EXAMPLES.md":
                             paired_sessions.examples_request(ctx.root, seckin)})
    return hb, counts


FIXED_SENTENCES = [
    "This reading is relative: it says which of two answers is better, not how many answers are reasonable.",
    "It is not the rule 30 share judged reasonable, which stays as read.",
    "It cannot turn a failed pass line into a pass, and it changes no registered measure or old reading figure.",
    "The arms ran under different prompts; the readers judged every answer against the same item.",
    "A reply that did not parse is shown to the readers as one fixed line, because the stored answers keep no raw "
    "text for it; the count of such replies per arm is printed beside.",
]


def pct(vals):
    if not vals:
        return None, None
    lo = vals[int((len(vals) - 1) * 0.025)]
    hi = vals[-1 - int((len(vals) - 1) * 0.025)]
    return lo, hi


def ratio_ok(ctx, key):
    i, x, y = key
    for p in ctx.pairs.values():
        if (p["item"], p["x"], p["y"]) == (i, x, y):
            a, b = max(p["len_x"], 1), max(p["len_y"], 1)
            return max(a, b) / min(a, b) < 1.5
    return False


def v3_share(ctx, raw, c, items, seed, reps, salt):
    """Share of non-tie raw verdicts that picked Answer A, with an item-cluster interval."""
    per_item = {i: [0, 0] for i in items}
    for pid, (_a, vs) in raw.items():
        v = vs[c]
        if v == "tie":
            continue
        i = ctx.pairs[pid]["item"]
        per_item[i][0] += v == "A"
        per_item[i][1] += 1
    tot = sum(v[1] for v in per_item.values())
    share = sum(v[0] for v in per_item.values()) / tot if tot else None
    rng = stream(seed, "bootstrap:v3:" + c, salt)
    vals = []
    for _ in range(min(reps, 2000)):
        s = [items[rng.randrange(len(items))] for _ in items]
        n = sum(per_item[i][1] for i in s)
        if n:
            vals.append(sum(per_item[i][0] for i in s) / n)
    vals.sort()
    lo, hi = pct(vals)
    return [share, lo, hi]


def v4_longer(ctx, fin, c):
    picked = n = 0
    for pid, vs in fin.items():
        p = ctx.pairs[pid]
        v = vs[c]
        lx, ly = max(p["len_x"], 1), max(p["len_y"], 1)
        if v == "tie" or max(lx, ly) / min(lx, ly) < 1.5:
            continue
        n += 1
        longer = "X" if lx > ly else "Y"
        picked += v == longer
    return picked / n if n else None


# ---------------------------------------------------------------- V6 (old readings)

def load_old(files):
    """Rows of the named old-reading files; "missing" or "unreadable" when a named file is so (review LOW 13);
    None when no file is named."""
    rows = []
    for f in files or ():
        p = Path(f)
        if not p.is_file():
            return "missing"
        try:
            rows += read_jsonl(p)
        except Refused:
            return "unreadable"
    return rows or None


def old_pairwise(rows, crit):
    """{(item, x, y): X|Y|tie} from yes/no rows of one reading and reader; unclear counts as no."""
    yes = {(r["item"], r["arm"]): r.get(crit) == "yes" for r in rows}
    arms = sorted({r["arm"] for r in rows}, key=ARMS.index)
    items = sorted({r["item"] for r in rows})
    out = {}
    for i in items:
        for a in range(len(arms)):
            for b in range(a + 1, len(arms)):
                x, y = arms[a], arms[b]
                if (i, x) not in yes or (i, y) not in yes:
                    continue
                u, v = yes[(i, x)], yes[(i, y)]
                out[(i, x, y)] = "tie" if u == v else ("X" if u else "Y")
    return out, arms, items


def v6(rows, crit):
    if rows is None or isinstance(rows, str):
        why = "not available" if rows is None else "not available (a named old file is %s)" % rows
        return {"within_pass": why, "between_readings": why}
    groups = {}
    for r in rows:
        if r.get("arm") in ARMS:
            groups.setdefault((r["reading"], str(r["reader"])), []).append(r)
    within, between = [], []
    readings = sorted({k[0] for k in groups})
    for rd in readings:
        if (rd, "1") in groups and (rd, "2") in groups:
            v1, arms1, it1 = old_pairwise(groups[(rd, "1")], crit)
            v2, arms2, it2 = old_pairwise(groups[(rd, "2")], crit)
            arms = [a for a in arms1 if a in arms2]
            its = [i for i in it1 if i in it2]
            if len(arms) >= 2 and its:
                within.append(st.drift(v1, v2, its, arms))
    best = {rd: groups.get((rd, "final")) or groups.get((rd, "1")) for rd in readings}
    for a_i in range(len(readings)):
        for b_i in range(a_i + 1, len(readings)):
            ra, rb = best[readings[a_i]], best[readings[b_i]]
            if not ra or not rb:
                continue
            va, arms_a, it_a = old_pairwise(ra, crit)
            vb, arms_b, it_b = old_pairwise(rb, crit)
            arms = [a for a in arms_a if a in arms_b]
            its = [i for i in it_a if i in it_b]
            if len(arms) >= 2 and its:
                between.append(st.drift(va, vb, its, arms))
    w = [x for x in within if x is not None]
    b = [x for x in between if x is not None]
    return {"within_pass": {"label": "like-for-like comparison for line 1", "max": max(w), "comparisons": len(w)}
            if w else "not available",
            "between_readings": {"label": "what failed before", "max": max(b), "comparisons": len(b)}
            if b else "not available"}


def old_convert(verdicts, map_path, reading, reader, arm_names, out):
    names = json.loads(arm_names)
    mp = load_json(map_path).get("map") or {}
    rows = []
    for v in read_jsonl(verdicts):
        lab = mp.get(v.get("file"))
        if lab is None or lab.get("arm") not in names:
            raise Refused("an old verdict names a file or arm outside the map or the names")
        item = " ".join(str(v.get("item", "")).split())
        item = item[5:].strip() if item.lower().startswith("item ") else item
        rows.append(json.dumps({"reading": reading, "reader": reader, "arm": names[lab["arm"]], "item": item,
                                **{c: v.get(c) for c in CRITERIA}}, sort_keys=True))
    write_all_exclusive({out: "\n".join(rows) + "\n"})
    return len(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("agree")
    g.add_argument("--run-root", required=True)
    g.add_argument("--handback", required=True)
    f = sub.add_parser("final")
    f.add_argument("--run-root", required=True)
    f.add_argument("--handback", required=True)
    f.add_argument("--counts-out", required=True)
    f.add_argument("--old-readings", nargs="*", default=[])
    f.add_argument("--reps", type=int, default=10000)
    f.add_argument("--bt-reps", type=int, default=2000)
    f.add_argument("--seckin-dir")
    o = sub.add_parser("old-convert")
    for k in ("verdicts", "map", "reading", "reader", "arm-names", "out"):
        o.add_argument("--" + k, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "agree":
        hb = agree(a.run_root, a.handback)
        print("agree written: shown pairs %d, pairs with a dispute %d, third sessions %d"
              % (hb["shown_pairs"], hb["pairs_with_dispute"], len(hb["third_sessions"])))
    elif a.cmd == "final":
        hb, counts = final(a.run_root, a.handback, a.counts_out, a.old_readings, a.reps, a.bt_reps, a.seckin_dir)
        print("final written: pairs %d; %s" % (hb["pairs"], counts["lines_sentence"]))
    else:
        n = old_convert(a.verdicts, a.map, a.reading, a.reader, a.arm_names, a.out)
        print("old rows written %d" % n)
    return 0


if __name__ == "__main__":
    sys.exit(run_main(main))
