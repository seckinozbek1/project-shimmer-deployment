#!/usr/bin/env python3
"""The causal probe's cloud reference arm (D-S102 item 2; CAUSAL_PROBE_PLAN.md section 4.3).

Reference: a paid cloud model on the probe's sealed prompts. Not Shimmer's performance. Run by
role R on the two sealed prompts files from `_xfer\\B_to_R\\`, never by a lane (D-398): the
builder never holds the prompts.

It is `causal_probe.run` with a cloud backend in place of the local one, so the pass folder has
the local passes' form (`causal-probe-measurement-v1`, one reply record per prompt with its text
and `backend_ok`) and role C's `causal_probe.py judge` and the adapters' scorer read it unchanged.
Fixed in `causal_probe_cloud.json`, which the freeze table binds: temperature 0, the prompts' own
allowance (2,048, held equal to the declaration), the registry's model for `cloud_reference`'s
seat (the same cloud reference as every other set, D-394), resolved live and never typed here.

Before any request that can be billed, as `cloud_reference.run`: Seckin's yes is given in words
(`--seckin-approved`, D-S106 item 2, recorded); the deprecations page reading is given; the key is
the credential file's (`agent_wrapper.load_api_keys`) and every prompt is scanned for it; the
model is resolved live and its record read; the prices equal the recorded row; the cap does not
pass what is left of the ceiling (`causal_probe_cloud_budget.json`: Seckin's credit, D-S106 item 3)
after every earlier run's spend in the shared store; and a pass asks at most `--chunk-prompts`,
whose worst case at the planning estimate must be at most 90 percent of the cap (D-400). A pass
cut short is reported as "incomplete: n of N" (`cloud_pass.json`'s `answered` and `of`), never
scored as complete. A chunk merges only into a pass of the same resolved model and decoding
(`causal_probe.same_run`). The client sends no retry. Each call's worst case (the provider's count of its input times the count
margin, and its full allowance) is counted before the request and must fit under the cap, else the
pass stops cleanly; a provider error (a credit refusal among them) stops it cleanly too, its worst
case kept counted. Every stop is resumable (`causal_probe.run(..., resume=True)`): a later pass of
the same prompts file in the same folder asks only the prompts not yet answered. The spend line is
appended to the shared store on any exit. The run folder is outside the repository (sealed
material never lands in it).

    py -3.12 benchmark/baselines/causal_probe_cloud.py run --prompts <sealed prompts file> --out <R folder>
        --cap-usd N --total-usd N --input-per-mtok P --output-per-mtok P --prices-source "<url, date>"
        --deprecation-checked "<url>, <YYYY-MM-DD>, not deprecated" --seckin-approved "<his words, time>"

Role R's store form (D-1224; role C's form in cloud_reference_b1.py is the model): role R never reaches the
main checkout's private folder, so the store's two lines are the lead's. Per part, the lead runs `open-role-r`
in the main checkout: under the store's lock, Seckin's approval read from FOR_SECKIN.md, the same credit check
as `run` (the cap fits `--total-usd` less every closed spend and open cap) and the API room, then one intent
line of the kind the existing close tool reads (`cloud_reference_spend.ROLE_C_KIND`), naming the pass folder;
it prints the run id, the cap as role R's budget figure and the earlier run ids of the folder's chain. Role R
then runs `run` with `--role-run-id`, `--budget-left-usd` (the printed cap), `--chain-run-ids`, `--spend-file`
(a new file in its hand-back folder) and `--for-seckin` (the copy of the entry the lead hands it); that form
refuses where the lead's store is reachable, opens no intent, and writes its close line (counts and cost only)
to the spend file. The lead drops that file into `docs/loop/private/cloud_reference_handed_back/` and closes the
intent with `tools/loop/cloud_reference_spend.py append-handed-back`, which refuses a run id with no intent and a
spend above the intent's cap; until then the next part's `open-role-r` refuses (`lead_may_spend`).

    py -3.12 benchmark/baselines/causal_probe_cloud.py open-role-r --cap-usd N --total-usd N
        --seckin-approved "<heading>" --run-folder <the pass folder's name>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (ROOT / "scripts", ROOT / "tools", HERE, HERE.parent / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import causal_probe  # noqa: E402
import cloud_reference as cref  # noqa: E402

DECLARATION_PATH = HERE / "causal_probe_cloud.json"
BUDGET_PATH = HERE / "causal_probe_cloud_budget.json"   # the ceiling: Seckin's credit (D-S106 item 3)
SCHEMA = "causal-probe-cloud-v1"
KIND = "causal_probe_cloud"   # the run kind its intent and close lines carry in the shared spend store (D-467 item 2)
LABEL = "Reference: a paid cloud model on the causal probe's sealed prompts. Not Shimmer's performance."
CONTEXT_TOKENS = 200000
ROLE_KIND = cref.spend.ROLE_C_KIND   # the intent kind the existing close tool appends against (D-1224)
ROLE_RUN_ID = re.compile(r"role-c-[0-9a-f]{12}")
FOLDER_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")


def declaration(path=DECLARATION_PATH):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    cref.refuse(value.get("schema") == SCHEMA and value.get("temperature") == 0 and value.get("max_retries") == 0
                and value.get("record_form") == causal_probe.MEASUREMENT_SCHEMA
                and isinstance(value.get("max_new_tokens"), int), "Not the causal probe's cloud declaration")
    return value


def credit_ceiling(total_usd, budget_path=BUDGET_PATH):
    """The credit this arm may spend in all: `--total-usd`, never above the budget file's (Seckin's credit,
    D-S106 item 3). The API's own ceiling in the shared store (D-S121) is checked beside it."""
    ceiling = json.loads(Path(budget_path).read_text(encoding="utf-8"))["total_usd"]
    cref.refuse(isinstance(total_usd, (int, float)) and 0 < total_usd <= ceiling,
                "--total-usd %s is above the credit %.2f USD (%s)" % (total_usd, ceiling, Path(budget_path).name))
    return float(total_usd)


