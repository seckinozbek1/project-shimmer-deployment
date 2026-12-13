"""G3 of D-1599 (D-1606): research public negotiation benchmarks and their license terms through the Claude API.

One discovery call, then one check call per candidate, each with the API's web search tool. Python keeps a
license claim only when the reply's text carries a web citation (a cited URL and cited text) inside the same
answer block; everything else is kept apart and marked unchecked. Nothing is scored, nothing is promoted.

The paid path is the repository's guarded one, reused from tools/neg_synth_api.py: the key by agent_wrapper's
rule (never printed, never written: only the rule's label for the file found), the SDK client with no retry and
the environment cleared, the model read from config/agent_registry.json tool_roles and checked on the provider's
own record (a deprecated model stops), the intent line before the first request and the close line after the
last, under the spend store's ceiling and the FOR_SECKIN heading named on the command line. A call whose worst
case would pass the cap is never sent.

    py -3.12 -X utf8 tools/neg_bench_research.py run --heading "## ..." --deprecation "<url>, <date>, not deprecated"
    py -3.12 -X utf8 tools/neg_bench_research.py dry   # prints the plan and the worst case, sends nothing
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "tools" / "loop"), str(ROOT / "scripts"),
           str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

CONFIG = ROOT / "config" / "neg_bench_research.json"
REGISTRY = ROOT / "config" / "agent_registry.json"
OUT_ROOT = ROOT / "output" / "neg_bench_research"
STORE = ROOT / "docs" / "loop" / "private" / "cloud_reference_spend.jsonl"
KIND = "neg-bench-license-research"

FIELDS = ("name", "source_url", "license_name", "license_url", "commercial_use", "what_it_measures",
          "size", "format", "notes")
COMMERCIAL = ("yes", "no", "unclear")

DISCOVER = """You are researching public benchmarks and datasets for evaluating negotiation by language models
(bargaining, multi-issue negotiation, deal making, persuasion toward an agreement, multi-party negotiation).
Use web search. Start from these names and add any others you find, especially 2024 to 2026 LLM negotiation
benchmarks: {seeds}

Return ONLY a JSON array, one object per benchmark, with exactly these keys:
"name", "source_url" (the official page or repository), "license_name" (as stated at the source, else
"not stated"), "license_url", "commercial_use" ("yes", "no" or "unclear", judged only from the stated license:
for example CC BY and MIT and Apache allow it, CC BY-NC does not, no license stated is "unclear"),
"what_it_measures" (one sentence), "size" (a few words), "format" (a few words), "notes" (one sentence; separate
data license from code license when they differ).
Do not guess a license: if you did not see it at a source, write "not stated" and "unclear"."""

CHECK = """Check the license terms of this negotiation benchmark at its own source, using web search:
{name} (source given earlier: {url})

