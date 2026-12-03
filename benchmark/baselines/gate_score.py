"""The D-S92 gate's figures in each paper's metric (D-S99, D-376, D-380, GATE_SET.md section 7).

Pure functions over scored rows `{item_id, cluster, label, gold}` per arm (the system, B1, the cloud
reference), labels and gold in the adapter's own label space, as the scorer gives them. `cluster` is
the bootstrap's unit: the document for ContraDoc, the table for SciTab (a cluster bootstrap, D-S102
item 14). Every figure carries its item count and a 95 percent interval; a difference is resampled
paired, the same clusters for both arms.

  bar (a): the system at least 10 points above B1, and the interval of the difference above zero;
  bar (b): the system at most 10 points below the cloud reference (D-842, Seckin 20 November 2026;
           5 points until 20 November 2026), read on the point difference with its interval beside it
           (this set cannot prove non-inferiority, GATE_SET.md section 5).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "benchmark" / "adapters") not in sys.path:
    sys.path.insert(0, str(ROOT / "benchmark" / "adapters"))

from common import metrics  # noqa: E402

BAR_ABOVE_B1 = 0.10
BAR_BELOW_CLOUD = 0.10   # D-842 (Seckin, 20 November 2026); 0.05 (5 points) until 20 November 2026
CONFIDENCE = 0.95        # a quick-subset read, steering only
FAMILY_ALPHA = 0.05      # the k-th claim read is judged at FAMILY_ALPHA / 2^k (D-403, D-373, D-330)
BOOTSTRAP_DRAWS = 2000
SEED = 20261109


def _adapter(benchmark):
    if benchmark == "contradoc":
        from contradoc import adapter
    elif benchmark == "scitab":
        from scitab import adapter
    else:
        raise ValueError("the gate scores contradoc and scitab, not %r" % benchmark)
    return adapter


def measure(benchmark, pairs, setting=None) -> float:
    """The paper's primary metric on (label, gold) pairs: ContraDoc binary judgment accuracy with
    ABSTAIN wrong; SciTab macro-F1 in the declared class setting (required, never read off the gold)."""
    adapter = _adapter(benchmark)
    if benchmark == "contradoc":
        if setting is not None:
            raise ValueError("ContraDoc declares no class setting")
        return metrics.accuracy(pairs)["accuracy"]
    return adapter.headline(pairs, setting=setting)["macro_f1"]


def _check(arms):
    names = sorted(arms)
    keys = {n: sorted(r["item_id"] for r in arms[n]) for n in names}
    first = keys[names[0]]
    for n in names:
        if len(set(keys[n])) != len(keys[n]):
            raise ValueError("arm %s scores an item twice" % n)
        if keys[n] != first:
            raise ValueError("arm %s does not score the same items as arm %s" % (n, names[0]))
    golds = {r["item_id"]: (r["gold"], r["cluster"]) for r in arms[names[0]]}
    for n in names:
        for r in arms[n]:
            if golds[r["item_id"]] != (r["gold"], r["cluster"]):
                raise ValueError("arm %s gives item %s another gold or cluster" % (n, r["item_id"]))


def level(claim_read=None) -> float:
    """The interval's level: 95 percent on a quick-subset read; 1 - .05 / 2^k on the k-th claim read."""
    if claim_read is None:
        return CONFIDENCE
    if not (isinstance(claim_read, int) and not isinstance(claim_read, bool) and claim_read >= 1):
        raise ValueError("a claim read is numbered from 1 (its opening in HELDOUT_OPENINGS.md)")
    return 1 - FAMILY_ALPHA / 2 ** claim_read


LOOP_REF = "refs/heads/loop/2026-10-27"
DECISIONS = "docs/loop/DECISIONS.md"
QUICK_EVIDENCE_MARK = "**Quick-subset evidence.**"   # D-422: the declared marker line of a decision
TAIL_DRAWS = 20                                      # bootstrap draws in each tail at least