def chain_of(store, run_folder, approval):
    """The run ids this pass resumes: the earlier passes of the same folder under the same approval
    (one evet approves one run, a resume of it may use it again, D-401 item 3a)."""
    return sorted({r["run_id"] for r in cref.spend.read(store) if r.get("run_id") and r.get("run_folder") == run_folder
                   and cref.approved_heading(r) == approval["heading"]})


def credit_check(cap_usd, credit, store):
    """The cap fits the credit less every closed spend and open cap in the store, and the API room."""
    figures = cref.check_cap(cap_usd, store, None, kind=KIND)
    left = round(credit - figures["earlier_reference_spent_usd"] - figures["reference_runs_open_usd"], 6)
    cref.refuse(cap_usd <= left, "The cap %.2f USD passes what is left of the credit (%.4f USD of %.2f USD)"
                % (cap_usd, left, credit))
    return dict(figures, credit_usd=credit, credit_left_usd=left)


def open_role_r(cap_usd, total_usd, seckin_approved, run_folder, *, root=ROOT, store=None, budget_path=BUDGET_PATH):
    """The lead's side of role R's store form (D-1224): one part's intent, opened in the main checkout's store."""
    store = cref.spend_store(root) if store is None else Path(store)
    approval = cref.check_approval(seckin_approved, store.parent / cref.FOR_SECKIN_NAME)
    credit = credit_ceiling(total_usd, budget_path)
    cref.refuse(isinstance(run_folder, str) and FOLDER_NAME.fullmatch(run_folder),
                "--run-folder is the pass folder's own name (letters, digits, '_', '.', '-')")
    run_id = "role-c-" + hashlib.sha256(("%s %s" % (time.time(), run_folder)).encode()).hexdigest()[:12]
    chain = chain_of(store, run_folder, approval)
    budget = cref.open_run(store, run_id, cap_usd, run_folder, ROLE_KIND, lambda: credit_check(cap_usd, credit, store),
                           approval=approval, chain=chain)
    return {"role_run_id": run_id, "cap_usd": cap_usd, "budget_left_usd": cap_usd, "run_folder": run_folder,
            "chain_run_ids_before": chain, "seckin_approved": approval["heading"],
            "credit_left_after_usd": round(budget["credit_left_usd"] - cap_usd, 6)}


def lead_store_reachable(root):
    """True where the main checkout's store is reachable from `root` (the lead's checkout or a worktree of it)."""
    try:
        return cref.spend.store_path(root).exists()
    except cref.spend.SpendStoreError:
        return False