Look at the repository's LICENSE file, the dataset card, or the paper's data statement. Data and code may have
different licenses; the DATA license decides commercial use of the items.
Return ONLY one JSON object with exactly these keys:
"name", "source_url", "license_name" (data license as stated), "license_url", "commercial_use" ("yes", "no",
"unclear"), "code_license", "evidence" (the exact sentence from the source that states the data license),
"notes"."""


class Stop(Exception):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def load_settings():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    role = json.loads(REGISTRY.read_text(encoding="utf-8"))["tool_roles"][cfg["role"]]
    if not role.get("active") or role.get("backend") != "claude_api":
        raise Stop("the tool role %s is not an active claude_api role" % cfg["role"])
    return cfg, role["model"]


def worst_case(cfg, model, prompt_chars, searches):
    import neg_synth_api as api
    usage = {"input_tokens": int(prompt_chars / 4) + cfg["search_input_tokens_per_search"] * searches,
             "output_tokens": cfg["max_tokens"]}
    # search results enter the input: the first run measured 169,704 input tokens for 12 searches (D-1606),
    # so the config holds a per-search allowance above that reading.
    return api.cost_of(model, usage) + searches * cfg["web_search_usd_per_request"]


def call(client, cfg, model, prompt, searches):
    tool = {"type": cfg["web_search_tool_type"], "name": "web_search", "max_uses": searches}
    reply = client.messages.create(model=model, max_tokens=cfg["max_tokens"], tools=[tool],
                                   messages=[{"role": "user", "content": prompt}])
    text, cites = [], []
    for block in getattr(reply, "content", None) or []:
        if getattr(block, "type", None) != "text":
            continue
        text.append(block.text or "")
        for c in getattr(block, "citations", None) or []:
            url = getattr(c, "url", None)
            if url:
                cites.append({"url": url, "title": getattr(c, "title", None),
                              "cited_text": getattr(c, "cited_text", None), "text": block.text})
    usage = getattr(reply, "usage", None)
    searches = 0
    stu = getattr(usage, "server_tool_use", None)
    if stu is not None:
        searches = getattr(stu, "web_search_requests", 0) or 0
    import neg_synth_api as api
    u = api._usage(reply)
    cost = api.cost_of(model, u) + searches * cfg["web_search_usd_per_request"]
    return "".join(text), cites, dict(u, web_search_requests=searches), cost, getattr(reply, "stop_reason", None)


def parse_json(text, want):
    opener, closer = ("[", "]") if want is list else ("{", "}")
    start, end = text.find(opener), text.rfind(closer)
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return value if isinstance(value, want) else None


def salvage_list(text):
    """A reply cut at max_tokens: the complete objects before the cut, read one by one."""
    out, dec, i = [], json.JSONDecoder(), text.find("[")
    if i < 0:
        return out
    i += 1
    while True:
        j = text.find("{", i)
        if j < 0:
            return out
        try:
            obj, i = dec.raw_decode(text, j)
        except ValueError:
            return out
        if isinstance(obj, dict):
            out.append(obj)


def host(url):
    m = re.match(r"https?://([^/]+)", str(url or ""))
    return m.group(1).lower().removeprefix("www.") if m else ""


def judge_checked(row, cites):
    """Python's rule: a license claim is 'cited' when a citation's URL shares the host of the stated source or
    license URL, or its cited text names the stated license; otherwise 'unchecked'."""
    hosts = {host(row.get("source_url")), host(row.get("license_url"))} - {""}
    name = str(row.get("license_name") or "").lower()
    keys = [k for k in re.split(r"[^a-z0-9.\-]+", name) if len(k) >= 3 and k not in ("not", "stated", "license")]
    for c in cites:
        if host(c["url"]) in hosts:
            return "cited", c["url"]
        cited = str(c.get("cited_text") or "").lower()
        if keys and all(k in cited for k in keys):
            return "cited", c["url"]
    return "unchecked", None


def run(args):
    import neg_synth_api as api
    cfg, model = load_settings()
    seeds = "; ".join(cfg["seed_names"])
    first = DISCOVER.format(seeds=seeds)
    first_case = worst_case(cfg, model, len(first), cfg["max_searches_per_call"])
    per_call = worst_case(cfg, model, 2000, cfg["max_searches_per_check"])
    calls_planned = 1 + len(cfg["seed_names"]) + 8
    print("model %s, cap %.2f USD, worst case first call %.3f USD, per check %.3f USD, at most %d calls, worst total %.2f" % (
        model, cfg["cap_usd"], first_case, per_call, calls_planned, first_case + (calls_planned - 1) * per_call))
    if args.cmd == "dry":
        return 0
    key, label = api.resolve_key()
    client = api.make_client(key)
    api.check_model_record(client, model, args.deprecation)
    run_id = "negbench-%s" % datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = OUT_ROOT / run_id
    folder.mkdir(parents=True, exist_ok=False)
    api.open_spend(STORE, run_id, cfg["cap_usd"], label, args.heading, folder, kind=KIND)
    spent, complete, log = 0.0, False, []
    try:
        text, cites, usage, cost, stop = call(client, cfg, model, first, cfg["max_searches_per_call"])
        spent += cost
        log.append({"step": "discover", "usage": usage, "cost_usd": round(cost, 6), "stop_reason": stop})
        (folder / "discover_reply.txt").write_text(api._scrub(text, key), encoding="utf-8")
        found = parse_json(text, list) or salvage_list(text)
        rows = []
        for row in found:
            if not isinstance(row, dict) or not row.get("name"):
                continue
            row = {k: row.get(k) for k in FIELDS}
            row["discover_check"], row["discover_citation"] = judge_checked(row, cites)
            rows.append(row)
        for row in rows[:calls_planned - 1]:
            if spent + per_call > cfg["cap_usd"]:
                log.append({"step": "check", "name": row["name"], "skipped": "cap would be passed"})
                row["check"] = "not run (cap)"
                continue
            text, cites, usage, cost, stop = call(client, cfg, model,
                                                  CHECK.format(name=row["name"], url=row.get("source_url")),
                                                  cfg["max_searches_per_check"])
            spent += cost
            log.append({"step": "check", "name": row["name"], "usage": usage, "cost_usd": round(cost, 6),
                        "stop_reason": stop})
            got = parse_json(text, dict)
            if got is None:
                row["check"] = "no JSON in reply"
                continue
            status, url = judge_checked(got, cites)
            evidence = str(got.get("evidence") or "")
            quoted = any(evidence and evidence[:60].lower() in str(c.get("cited_text") or "").lower() for c in cites)
            row["check"] = {"license_name": got.get("license_name"), "license_url": got.get("license_url"),
                            "commercial_use": got.get("commercial_use") if got.get("commercial_use") in COMMERCIAL
                            else "unclear", "code_license": got.get("code_license"),
                            "evidence": evidence, "evidence_in_cited_text": quoted,
                            "status": status, "citation_url": url, "notes": got.get("notes"),
                            "citations": [{"url": c["url"], "cited_text": c["cited_text"]} for c in cites][:12]}
        (folder / "benchmarks.json").write_text(json.dumps(
            {"run_id": run_id, "model": model, "time_utc": now(), "decision": cfg["decision"],
             "rule": "a license claim counts only with status 'cited'; 'unchecked' rows need a human or a second read",
             "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
        complete = True
    finally:
        (folder / "calls.json").write_text(json.dumps({"spent_usd": round(spent, 6), "calls": log}, indent=2),
                                           encoding="utf-8")
        api.close_spend(STORE, run_id, spent, label, args.heading, model, complete, kind=KIND)
    print("run %s: %d calls, spent %.4f USD, complete %s, folder %s" % (run_id, len(log), spent, complete,
                                                                        folder.relative_to(ROOT)))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("run", "dry"))
    p.add_argument("--heading", default="")
    p.add_argument("--deprecation", default="")
    args = p.parse_args(argv)
    try:
        return run(args)
    except Stop as exc:
        print("stop: %s" % exc)
        return 9
    except Exception as exc:  # the key never appears: only the exception's type and scrubbed text
        import neg_synth_api as api
        print("stop: %s: %s" % (type(exc).__name__, api._scrub(str(exc), None)[:300]))
        return 9


if __name__ == "__main__":
    sys.exit(main())