OPENINGS = "docs/loop/HELDOUT_OPENINGS.md"
# The frozen gate set's two digests, pinned here when GATE_SET.md section 10 is committed: the SHA-256 of
# `claim_set_ids.json` and of `quick_set_ids.json`, two separate files `gate_set.py freeze` writes (never
# the ids files of the draw, which hold both sets). Until then no gate read is possible: `figures`
# refuses any other set. Only `figures`' output may be recorded as a gate figure.
CLAIM_SET_SHA256 = "b0a942ad5dd3ba9a544beb4296056d030b73a8e8a18dd0e98e39ecee66d2357e"   # D-543
QUICK_SET_SHA256 = "0127b0809d762fcd4d33602e54cb4ef39a9e727442fcccbdf541104e3283a1f1"   # D-543


def _loop_text(path) -> str:
    """A file as the loop branch holds it, by git; refused when git cannot say."""
    shown = subprocess.run(["git", "-C", str(ROOT), "show", "%s:%s" % (LOOP_REF, path)], capture_output=True, text=True,
                           encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if shown.returncode != 0:
        raise ValueError("git cannot read %s on the loop branch: no gate read" % path)
    return shown.stdout


def decision_names_quick_evidence(decision) -> bool:
    """Whether `decision` (D-NNN) is on the loop branch's DECISIONS.md and its entry carries the
    declared marker line naming the quick-subset evidence that motivated the change (D-422)."""
    if not re.fullmatch(r"D-\d+", str(decision or "")):
        return False
    text = _loop_text(DECISIONS)
    entry = re.search(r"^## %s\.(.*?)(?=^## D-\d+\.|\Z)" % re.escape(decision), text, re.M | re.S)
    return bool(entry) and any(line.strip().lstrip("- ").startswith(QUICK_EVIDENCE_MARK) for line in entry.group(1).splitlines())


def draws_for(confidence, draws=None) -> int:
    """At least TAIL_DRAWS draws in each tail at this level (audit item 14)."""
    base = BOOTSTRAP_DRAWS if draws is None else draws
    return max(base, math.ceil(TAIL_DRAWS / ((1 - confidence) / 2)))


def _interval(values, confidence=CONFIDENCE):
    values = sorted(values)
    lo = values[int((1 - confidence) / 2 * len(values))]
    hi = values[min(len(values) - 1, int((1 + confidence) / 2 * len(values)))]
    return [round(lo, 6), round(hi, 6)]


CLAIM_PART = "gate-claim-set"   # the Part column of the claim set's opening rows in HELDOUT_OPENINGS.md


def claim_read_number(set_sha256) -> int:
    """The read's number (D-444): the rows of HELDOUT_OPENINGS.md's table on the loop branch whose Part
    column is exactly CLAIM_PART and whose cells carry the claim set's digest written in full, as its own
    64-hex token, the current read's own opening included (committed before the read, D-330). A freeze
    line, a steering row (another Part) and a row giving the digest as a prefix are not counted; the rows
    must be numbered 1, 2, ... in their k column, in order."""
    count, wanted = 0, set_sha256.lower()
    for line in _loop_text(OPENINGS).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.lstrip().startswith("|") else []
        if len(cells) < 2 or cells[0] != CLAIM_PART:
            continue
        tokens = re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", " ".join(cells[2:]).lower())
        if not tokens:
            raise ValueError("a %s row gives no full digest: no claim read" % CLAIM_PART)
        if wanted not in tokens:
            continue
        count += 1
        if cells[1] != str(count):
            raise ValueError("the claim set's opening rows are not numbered in order: row %d says k %s" % (count, cells[1]))
    return count


def set_items(set_file, benchmark):
    """(digest, {item id: document id}) of a frozen set file for one benchmark, its opaque ids."""
    raw = Path(set_file).read_bytes()
    value = json.loads(raw.decode("utf-8"))
    if benchmark == "contradoc":
        items = {r["item_id"]: r["document_id"] for r in value.get("contradoc") or []}
    else:
        items = {i: r["document_id"] for r in value.get("scitab") or [] for i in r["item_ids"]}
    return hashlib.sha256(raw).hexdigest(), items


# D-1110, D-1111, D-1112: the declared validation sets the cloud reference may also run and be read on
# (BETA_PREREG.md sections 10 and 11), beside the frozen claim set, which stays the default. Each is
# pinned by the digests of its id lists, read from this file at call time, never typed in code; the
# closed sets it names are refused by name and by file digest, as are the frozen claim set and quick
# subset in this mode. `figures` never takes a declared set: it is not a gate read.
CLOUD_SETS_PATH = ROOT / "config" / "cloud_reference_sets.json"
CLOUD_SETS_SCHEMA = "shimmer-cloud-reference-sets-v1"
SET_PIN_OVER = ("document_ids", "item_ids")
SET_PIN_FORMS = ("joined", "lines")   # sorted ids joined by LF, no trailing LF; or one a line, trailing LF
_HEX64 = re.compile(r"[0-9a-f]{64}")


def id_list_digest(ids, form) -> str:
    """SHA-256 of an id list in one of the two declared forms (BETA_PREREG section 10)."""
    ordered = sorted(ids)
    if form == "joined":
        text = "\n".join(ordered)
    elif form == "lines":
        text = "".join(i + "\n" for i in ordered)
    else:
        raise ValueError("an id list digest is joined or lines, not %r" % form)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def cloud_sets(path=None) -> dict:
    """The declared sets, validated: {"closed": {name: file digest}, "sets": {name: entry}}. Refused
    whole on any malformed entry or a declared set named as a closed one. A pin is an id list digest, so
    it is never compared with a closed set's whole-file digest: what a declared set may not share with
    the frozen claim set and the quick subset is checked by their ids (declared_set, frozen_set_ids)."""
    path = CLOUD_SETS_PATH if path is None else Path(path)
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError("the declared cloud sets cannot be read (%s): no declared set" % type(exc).__name__)
    if not isinstance(value, dict) or value.get("schema") != CLOUD_SETS_SCHEMA:
        raise ValueError("the declared cloud sets file is not %s" % CLOUD_SETS_SCHEMA)
    closed = {}
    for row in value.get("closed") or []:
        name, digest = (row or {}).get("name"), (row or {}).get("set_sha256")
        if not (isinstance(name, str) and name and isinstance(digest, str) and _HEX64.fullmatch(digest)):
            raise ValueError("a closed set needs a name and its file's SHA-256")
        closed[name] = digest
    if not closed:
        raise ValueError("the declared cloud sets file names no closed set")
    sets = {}
    for row in value.get("sets") or []:
        row = row if isinstance(row, dict) else {}
        name = row.get("name")
        if not isinstance(name, str) or not name or name in sets:
            raise ValueError("a declared set needs a name of its own")
        if name in closed:
            raise ValueError("%s is a closed set and is never declared" % name)
        if row.get("benchmark") not in ("contradoc", "scitab"):
            raise ValueError("declared set %s names no benchmark the cloud reference reads" % name)
        for count in ("documents", "items"):
            if not (isinstance(row.get(count), int) and not isinstance(row.get(count), bool) and row[count] > 0):
                raise ValueError("declared set %s needs its %s count" % (name, count))
        pins = row.get("pins")
        if not isinstance(pins, list) or not pins:
            raise ValueError("declared set %s is pinned by no digest" % name)
        for pin in pins:
            pin = pin if isinstance(pin, dict) else {}
            forms = pin.get("forms")
            if (pin.get("over") not in SET_PIN_OVER or not isinstance(forms, list) or not forms
                    or not set(forms) <= set(SET_PIN_FORMS) or not _HEX64.fullmatch(str(pin.get("sha256")))):
                raise ValueError("declared set %s has a malformed pin" % name)
        sets[name] = row
    return {"closed": closed, "sets": sets}


FROZEN_SET_RELPATHS = {CLAIM_SET_SHA256: "s05/GATE/freeze/claim_set_ids.json",
                       QUICK_SET_SHA256: "s05/GATE/freeze/quick_set_ids.json"}   # under the main checkout's external/


def _frozen_set_paths() -> list:
    """The frozen claim set and quick subset files, each held to its pinned whole-file SHA-256."""
    sys.path.insert(0, str(ROOT / "tools" / "loop")) if str(ROOT / "tools" / "loop") not in sys.path else None
    import shared_paths
    base = shared_paths.external_dir(start=ROOT)
    paths = []
    for digest, rel in FROZEN_SET_RELPATHS.items():
        file = base / rel
        try:
            ok = hashlib.sha256(file.read_bytes()).hexdigest() == digest
        except OSError:
            ok = False
        if not ok:
            raise ValueError("the frozen set file %s cannot be read as pinned: no declared set" % rel)
        paths.append(file)
    return paths


def frozen_set_ids() -> tuple:
    """(item ids, document ids) of the frozen claim set and the quick subset together, both benchmarks,
    read from their frozen files (refused whole when either cannot be read as pinned)."""
    items, docs = set(), set()
    for file in _frozen_set_paths():
        value = json.loads(Path(file).read_bytes().decode("utf-8"))
        for row in value.get("contradoc") or []:
            items.add(row["item_id"])
            docs.add(row["document_id"])
        for row in value.get("scitab") or []:
            items.update(row["item_ids"])
            docs.add(row["document_id"])
    return items, docs


def declared_set(set_file, benchmark, name, path=None) -> dict:
    """The set file as the declared set `name` (cloud_sets), refused (ValueError) unless it is: a set
    declared, not closed, of this benchmark, its file not a closed set or the frozen claim set or quick
    subset, no item of the other benchmark, no id listed twice, its document and item counts the
    declared ones and every pin's id list digest the declared one, and no item id or document id in
    common with the frozen claim set or the quick subset (a re-serialised copy is the same set). Returns {name, set_sha256, benchmark}."""
    config = cloud_sets(path)
    if name in config["closed"]:
        raise ValueError("%s is a closed set: never read" % name)
    entry = config["sets"].get(name)
    if entry is None:
        raise ValueError("%r is not a declared set (%s)" % (name, Path(path or CLOUD_SETS_PATH).name))
    if entry["benchmark"] != benchmark:
        raise ValueError("declared set %s is a %s set, not %s" % (name, entry["benchmark"], benchmark))
    digest, listed = set_items(set_file, benchmark)
    if digest in set(config["closed"].values()) | {CLAIM_SET_SHA256, QUICK_SET_SHA256}:
        raise ValueError("the set file is a closed set: never read as a declared set")
    frozen_items, frozen_docs = frozen_set_ids()
    if set(listed) & frozen_items or set(listed.values()) & frozen_docs:
        raise ValueError("the set file shares items or documents with a closed set (the frozen claim set or the quick "
                         "subset): never read as a declared set")
    raw = json.loads(Path(set_file).read_bytes().decode("utf-8"))
    if raw.get("scitab" if benchmark == "contradoc" else "contradoc"):
        raise ValueError("the set file lists items of another benchmark")
    rows = raw.get(benchmark) or []
    given = len(rows) if benchmark == "contradoc" else sum(len(r["item_ids"]) for r in rows)
    if given != len(listed):
        raise ValueError("the set file lists an item twice")
    if len(listed) != entry["items"] or len(set(listed.values())) != entry["documents"]:
        raise ValueError("the set file holds %d items in %d documents; declared set %s holds %d in %d"
                         % (len(listed), len(set(listed.values())), name, entry["items"], entry["documents"]))
    for pin in entry["pins"]:
        ids = list(listed) if pin["over"] == "item_ids" else sorted(set(listed.values()))
        if not any(id_list_digest(ids, form) == pin["sha256"] for form in pin["forms"]):
            raise ValueError("the set file's %s are not declared set %s's (%s...)" % (pin["over"], name, pin["sha256"][:8]))
    return {"name": name, "set_sha256": digest, "benchmark": benchmark}


def system_arm(benchmark, runs, by_key, set_file) -> list:
    """The system's arm for `figures`: one row {item_id, cluster, label, gold} per item of the runs
    (`runs` {document id: run folder}, `by_key` {document id: its key file}), labelled by the adapter's
    own labeller through the scorer in the mode declared for THIS benchmark (system_test.SCORING,
    D-476: ContraDoc v2_primary, SciTab detection_dev), in the adapter's own label space, each item's
    cluster the document the set file lists it under. The key is read by the scorer alone."""
    import system_test
    spec = _adapter(benchmark).SPEC
    _sha, listed = set_items(set_file, benchmark)
    rows = []
    for row in system_test.system_rows(runs, by_key, benchmark):
        if row["item_id"] not in listed:
            raise ValueError("item %s is not in the set file" % row["item_id"])
        rows.append({"item_id": row["item_id"], "cluster": listed[row["item_id"]],
                     "label": spec.label(row["cls"]), "gold": spec.label(row["gold"])})
    return rows


CLOUD_KINDS = {"steering": "cloud-reference-steering", "paid": "cloud-reference-gate-v1"}


def cloud_arm(benchmark, prompts, run_dir, by_key, set_file, group, *, steering) -> list:
    """The cloud reference's arm for `figures`: one row {item_id, cluster, label, gold} per item of the
    set file, from a pass of B1's own prompts (a `doc-judge-prompts-v1` file of form `b1`) on the
    registry's Anthropic model, one group (`judge_direct` or `judge_reason`) at a time. Read through
    B1's own reply reader (`judge_read.b1_rows`, a reply that ran to its allowance unreadable) and
    labelled through the scorer as a B1 folder, as `cloud_reference.read` labels the reference; the
    key is read by the scorer alone and the rows are returned, never written.

    `steering` True reads a subscription steering check (D-S104 item 1) on the quick subset only: each
    row carries `claim: false`, so `figures` refuses it on the claim set. False reads the paid run
    (`cloud_reference.py run --gate-set`) on the claim set only, and refuses any steering mark."""
    import tempfile
    import claim_guard
    import doc_judge
    import judge_read
    import reply_records
    value = doc_judge.read_file(prompts)
    run_dir = Path(run_dir)
    measurement = json.loads((run_dir / "replay_measurement.json").read_text(encoding="utf-8"))
    records = {r.get("call_id"): r for r in reply_records.records(run_dir / "audit" / "model_replies")}
    marked = claim_guard.is_steering(measurement) or claim_guard.is_steering(list(records.values()))
    set_sha256, listed = set_items(set_file, benchmark)
    if steering:
        if not (marked and measurement.get("kind") == CLOUD_KINDS["steering"]):
            raise ValueError("not a subscription steering check: read it as the paid run")
        if set_sha256 != QUICK_SET_SHA256 or measurement.get("subset_sha256") != set_sha256:
            raise ValueError("a steering check is read on the quick subset it ran on, never the claim set")
    else:
        claim_guard.refuse_claim(measurement if claim_guard.is_steering(measurement) else list(records.values()),
                                 "read as the cloud reference's gate figure")
        if measurement.get("kind") != CLOUD_KINDS["paid"]:
            raise ValueError("not a paid gate run of the cloud reference (cloud_reference.py run --gate-set)")
        declared = measurement.get("gate_set_name")
        if declared is not None:
            # a run on a declared validation set (D-1110): read only on that set, checked again here
            declared_set(set_file, benchmark, declared)
            if measurement.get("gate_set_sha256") != set_sha256:
                raise ValueError("the paid run is read on the declared set it ran on")
        elif set_sha256 != CLAIM_SET_SHA256 or measurement.get("gate_set_sha256") != set_sha256:
            raise ValueError("the paid gate run is read on the claim set it ran on")
    if measurement.get("prompts_sha256") != hashlib.sha256(Path(prompts).read_bytes()).hexdigest():
        raise ValueError("the pass folder is not a pass of these prompts")
    if group not in ("judge_direct", "judge_reason"):
        raise ValueError("a cloud arm is one group: judge_direct or judge_reason")
    by_prompt = {r["prompt_id"]: r for r in measurement.get("rows") or []}
    bare = [r for r in judge_read.b1_rows(value, by_prompt, records) if r["group"] == group and r["benchmark"] == benchmark]
    if sorted(r["item_id"] for r in bare) != sorted(listed):
        raise ValueError("the prompts' %s items in group %s are not the set file's items" % (benchmark, group))
    keys = sorted({str(by_key[d]) for d in set(listed.values())})
    with tempfile.TemporaryDirectory(prefix="shimmer_gate_cloud_") as tmp:
        scored = judge_read.label_rows(bare, keys, tmp, set(), "cloud_%s" % group)
    spec = _adapter(benchmark).SPEC
    rows = [{"item_id": r["item_id"], "cluster": listed[r["item_id"]], "label": spec.label(r["cls"]),
             "gold": spec.label(r["gold"])} for r in scored]
    if sorted(r["item_id"] for r in rows) != sorted(listed):
        raise ValueError("the scorer did not label every item of the set file")
    if steering:
        rows = [dict(r, claim=False) for r in rows]
    return rows


def cloud_reference_arm(benchmark, prompts, run_dir, by_key, set_file, *, steering, setting=None):
    """The cloud reference's arm for `figures` by B1's comparator rule (D-554): both groups read
    (`cloud_arm`), each measured in the paper's metric (`measure`, ABSTAIN wrong; SciTab in the
    declared setting) with its abstentions counted, and the group `choice_read.choose_group` picks
    (the higher measure within D-241's abstain floor, a tie to judge_reason). Returns (rows, record);
    refused when no group is a comparator."""
    import choice_read
    groups, rows = {}, {}
    for group in choice_read.COMPARATORS:
        rows[group] = cloud_arm(benchmark, prompts, run_dir, by_key, set_file, group, steering=steering)
        value = measure(benchmark, [(r["label"], r["gold"]) for r in rows[group]], setting)
        groups[group] = {"items": len(rows[group]), "abstain": sum(1 for r in rows[group] if r["label"] == metrics.ABSTAIN),
                         "accuracy": value, "macro_f1": value}
    chosen = choice_read.choose_group(benchmark, groups)
    if chosen is None:
        raise ValueError("no cloud group is a comparator: each is past D-241's abstain floor")
    record = {"group": chosen, "rule": "B1's comparator rule (D-554, choice_read.choose_group)",
              "groups": {g: {"value": round(v["accuracy"], 6), "abstain": v["abstain"], "items": v["items"]}
                         for g, v in groups.items()}}
    return rows[chosen], record


def figures(benchmark, arms, set_file, setting=None, decision=None, seed=SEED) -> dict:
    """The one way a gate figure is made (audit gap 2): bound to the frozen set FILE, whose digest must
    be one of the two pins, and whose items the arms must score exactly, each under its own document. The
    quick subset is a steering read at 95 percent; the claim set is read at the k-th claim read's level,
    k counted from the committed openings that name it, never supplied; a k above 1 needs a committed
    decision carrying the quick-subset evidence marker (D-422)."""
    set_sha256, listed = set_items(set_file, benchmark) if set_file else (None, {})
    if not set_sha256 or set_sha256 not in {CLAIM_SET_SHA256, QUICK_SET_SHA256} - {None}:
        raise ValueError("not the frozen gate set's claim set or quick subset: no gate read")
    for name, rows in arms.items():
        scored = {r["item_id"]: r["cluster"] for r in rows}
        if scored != listed:
            raise ValueError("arm %s does not score exactly the items of the set file it names" % name)
    import claim_guard
    if set_sha256 != QUICK_SET_SHA256:
        for name, rows in arms.items():
            claim_guard.refuse_claim(rows, "an arm of a claim read (arm %s)" % name)
    if set_sha256 == QUICK_SET_SHA256:
        out = compute(benchmark, arms, setting, seed=seed)
        out.update(read="steering only", set_sha256=set_sha256)
        return out
    k = claim_read_number(set_sha256)
    if k < 1:
        raise ValueError("no opening for this claim read is committed in %s: no claim read" % OPENINGS)
    if k > 1 and not decision_names_quick_evidence(decision):
        raise ValueError("a claim read after the first needs a committed decision naming its quick-subset evidence (D-422)")
    confidence = level(k)
    out = compute(benchmark, arms, setting, draws=draws_for(confidence), seed=seed, confidence=confidence)
    out.update(read="claim read %d" % k, claim_read=k, set_sha256=set_sha256, decision=decision)
    return out


def compute(benchmark, arms, setting=None, draws=BOOTSTRAP_DRAWS, seed=SEED, confidence=CONFIDENCE) -> dict:
    """The computation behind a gate read: each arm's metric with its interval, and the system's
    differences from B1 and from the cloud reference with theirs, by one paired cluster bootstrap.
    `arms` holds `system` and `b1`, and `cloud` when the cloud reference was run. Its output is not a
    gate figure; `figures` is."""
    if "system" not in arms or "b1" not in arms:
        raise ValueError("the gate needs the system and B1 on the same items")
    _check(arms)
    by_cluster = {n: {} for n in arms}
    for n, rows in arms.items():
        for r in rows:
            by_cluster[n].setdefault(r["cluster"], []).append((r["label"], r["gold"]))
    clusters = sorted(by_cluster["system"])
    point = {n: measure(benchmark, [p for c in clusters for p in by_cluster[n][c]], setting) for n in arms}
    rng = random.Random(seed)
    samples = {n: [] for n in arms}
    for _ in range(draws):
        pick = [clusters[rng.randrange(len(clusters))] for _c in clusters]
        for n in arms:
            samples[n].append(measure(benchmark, [p for c in pick for p in by_cluster[n][c]], setting))
    items = len(arms["system"])
    out = {"benchmark": benchmark, "class_setting": setting, "items": items, "clusters": len(clusters),
           "cluster": "document" if benchmark == "contradoc" else "table", "draws": draws, "seed": seed,
           "measure": "binary judgment accuracy, ABSTAIN wrong" if benchmark == "contradoc"
           else "%s macro-F1 (declared, D-380)" % setting,
           "arms": {n: {"value": round(point[n], 6), "interval": _interval(samples[n], confidence), "items": items} for n in sorted(arms)},
           "level": confidence, "read": "computation, not a gate read"}
    diff_b1 = [s - b for s, b in zip(samples["system"], samples["b1"])]
    a_point = point["system"] - point["b1"]
    a_int = _interval(diff_b1, confidence)
    out["above_b1"] = {"value": round(a_point, 6), "interval": a_int, "items": items,
                       "bar_a": round(a_point, 9) >= BAR_ABOVE_B1 and a_int[0] > 0,
                       "gain_called": a_int[0] > 0}
    if "cloud" in arms:
        diff_c = [s - c for s, c in zip(samples["system"], samples["cloud"])]
        b_point = point["system"] - point["cloud"]
        out["against_cloud"] = {"value": round(b_point, 6), "interval": _interval(diff_c, confidence), "items": items,
                                "bar_b": round(b_point, 9) >= -BAR_BELOW_CLOUD,
                                "note": "read on the point difference; this set cannot prove non-inferiority (GATE_SET.md section 5)"}
    else:
        out["against_cloud"] = {"bar_b": None, "note": "the cloud reference was not run on these items"}
    return out