def role_side(cap_usd, budget_left_usd, spend_file, for_seckin, role_run_id, chain, seckin_approved, root):
    """Role R's form: the lead's figure stands in for the store it never reaches. Returns (the spend file to
    hand back, the approval read from the copy, the budget record)."""
    cref.refuse(spend_file is not None and for_seckin is not None and budget_left_usd is not None and chain is not None,
                "Role R's form needs --role-run-id, --budget-left-usd, --chain-run-ids, --spend-file and --for-seckin")
    cref.refuse(not lead_store_reachable(root),
                "Role R's form refuses where the lead's spend store is reachable (the lead's form runs there)")
    cref.refuse(isinstance(role_run_id, str) and ROLE_RUN_ID.fullmatch(role_run_id),
                "--role-run-id is the id the lead's open-role-r printed")
    cref.refuse(all(isinstance(r, str) and ROLE_RUN_ID.fullmatch(r) for r in chain) and role_run_id not in chain,
                "--chain-run-ids are the earlier ids open-role-r printed")
    cref.refuse(isinstance(budget_left_usd, (int, float)) and cap_usd <= budget_left_usd + 1e-9,
                "The cap %.2f USD passes the budget left the lead gave (%s USD)" % (cap_usd, budget_left_usd))
    spend_path = Path(spend_file)
    cref.refuse(not spend_path.exists(), "The spend file to hand back must be new")
    approval = dict(cref.check_approval(seckin_approved, for_seckin), copy="a copy handed to role R by the lead")
    return spend_path, approval, {"rule": "the lead's figure, the intent's cap (role R's form, D-1224)",
                                  "left_usd": budget_left_usd}


def outside_repository(out, root=ROOT):
    out = Path(out).resolve()
    cref.refuse(not out.is_relative_to(Path(root).resolve()),
                "The cloud pass folder must be outside the repository: the prompts are sealed material")
    return out


def provider_stop(exc, key):
    """A provider error, a credit refusal among them, ends the pass cleanly (resumable)."""
    return causal_probe.BackendStop("provider: " + cref.scrub("%s: %s" % (type(exc).__name__, exc), key)[:300])


class CloudBackend:
    """`LocalBackend`'s interface over the provider: prepare, count_prompt, max_context, generate."""

    def __init__(self, client, model, prices, cap_usd, key, state, temperature=0):
        self.client, self.model, self.prices, self.cap_usd, self.key = client, model, prices, cap_usd, key
        self.state, self.temperature, self.counted = state, temperature, {}

    def prepare(self):
        return {"model_id": self.model, "digest": None, "checkpoint": {"checkpoint": None}}

    def max_context(self):
        return CONTEXT_TOKENS

    def _params(self, system, user):
        params = {"model": self.model, "messages": [{"role": "user", "content": user}]}
        if system:
            params["system"] = system
        return params

    def count_prompt(self, system, user):
        try:
            n = int(self.client.messages.count_tokens(**self._params(system, user)).input_tokens)
        except Exception as exc:
            raise provider_stop(exc, self.key) from None
        self.counted[(system, user)] = n
        return n

    def generate(self, system, user, allowance):
        counted = self.counted.get((system, user))
        if counted is None:
            counted = self.count_prompt(system, user)
        worst = cref.worst_case(counted, allowance, self.prices)
        if not cref.call_fits(self.state["spent"], worst, self.cap_usd):
            raise causal_probe.BackendStop("cap: %.4f USD spent and a worst case of %.4f USD would pass the %.2f USD cap"
                                           % (self.state["spent"], worst, self.cap_usd))
        self.state["spent"] += worst
        try:
            reply = self.client.messages.create(max_tokens=int(allowance), temperature=self.temperature,
                                                **self._params(system, user))
        except Exception as exc:
            raise provider_stop(exc, self.key) from None
        used = cref.usage_tokens(reply)
        if used is not None and not used["cache_write"]:
            self.state["spent"] += cref.cost(used["input"], used["output"], self.prices) - worst
        self.state["calls"] += 1
        text, stop_reason = cref.read_reply(reply)
        return {"text": text, "output_tokens": used["output"] if used else None, "stop_reason": stop_reason}


