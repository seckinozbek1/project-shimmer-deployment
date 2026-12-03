#!/usr/bin/env python3
"""One arm's saved negotiation advice assembled into one coherent document per item (NEG-ADVICE-ASSEMBLE-A; plan
"Coherent advice" section 2, operator G-1341, G-1343). A render only: saved files in, new files out; no model, no
network (socket connects refused in-process), no score, no answer key.

For every item of the chosen set it writes, through scripts/neg_advice_assemble.py:
  <item>.md             the assembled document (strategy or Python's summary, every proposal with its article, the
                        model's stance, Python's give and hold, the model's reasoning or the plain line that it wrote
                        none, links each marked by who supplied it, withdrawn entries apart as not advice);
  <item>_MODEL_ONLY.md  the reader version: only what the model wrote, the same form for every arm, no arm name;
  <item>.docx           the Word view: a counter whose model-written quote passed the quote gate is a tracked change,
                        each checked entry's assembled lines an anchored comment, everything else apart and marked;
  <item>.record.json    the neg-advice-coherent-v1 record the three views are rendered from;
then INDEX.md (per item: files, status, completeness) and, outside the output folder, a counts JSON with counts only
(no item id, no text). Everything is created exclusively: an existing output folder or counts file is refused.

Inputs (the dev36 layout, as nd36_score_v2.py reads it):

    arm             group           pairs (prompts file, answers file), pass folders
    new_shimmer     system_advice   ND36_dNN_prompts.json with ND36_dNN_answers.json, d01 to d09; --pass the dNN
                                    pass folder (replay_measurement.json, audit/model_replies, position_retries)
    new_shimmer_c1  system_advice   the coming rerun's chunk prompts and answers (rationale per entry, a top-level
                                    strategy) with their pass folders
    att3_shimmer    system_advice   NAT3_<c>_prompts.json with A_<c>.json, c in smoke, c3 to c6
    B1              b1              NAT3_<c>_prompts.json with A_<c>.json
    cloud           b1              NAT3_cloud_smoke_prompts.json with C_smoke.json, NAT3_cloud_chunks_prompts.json
                                    with C_chunks.json

The set: P26 as the item ids of attempt 3's local prompts files (--p26-prompts, each held to its digest when
given), or --items-file (one id a line), or --all-items.

Compatibility (counted, never silent): prompts files built at the dev36 tip and at attempt 3 carry no
`advice.proposal_checklist`; neg_advisor at this tip fills that slot while building the quote gate's source text and
stops on the missing key. The slot is not one of neg_advisor.SOURCE_SLOTS, so the gate never reads it: for a config
without the key this tool has neg_advisor.proposal_checklist return "" (any other config untouched) and counts the
items it did that for (checklist_shim.items). --no-checklist-shim turns it off (proof only).

    py -3.12 -I -B -X utf8 neg_advice_assemble_batch.py --arm new_shimmer --pair PROMPTS ANSWERS [--pair ...]
        [--pass PASS_DIR ...] [--expect-prompts-sha256 H1,..] (--p26-prompts F ... [--expect-p26-prompts-sha256 ..]
        [--expect-p26-sha256 HEX] | --items-file F | --all-items) --out OUT_DIR --counts COUNTS.json
        [--output-language en|tr] [--lib LIB]

Exit 0 every item assembled (or refused by the assembler's own rule, a game item); 1 an item failed with an
unexpected error (INDEX.md and the counts are still written); 2 refused before anything was written (a missing or
unreadable input, a digest that does not hold, an answers file of another prompts file, a pass folder of another
prompts file, an item answered twice, a lib module not loaded from the lib folder, an output that exists).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import socket
import sys
import time
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SCHEMA = "neg-advice-assemble-batch-counts-v1"
P26_ITEMS = 26
ARMS = {"new_shimmer": "system_advice", "new_shimmer_c1": "system_advice", "att3_shimmer": "system_advice",
        "B1": "b1", "cloud": "b1"}
# The repo modules the assembly loads, by path under the lib root (the repository itself, or the lib folder the
# placement copies them into).
LIB_FILES = ("scripts/neg_advice_assemble.py", "scripts/neg_advice_docx.py", "scripts/docx_builder.py",
             "scripts/finding_record.py", "scripts/localization.py", "scripts/language_detect.py",
             "scripts/ui/localization_catalog.js", "benchmark/baselines/neg_quote_gate.py",
             "benchmark/baselines/neg_advisor.py", "benchmark/baselines/neg_retrieval.py",
             "benchmark/baselines/neg_position_checks.py")
REPO_MODULES = ("neg_advice_assemble", "neg_advice_docx", "docx_builder", "finding_record", "localization",
                "language_detect", "neg_quote_gate", "neg_advisor", "neg_retrieval", "neg_position_checks")
MODEL_LIBRARIES = ("torch", "transformers", "vllm", "anthropic", "openai")


class Refused(Exception):
    pass


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ids_sha(ids):
    return hashlib.sha256("".join(i + "\n" for i in ids).encode("utf-8")).hexdigest()


def shas(text):
    return [x.strip().lower() for x in (text or "").split(",") if x.strip()]


def read_json(path, what):
    path = Path(path)
    if not path.is_file():
        raise Refused("%s missing: %s" % (what, path))
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Refused("%s not readable JSON: %s (%s)" % (what, path.name, type(e).__name__))


def default_lib():
    return HERE / "lib" if (HERE / "lib").is_dir() else HERE.parent


def load_modules(lib):
    """The assembly modules, each held to have loaded from the lib root; {relative path: SHA-256} of the lib files."""
    lib = Path(lib).resolve()
    missing = [rel for rel in LIB_FILES if not (lib / rel).is_file()]
    if missing:
        raise Refused("lib file missing: %s" % ", ".join(missing))
    for m in REPO_MODULES:
        if m in sys.modules and lib not in Path(sys.modules[m].__file__).resolve().parents:
            raise Refused("module %s already loaded from elsewhere" % m)
    for p in (str(lib / "benchmark" / "baselines"), str(lib / "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import neg_advice_assemble as asm
    import neg_advice_docx  # noqa: F401
    import neg_advisor as na
    import neg_quote_gate  # noqa: F401
    import neg_retrieval  # noqa: F401
    import neg_position_checks  # noqa: F401
    import docx_builder  # noqa: F401
    for m in REPO_MODULES:
        if m not in sys.modules or lib not in Path(sys.modules[m].__file__).resolve().parents:
            raise Refused("module %s did not load from the lib folder" % m)
    return asm, na, {rel: sha_file(lib / rel) for rel in LIB_FILES}


def item_set(a):
    if a.all_items:
        return None, "all"
    if a.items_file:
        path = Path(a.items_file)
        if not path.is_file():
            raise Refused("items file missing: %s" % path)
        ids = sorted({l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()})
        if not ids:
            raise Refused("the items file names no item")
        return ids, "listed"
    if not a.p26_prompts:
        raise Refused("name the set: --p26-prompts, --items-file or --all-items")
    want = shas(a.expect_p26_prompts_sha256)
    if want and len(want) != len(a.p26_prompts):
        raise Refused("name one expected digest per --p26-prompts file")
    ids = set()
    for k, path in enumerate(a.p26_prompts):
        if not Path(path).is_file():
            raise Refused("attempt 3 prompts file missing: %s" % path)
        if want and sha_file(path) != want[k]:
            raise Refused("attempt 3 prompts file not at its digest: %s" % Path(path).name)
        v = read_json(path, "attempt 3 prompts file")
        if sorted({p.get("group") for p in v.get("prompts") or []}) != ["b1", "system_advice"]:
            raise Refused("%s is not an attempt 3 two-group prompts file" % Path(path).name)
        ids |= {p["item_id"] for p in v["prompts"]}
    ids = sorted(ids)
    if len(ids) != P26_ITEMS or (a.expect_p26_sha256 and ids_sha(ids) != a.expect_p26_sha256.lower()):
        raise Refused("the attempt 3 prompts name %d items, not the P26 (count or digest)" % len(ids))
    return ids, "P26"


def arm_inputs(asm, a, group):
    """[(prompts path, answers path, prompts value, answers value, pass value or None)] and {item id: pair index}."""
    want = shas(a.expect_prompts_sha256)
    if want and len(want) != len(a.pair):
        raise Refused("name one expected prompts digest per --pair")
    if a.pass_dir and len(a.pass_dir) != len(a.pair):
        raise Refused("name one --pass folder per --pair, in the same order, or none")
    out, where = [], {}
    for k, (pp, ap) in enumerate(a.pair):
        pv = read_json(pp, "prompts file")
        av = read_json(ap, "answers file")
        digest = sha_file(pp)
        if want and digest != want[k]:
            raise Refused("prompts file not at its expected digest: %s" % Path(pp).name)
        if not isinstance(pv.get("prompts"), list) or not isinstance(pv.get("config"), dict):
            raise Refused("%s is not a prompts file with its config" % Path(pp).name)
        if not isinstance(av.get("rows"), list):
            raise Refused("%s is not an answers file" % Path(ap).name)
        if av.get("prompts_sha256") != digest:
            raise Refused("%s does not answer %s (prompts digest)" % (Path(ap).name, Path(pp).name))
        pass_value = None
        if a.pass_dir:
            folder = Path(a.pass_dir[k])
            if not (folder / "replay_measurement.json").is_file():
                raise Refused("pass folder without replay_measurement.json: %s" % folder)
            try:
                pass_value = asm.read_pass(folder)
            except (OSError, ValueError) as e:
                raise Refused("pass folder not readable: %s (%s)" % (folder, type(e).__name__))
            if pass_value["prompts_sha256"] != digest:
                raise Refused("the pass folder %s is not the pass of %s (prompts digest)" % (folder, Path(pp).name))
        for p in pv["prompts"]:
            if p.get("form") == "advice" and p.get("group") == group:
                if p["item_id"] in where:
                    raise Refused("an item has an advice prompt of this arm in two prompts files")
                where[p["item_id"]] = k
        seen = Counter(r.get("item_id") for r in av["rows"] if r.get("form") == "advice" and r.get("group") == group)
        if any(n > 1 for n in seen.values()):
            raise Refused("%s answers an item twice in this arm's group" % Path(ap).name)
        out.append((Path(pp), Path(ap), pv, av, pass_value))
    return out, where


def safe(item_id):
    return re.sub(r"[^A-Za-z0-9._-]", "_", item_id)[:80]


def _write(path, text):
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def tally(record, docx_counts, totals):
    """Counts only, added into `totals`: never an id or a text."""
    c = record["completeness"]
    for k in ("proposals", "advice", "withdrawn", "no_entry", "no_stance", "malformed", "rationale", "by_model",
              "by_python", "article_links"):
        totals["proposals_" + k if k != "proposals" else "proposals"] += c[k]
    totals["strategy_by_model"] += record["strategy"]["by"] == "model"
    totals["strategy_python_summary"] += record["strategy"]["by"] == "python"
    totals["strategy_names_withdrawn"] += record["strategy_names_withdrawn"]
    totals["reply_unreadable"] += not record["readable"]
    for p in record["proposals"]:
        totals["status_" + p["status"]] += 1
        e = p.get("entry") or {}
        if p.get("rationale_names_cited") is not None:
            totals["rationale_names_cited_" + ("yes" if p["rationale_names_cited"] else "no")] += 1
        for link in p.get("links") or []:
            totals["link_%s_by_%s" % (link["kind"], link["by"])] += 1
            totals["passages_outside_article"] += bool(link.get("outside_article"))
        q = p.get("quote")
        if q:
            totals["quote_filled_by_python" if q["by"] == "python" else
                   ("quote_model_found" if q.get("found_at") else "quote_model_not_found")] += 1
        totals["give_hold_lines"] += len(p.get("give_hold") or [])
        if p["status"] == "advice" and e.get("stance") == "counter":
            totals["counters_with_wording" if e.get("wording") else "counters_without_wording"] += 1
        if p.get("gate"):
            totals["gate_quote_from_" + str(p["gate"].get("quote_from"))] += 1
            totals["gate_passed"] += bool(p["gate"]["passed"])
        if p["status"] in ("withdrawn_internal_check", "stance_withdrawn_red_line"):
            totals["withdrawn_shown_as_first_written"] += p.get("raw") is not None
        if p.get("model_conflict"):
            totals["conflict_relabelled_by_python"] += 1
    for k in ("tracked_changes", "comments", "apart", "no_entry", "malformed", "withdrawn"):
        totals["docx_" + k] += docx_counts.get(k, 0)


def run(a):
    t0 = time.time()
    group = a.group or ARMS[a.arm]
    out_dir, counts_path = Path(a.out), Path(a.counts)
    if out_dir.exists():
        raise Refused("the output folder exists already: %s" % out_dir)
    if counts_path.exists():
        raise Refused("the counts file exists already: %s" % counts_path.name)
    asm, na, lib_shas = load_modules(a.lib or default_lib())
    import neg_advice_docx as nd
    pairs, where = arm_inputs(asm, a, group)
    ids, set_name = item_set(a)
    if ids is None:
        ids = sorted(where)
    before = {str(p): sha_file(p) for pp, ap, _pv, _av, _ps in pairs for p in (pp, ap)}
    orig_checklist = na.proposal_checklist
    shimmed = set()

    def checklist(config, item):
        if a.no_checklist_shim or "proposal_checklist" in config["advice"]:
            return orig_checklist(config, item)
        shimmed.add(item.get("item_id"))
        return ""

    def refuse_connect(*_a, **_k):
        raise OSError("neg_advice_assemble_batch: a render tried to open a network connection")

    loaded_before = {m for m in MODEL_LIBRARIES if m in sys.modules}
    out_dir.mkdir(parents=True, exist_ok=False)
    counts_path.parent.mkdir(parents=True, exist_ok=True)
    rows, status, kinds, totals = [], Counter(), Counter(), Counter()
    with ExitStack() as stack:
        stack.enter_context(patch.object(na, "proposal_checklist", checklist))
        stack.enter_context(patch.object(socket.socket, "connect", refuse_connect))
        stack.enter_context(patch.object(socket, "create_connection", refuse_connect))
        for n, item_id in enumerate(ids, 1):
            k = where.get(item_id)
            if k is None:
                status["refused"] += 1
                kinds["item_not_in_this_arms_prompts"] += 1
                rows.append((n, item_id, "-", "refused", "the item has no advice prompt of this arm's group"))
                continue
            pp, ap, pv, av, pass_value = pairs[k]
            name = safe(item_id)
            try:
                config, prompt, row = nd.advice_inputs(pv, av, item_id, group)
                raw = asm.raw_entries(pass_value, prompt["prompt_id"]) if pass_value is not None else None
                record = asm.assemble(config, prompt, row, raw=raw, arm=a.arm)
            except (nd.Refused, ValueError) as e:
                status["refused"] += 1
                kinds["game_item" if "game" in str(e) else "not_one_prompt_and_one_row"] += 1
                rows.append((n, item_id, "-", "refused", str(e)[:200]))
                continue
            except Exception as e:  # an unexpected stop: counted, the batch goes on
                status["failed"] += 1
                kinds["error_" + type(e).__name__] += 1
                rows.append((n, item_id, "-", "failed", "%s: %s" % (type(e).__name__, str(e)[:200])))
                continue
            try:
                _write(out_dir / (name + ".record.json"),
                       json.dumps(record, ensure_ascii=False, indent=1, sort_keys=True, default=str) + "\n")
                _write(out_dir / (name + ".md"), asm.render_md(record, output_language=a.output_language))
                _write(out_dir / (name + "_MODEL_ONLY.md"),
                       asm.render_model_only_md(record, output_language=a.output_language))
                dc = asm.render_docx(config, prompt, row, record, out_dir / (name + ".docx"),
                                     output_language=a.output_language)
            except Exception as e:
                status["failed"] += 1
                kinds["error_" + type(e).__name__] += 1
                rows.append((n, item_id, name, "failed", "%s: %s (partial files may be left)"
                             % (type(e).__name__, str(e)[:200])))
                continue
            status["assembled"] += 1
            totals["records_given"] += record["records_given"]
            tally(record, dc, totals)
            c = record["completeness"]
            rows.append((n, item_id, name, "assembled",
                         "%d proposals: advice %d, withdrawn %d, no entry %d, with reasoning %d; strategy by %s; "
                         "links by the model %d, by Python %d; %d tracked change(s), %d comment(s)"
                         % (c["proposals"], c["advice"], c["withdrawn"], c["no_entry"], c["rationale"],
                            record["strategy"]["by"], c["by_model"], c["by_python"], dc["tracked_changes"],
                            dc["comments"])))
    after = {str(p): sha_file(p) for pp, ap, _pv, _av, _ps in pairs for p in (pp, ap)}
    loaded = sorted({m for m in MODEL_LIBRARIES if m in sys.modules} - loaded_before)
    lines = ["# Negotiation advice, assembled: arm %s, set %s" % (a.arm, set_name), "",
             "One coherent document per item, assembled by Python from the saved answers "
             "(scripts/neg_advice_assemble.py). Every line says who supplied it: the model, Python, or the record of "
             "the document. Per item: <item>.md (the assembled document), <item>_MODEL_ONLY.md (only what the model "
             "wrote, for readers), <item>.docx (the Word view) and <item>.record.json.", "",
             "Items %d: assembled %d, refused %d, failed %d." % (len(ids), status["assembled"], status["refused"],
                                                                  status["failed"]), "",
             "| # | item | files | status | detail |", "|---|---|---|---|---|"]
    for n, item_id, name, st, detail in rows:
        lines.append("| %d | %s | %s | %s | %s |" % (n, item_id, name, st, detail.replace("|", "/").replace("\n", " ")))
    if shimmed:
        lines += ["", "%d item(s) were built from a prompts config without advice.proposal_checklist; that slot is not "
                      "part of the quote gate's source text and was left empty." % len(shimmed)]
    _write(out_dir / "INDEX.md", "\n".join(lines) + "\n")
    counts = {
        "schema": SCHEMA, "arm": a.arm, "group": group, "set": set_name, "items": len(ids),
        "assembled": status["assembled"], "refused": status["refused"], "failed": status["failed"],
        "refused_or_failed_by_kind": dict(sorted(kinds.items())), "totals": dict(sorted(totals.items())),
        "checklist_shim": {"on": not a.no_checklist_shim, "items": len(shimmed)},
        "files": {"md": len([p for p in out_dir.glob("*.md") if p.name != "INDEX.md"
                             and not p.name.endswith("_MODEL_ONLY.md")]),
                  "model_only_md": len(list(out_dir.glob("*_MODEL_ONLY.md"))),
                  "docx": len(list(out_dir.glob("*.docx"))), "record_json": len(list(out_dir.glob("*.record.json")))},
        "output_language": a.output_language, "lib_sha256": lib_shas,
        "inputs_unchanged": before == after, "model_libraries_loaded": loaded, "network": "connect refused in-process",
        "pairs": len(pairs), "passes": sum(1 for *_x, ps in pairs if ps is not None),
        "prompts_sha256": [sha_file(pp) for pp, *_x in pairs],
        "answers_sha256": [sha_file(ap) for _pp, ap, *_x in pairs],
        "item_set_sha256": ids_sha(ids), "seconds": round(time.time() - t0, 1)}
    with open(counts_path, "x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(counts, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: counts[k] for k in ("arm", "set", "items", "assembled", "refused", "failed",
                                             "checklist_shim", "inputs_unchanged", "seconds")}, sort_keys=True))
    return 1 if status["failed"] or before != after else 0


def parse(argv=None):
    ap = argparse.ArgumentParser(description="Assemble one arm's saved negotiation advice into one coherent document "
                                             "per item (no model, no network, no score).")
    ap.add_argument("--arm", required=True, choices=sorted(ARMS))
    ap.add_argument("--group", default=None, help="override the arm's answer group")
    ap.add_argument("--pair", nargs=2, action="append", required=True, metavar=("PROMPTS", "ANSWERS"))
    ap.add_argument("--pass", dest="pass_dir", action="append", default=[],
                    help="the pass folder of each --pair, in the same order (optional)")
    ap.add_argument("--expect-prompts-sha256", default=None, help="one per --pair, comma separated")
    ap.add_argument("--p26-prompts", action="append", default=[], help="attempt 3's local prompts files")
    ap.add_argument("--expect-p26-prompts-sha256", default=None, help="one per --p26-prompts, comma separated")
    ap.add_argument("--expect-p26-sha256", default=None, help="the P26 item-id digest")
    ap.add_argument("--items-file", default=None, help="one item id a line")
    ap.add_argument("--all-items", action="store_true", help="every item the arm's prompts hold")
    ap.add_argument("--lib", default=None, help="the lib root (default: ./lib beside this file, else the repository)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--counts", required=True)
    ap.add_argument("--output-language", default="en", choices=("en", "tr"))
    ap.add_argument("--no-checklist-shim", action="store_true", help="proof only: the gate as it stands")
    return ap.parse_args(argv)


def main(argv=None):
    a = parse(argv)
    try:
        return run(a)
    except Refused as e:
        print("refused: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