def reader_for(model, decl):
    """The reader `causal_probe.run` records: the cloud seat's agent, backend and model, and the
    declared decoding in the decoding policy's provenance shape."""
    digest = hashlib.sha256(DECLARATION_PATH.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return {"agent": cref.SEAT_AGENT, "backend": "claude_api", "model_id": model, "model_mode": "cloud",
            "checkpoint": None, "max_new_tokens": decl["max_new_tokens"],
            "decoding": {"status": "declared", "source": DECLARATION_PATH.name, "sha256": digest,
                         "kwargs": {"temperature": decl["temperature"]}}}


CHUNK_MARGIN = 0.9   # a chunk's worst case is at most the credit left less 10 percent (D-400)
CHARS_PER_TOKEN = 3.5  # the planning estimate before the provider counts (causal_probe_steering.json)


def chunk_worst(prompts, chunk, prices):
    """The worst case of the next `chunk` prompts at the planning estimate: each prompt's characters
    / CHARS_PER_TOKEN as input (times the count margin) and its whole allowance as output; the
    largest prompts are taken, the safe side."""
    each = sorted((cref.worst_case((len(p["system"] or "") + len(p["user"])) / CHARS_PER_TOKEN,
                                   int(p["max_new_tokens"]), prices) for p in prompts), reverse=True)
    return sum(each[:chunk])


def check_chunk(prompts, chunk, prices, cap_usd):
    worst = chunk_worst(prompts, chunk, prices)
    cref.refuse(isinstance(chunk, int) and chunk > 0 and worst <= CHUNK_MARGIN * cap_usd,
                "A chunk of %s prompts has a worst case of %.2f USD, above %.0f percent of the %.2f USD cap; take a smaller chunk"
                % (chunk, worst, CHUNK_MARGIN * 100, cap_usd))
    return round(worst, 4)


def run(prompts_path, out, *, cap_usd, total_usd, prices, deprecation_checked, seckin_approved, chunk_prompts, keys=None,
        client=None, list_models=None, root=ROOT, store=None, prices_path=cref.PRICES_PATH,
        budget_path=BUDGET_PATH, role_run_id=None, budget_left_usd=None, chain_run_ids=None, spend_file=None,
        for_seckin=None):
    """The paid pass, resumable. `keys`, `client` and `list_models` are stand-ins in the proofs. Any of the
    role arguments selects role R's store form (module docstring), which then needs all of them."""
    decl = declaration()
    cref.refuse(isinstance(deprecation_checked, str) and cref.DEPRECATION_FORM.fullmatch(deprecation_checked.strip()),
                'The deprecations page reading is required in the form "<url>, <YYYY-MM-DD>, not deprecated"')
    out = outside_repository(out, root)
    prompts = causal_probe.load_prompts(prompts_path)
    cref.refuse(all(int(p["max_new_tokens"]) == decl["max_new_tokens"] for p in prompts),
                "A prompt's allowance differs from the declaration's")
    role = any(v is not None for v in (role_run_id, budget_left_usd, chain_run_ids, spend_file, for_seckin))
    if role:
        cref.refuse(store is None, "Role R's form writes its spend file only, never a store")
        store, approval, role_budget = role_side(cap_usd, budget_left_usd, spend_file, for_seckin, role_run_id,
                                                 chain_run_ids, seckin_approved, root)
    else:
        store = cref.spend_store(root) if store is None else Path(store)
        approval = cref.check_approval(seckin_approved, store.parent / cref.FOR_SECKIN_NAME)
    credit = credit_ceiling(total_usd, budget_path)
    key_source = "given by a proof"
    if keys is None:
        import agent_wrapper
        keys = agent_wrapper.load_api_keys()
        key_source = "agent_wrapper.load_api_keys"
    key = keys.get("ANTHROPIC_API_KEY")
    cref.refuse(bool(key), "No ANTHROPIC_API_KEY in the credential file found; set SHIMMER_CONFIG_PATH")
    cref.scan([{"prompt_id": p["prompt_id"], "system": p["system"], "user": p["user"]} for p in prompts], key)
    if list_models is None:
        import model_registry
        list_models = model_registry.list_available_models
    configured = cref.seat_model(root)
    status, model = cref.resolve(configured, list_models("claude_api", keys))
    prices = cref.check_prices(prices, model, prices_path)
    if client is None:
        client = cref.make_client(key)
    record = cref.model_record(client, model)
    chunk_worst_usd = check_chunk(prompts, chunk_prompts, prices, cap_usd)
    if role:
        run_id, chain, budget = role_run_id, list(chain_run_ids), role_budget
    else:
        run_id = "causal-cloud-" + hashlib.sha256(str(time.time()).encode()).hexdigest()[:12]
        chain = chain_of(store, out.name, approval)
        budget = cref.open_run(store, run_id, cap_usd, out.name, KIND, lambda: credit_check(cap_usd, credit, store),
                               approval=approval, chain=chain)
    state = {"spent": 0.0, "calls": 0}
    measurement = None
    try:
        measurement = causal_probe.run(
            prompts_path, out, backend_factory=lambda reader, context: CloudBackend(
                client, model, prices, cap_usd, key, state, decl["temperature"]),
            reader=reader_for(model, decl), run_id=run_id, resume=True, ask_at_most=chunk_prompts)
    finally:
        line = cref.close_line(run_id, state["spent"], run_folder=out.name, model=model,
                               complete=bool(measurement and measurement["complete"]),
                               stopped=(measurement or {}).get("stopped"),
                               seckin_approved=approval, key_source=key_source, kind=KIND,
                               chain_run_ids_before=chain)
        if role:
            line.pop("event")   # the handed-back file holds spend lines only; the lead's close tool appends them
        cref.append_store(store, line)
    record_path = out / "cloud_pass.json"
    cref.write_json(record_path, {"schema": SCHEMA, "label": LABEL, "model": {"configured": configured, "resolved": model,
                                  "status": status, "seat_agent": cref.SEAT_AGENT, "provider_record": record,
                                  "deprecation_checked": deprecation_checked},
                                  "seckin_approved": approval, "cap_usd": cap_usd, "budget": budget, "run_id": run_id,
                                  "prices": prices, "chunk_prompts": chunk_prompts, "chunk_worst_usd": chunk_worst_usd,
                                  "answered": sum(1 for r in measurement["rows"] if r.get("reply") and not r.get("failure")),
                                  "of": measurement["prompts"],
                                  "spent_usd_this_pass": round(state["spent"], 6),
                                  "calls_this_pass": state["calls"], "complete": measurement["complete"],
                                  "stopped": measurement.get("stopped"), "resumed": measurement.get("resumed"),
                                  "declaration_sha256": reader_for(model, decl)["decoding"]["sha256"]})
    return measurement


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    for name in ("--prompts", "--out", "--prices-source", "--deprecation-checked", "--seckin-approved"):
        r.add_argument(name, required=True)
    for name in ("--cap-usd", "--total-usd", "--input-per-mtok", "--output-per-mtok"):
        r.add_argument(name, type=float, required=True)
    r.add_argument("--chunk-prompts", type=int, required=True,
                   help="prompts asked in this pass; its worst case must be at most 90 percent of the cap (D-400)")
    r.add_argument("--role-run-id", default=None, help="role R's form: the id the lead's open-role-r printed")
    r.add_argument("--budget-left-usd", type=float, default=None, help="role R's form: the intent's cap the lead gave")
    r.add_argument("--chain-run-ids", nargs="*", default=None, help="role R's form: the earlier ids open-role-r printed")
    r.add_argument("--spend-file", default=None, help="role R's form: a new file in its hand-back folder")
    r.add_argument("--for-seckin", default=None, help="role R's form: the copy of the FOR_SECKIN entry the lead hands")
    o = sub.add_parser("open-role-r", help="the lead: hold one part's cap in the store for role R's form (D-1224)")
    o.add_argument("--cap-usd", type=float, required=True)
    o.add_argument("--total-usd", type=float, required=True)
    o.add_argument("--seckin-approved", required=True)
    o.add_argument("--run-folder", required=True, help="the name of role R's pass folder (the --out folder's name)")
    args = parser.parse_args(argv)
    if args.command == "open-role-r":
        try:
            print(json.dumps(open_role_r(args.cap_usd, args.total_usd, args.seckin_approved, args.run_folder), sort_keys=True))
        except cref.Stop as exc:
            print("open-role-r stopped: %s" % exc, file=sys.stderr)
            return 3
        return 0
    try:
        m = run(args.prompts, args.out, cap_usd=args.cap_usd, total_usd=args.total_usd,
                prices={"input_per_mtok": args.input_per_mtok, "output_per_mtok": args.output_per_mtok,
                        "source": args.prices_source},
                deprecation_checked=args.deprecation_checked, seckin_approved=args.seckin_approved,
                chunk_prompts=args.chunk_prompts, role_run_id=args.role_run_id, budget_left_usd=args.budget_left_usd,
                chain_run_ids=args.chain_run_ids, spend_file=args.spend_file, for_seckin=args.for_seckin)
    except cref.Stop as exc:
        print("stopped before any request: %s" % exc, file=sys.stderr)
        return 3
    # Counts and timings only: the prompts are sealed material.
    print(json.dumps({"prompts": m["prompts"], "rows": len(m["rows"]), "complete": m["complete"],
                      "stopped": m.get("stopped"), "resumed": m.get("resumed"), "seconds": m["seconds"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
