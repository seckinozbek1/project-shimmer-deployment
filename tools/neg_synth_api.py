#!/usr/bin/env python3
"""The Claude API generator callable of the synthetic negotiation items (D-1010, D-1011; plan
docs/loop/stages/GEN_FIX_PLAN_20261127.md section 1.4; NEG-SYNTH-A).

ACTIVE by D-1013 (config/neg_synth.json and, by D-1025, config/neg_synth_v2.json generation.api_generator.active
is true; the v2 config runs small_calls through it). `ApiGenerator` still refuses to start unless the guard
(neg_synth.check_generator mode "api") passes: the block active, the model the registry's alias
(config/agent_registry.json tool_roles NEG_SYNTH_API_GENERATOR) and a complete annotator list there
(NEG_SYNTH_ANNOTATORS), none dated, none the cloud reference's model for the generator; and each paid step is
approved by the operator's one "Seckin: evet (...)" line, or since 2 Dec 2026 the lead's standing-approval line
"Onay: kural 4, D-n (...)" (RULES_20261201 rules 3 and 4, read by standing_orders_check.check_api_key), under a
named FOR_SECKIN heading:
its spend line names that heading (open_spend refuses none), and one heading approves one run.
This is a laptop-side file: it is reached by no rented pass and the key never leaves the laptop.

`ApiGenerator(run_context, ...)` is the callable `tools/neg_synth_small.generate_item` takes:
`generate(prompt, seed=None, max_new_tokens=None) -> {"reply", "new_tokens"}`, given with `engine=CharEngine()`
beside it, so the allowance, the token limit and the at-allowance rule of the small calls apply (a count of
characters over four stands in for a tokenizer; nothing is prefilled). Inside each call:

- the key is read once, at start, by the repository's one rule (scripts/agent_wrapper.py candidate_config_paths:
  $SHIMMER_CONFIG_PATH, the sibling ../api_keys/config.py, the .env_path pointer); the name of its source is
  recorded (`key_source`), never its value, and an error text is scrubbed of it before it is written anywhere;
- the model is the registry's alias (config/agent_registry.json tool_roles NEG_SYNTH_API_GENERATOR, the one owner
  of model choice), refused when dated, and resolved once against the provider's live list by
  model_registry.resolve_model_id (exact or bound, else the run stops: no swap); a deprecated model stops the
  step: the operator's deprecations-page reading is required (cloud_reference.DEPRECATION_FORM) and the model's
  own record is scanned (cloud_reference.model_record); the client is built by cloud_reference.make_client
  (credential and base-URL variables cleared, the fixed base URL); the request names the alias, and each record
  names the live id and the id the reply was served by;
- one reply record per call through reply_records.write (REPLIES-A) under the run context: the run folder the
  paid runner names (outside the tracked tree), records in <run folder>/audit/model_replies, agent
  NEG_SYNTH_API_GENERATOR, phase neg_synth_api, doc id the item id `for_item` set;
- no seed is sent (the API takes none) and no answer prefill: the record's decoding says both;
- the cost of each call from cost_tracker's pricing rows (config/pricing.json) over the reported usage; a call
  whose worst case would pass the run's cap is never sent.

The spend store lines of the paid step (`intent_line`, `close_line`, `open_spend`, `close_spend`) carry
`run_id`, `key_source` and `seckin_approved` ({"heading": ...}), the fields
tools/loop/standing_orders_check.py check_api_key reads, and go through tools/loop/cloud_reference_spend.py
(its ceiling line, its lock, lead_may_spend). Proofs: tools/neg_synth_gen_checks.py proof 769, on a mocked
client only (no network, no key file opened).
"""
from __future__ import annotations

import math
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "tools" / "loop"), str(ROOT / "scripts"),
           str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402

AGENT = "NEG_SYNTH_API_GENERATOR"
BACKEND = "claude_api"
PHASE = "neg_synth_api"
SPEND_KIND = "neg-synth-api-generation"
ACCEPTED_STATUS = ("exact", "bound")
CHARS_PER_TOKEN = 4


class ApiStop(Exception):
    """The paid step stops: nothing more is sent. Its text never holds the key."""


class RunContext:
    """The run folder reply_records writes under (<run_dir>/audit/model_replies) and the run id."""

    def __init__(self, run_dir, run_id):
        self.run_dir, self.run_id = str(run_dir), run_id


class CharEngine:
    """The small calls' engine for an API model: a count of characters over four (rounded up) stands in for the
    tokenizer, so neg_synth_small's allowance, token limit and at-allowance rule apply. The answer seed (the first
    label) is not sent, so it is not counted."""

    def count(self, prompt, seed=""):
        return int(math.ceil(len(str(prompt)) / CHARS_PER_TOKEN))


def resolve_key():
    """(key, source name) by agent_wrapper's one rule; the environment's own ANTHROPIC_API_KEY is never read. The
    name is the rule's label for the file found, never its path's content or the key."""
    import agent_wrapper
    path = agent_wrapper.resolve_config_path()
    if path is None:
        raise ApiStop("no provider credential file found by the repository's rule; set SHIMMER_CONFIG_PATH")
    label = next((name for name, candidate in agent_wrapper.candidate_config_paths()
                  if Path(candidate).resolve() == Path(path).resolve()), "unnamed")
    key = agent_wrapper.load_api_keys().get("ANTHROPIC_API_KEY")
    if not key:
        raise ApiStop("the credential file found holds no ANTHROPIC_API_KEY")
    return key, label


def make_client(key):
    """The SDK client from the key alone, by the cloud reference's own builder (D-S106 item 1, D-401 item 1):
    ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN and ANTHROPIC_BASE_URL removed from this process first
    (cloud_reference.clear_environment), the provider's own base URL (cloud_reference.API_BASE_URL), no token,
    no retry, so a billed request is never sent twice and no environment value decides the key or the host."""
    import cloud_reference
    return cloud_reference.make_client(key)


def require_deprecation_reading(deprecation_checked):
    import cloud_reference
    if not (isinstance(deprecation_checked, str)
            and cloud_reference.DEPRECATION_FORM.fullmatch(deprecation_checked.strip())):
        raise ApiStop('the deprecations page reading is required: "<url>, <YYYY-MM-DD>, not deprecated"')


def check_model_record(client, model, deprecation_checked):
    """A deprecated model stops the step (hard rule), beyond its absence from the live list: the operator's
    reading of the deprecations page is required in the cloud reference's form ("<url>, <YYYY-MM-DD>, not
    deprecated", cloud_reference.DEPRECATION_FORM), and the model's own record (models.retrieve) is scanned by
    cloud_reference.model_record, which stops on any field naming a deprecation. Returns the record's fields."""
    import cloud_reference
    require_deprecation_reading(deprecation_checked)
    try:
        return cloud_reference.model_record(client, model)
    except cloud_reference.Stop as exc:
        raise ApiStop(str(exc)) from None


def _scrub(text, key):
    import agent_wrapper
    text = agent_wrapper._scrub_error(str(text or ""))
    return text.replace(key, "[REDACTED_KEY]") if key else text


def _usage(reply):
    usage = getattr(reply, "usage", None)
    get = (lambda k: getattr(usage, k, None)) if usage is not None else (lambda k: None)
    return {"input_tokens": get("input_tokens"), "output_tokens": get("output_tokens"),
            "cache_read_input_tokens": get("cache_read_input_tokens") or 0,
            "cache_creation_input_tokens": get("cache_creation_input_tokens") or 0}


def _text(reply):
    blocks = getattr(reply, "content", None) or []
    parts = [getattr(b, "text", None) for b in blocks if getattr(b, "type", None) == "text"]
    return "".join(p for p in parts if isinstance(p, str)) if parts else None


def cost_of(model, usage):
    """The reported cost of one call from config/pricing.json through cost_tracker (cache-aware)."""
    import cost_tracker
    return cost_tracker._calc_cost("claude", usage.get("input_tokens") or 0, usage.get("output_tokens") or 0,
                                   cache_read=usage.get("cache_read_input_tokens") or 0,
                                   cache_write=usage.get("cache_creation_input_tokens") or 0,
                                   model=model, backend=BACKEND)


class ApiGenerator:
    """The generate callable. Refused at start unless the API generator is active and its alias passes the family
    guard; the key and the live model are read once, then each call is sent, recorded and costed."""

    def __init__(self, run_context, cap_usd, cfg=None, registry=None, client=None, key_loader=None,
                 default_max_new_tokens=None, deprecation_checked=None):
        self.cfg = cfg or ns.load_config()
        block, alias, _annotators, _reference = ns.api_roles(self.cfg, registry)
        self.family = block["family"]
        self.alias = str(alias or "")
        ns.check_generator(self.family, self.alias, self.cfg, mode=ns.API_MODE, registry=registry)
        if not (isinstance(cap_usd, (int, float)) and cap_usd > 0):
            raise ApiStop("a paid step states its cap in USD")
        self.context, self.cap_usd, self.spent_usd = run_context, float(cap_usd), 0.0
        self.default_max = int(default_max_new_tokens or self.cfg["generation"]["decoding"]["max_new_tokens"])
        require_deprecation_reading(deprecation_checked)   # before the key is read
        key, self.key_source = (key_loader or resolve_key)()
        self._key = key
        try:
            self.client = client if client is not None else make_client(key)
            available = {m.id for m in self.client.models.list()}
        except ApiStop:
            raise
        except Exception as exc:  # noqa: BLE001 - an unreadable list stops the step
            raise ApiStop("the provider's live model list could not be read (%s)" % _scrub(type(exc).__name__, key))
        import model_registry
        status, resolved, _candidates = model_registry.resolve_model_id(self.alias, available)
        if status not in ACCEPTED_STATUS:
            raise ApiStop("model %s is %s on the provider's live list; the step stops for the operator (no swap)"
                          % (self.alias, status))
        self.status, self.live_id = status, resolved
        self.model_record = check_model_record(self.client, self.alias, deprecation_checked)
        self.deprecation_checked = deprecation_checked
        self.doc_id, self.calls = "", []

    def _mode(self, served):
        """The record's model_mode: the live id the alias resolved to, its status and the id the reply was served by."""
        return "live %s (%s); served %s" % (self.live_id, self.status, served if served else "none")

    def for_item(self, item_id):
        """The doc id the next calls' reply records carry."""
        self.doc_id = str(item_id)
        return self

    def _worst(self, prompt, allowance):
        return cost_of(self.alias, {"input_tokens": CharEngine().count(prompt), "output_tokens": allowance})

    def __call__(self, prompt, seed=None, max_new_tokens=None):
        return self.generate(prompt, seed=seed, max_new_tokens=max_new_tokens)

    def generate(self, prompt, seed=None, max_new_tokens=None):
        import reply_records
        allowance = int(max_new_tokens or self.default_max)
        worst = self._worst(prompt, allowance)
        if self.spent_usd + worst > self.cap_usd + 1e-9:
            raise ApiStop("cap: %.4f USD spent and this call's worst case %.4f USD would pass the %.2f USD cap"
                          % (self.spent_usd, worst, self.cap_usd))
        request = {"model": self.alias, "max_tokens": allowance,
                   "messages": [{"role": "user", "content": str(prompt)}]}
        decoding = {"max_tokens": allowance, "seed": "not sent: the API takes no seed",
                    "answer_seed": "not sent: no prefill", "asked_answer_seed": seed,
                    "other_settings": "provider_default"}
        self.spent_usd += worst   # counted before the request, so an interrupted call stays counted
        try:
            reply = self.client.messages.create(**request)
        except Exception as exc:  # noqa: BLE001 - recorded, scrubbed, then the step stops
            error = _scrub("%s: %s" % (type(exc).__name__, exc), self._key)
            call_id = reply_records.write(self.context, agent=AGENT, backend=BACKEND, model_id=self.alias,
                                          model_mode=self._mode(None), payload=str(prompt),
                                          payload_form="anthropic_messages_text", reply=None, ok=False,
                                          error=error, decoding=decoding, phase=PHASE, doc_id=self.doc_id)
            self.calls.append({"call_id": call_id, "ok": False, "cost_usd": round(worst, 6),
                               "cost_is": "worst case, the call failed", "alias": self.alias,
                               "live_model_id": self.live_id, "served_model_id": None})
            raise ApiStop("the provider call failed: " + error[:200]) from None
        usage, text = _usage(reply), _text(reply)
        stop_reason = getattr(reply, "stop_reason", None)
        cost = cost_of(self.alias, usage) if usage["input_tokens"] is not None else worst
        self.spent_usd += cost - worst
        new_tokens = usage["output_tokens"]
        if stop_reason == "max_tokens":
            new_tokens = max(int(new_tokens or 0), allowance)
        served = getattr(reply, "model", None)
        served = served if isinstance(served, str) and served else None
        call_id = reply_records.write(self.context, agent=AGENT, backend=BACKEND, model_id=self.alias,
                                      model_mode=self._mode(served), payload=str(prompt),
                                      payload_form="anthropic_messages_text", reply=text, ok=text is not None,
                                      error=None if text is not None else "reply not readable: %s" % stop_reason,
                                      decoding=decoding, phase=PHASE, doc_id=self.doc_id)
        self.calls.append({"call_id": call_id, "ok": text is not None, "stop_reason": stop_reason,
                           "input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"],
                           "cost_usd": round(cost, 6), "alias": self.alias, "live_model_id": self.live_id,
                           "served_model_id": served})
        return {"reply": text or "", "new_tokens": new_tokens}


# ---------------------------------------------------------------------------
# the spend store lines of the paid step


def _now():
    return datetime.now(timezone.utc).isoformat()


def intent_line(run_id, cap_usd, key_source, heading, run_folder, kind=SPEND_KIND):
    return {"event": "intent", "run_id": run_id, "cap_usd": round(float(cap_usd), 6), "kind": kind,
            "run_folder": str(run_folder), "key_source": key_source, "seckin_approved": {"heading": heading},
            "seckin_approved_heading": heading, "time_utc": _now()}


def close_line(run_id, spent_usd, key_source, heading, model, complete, kind=SPEND_KIND):
    return {"event": "close", "run_id": run_id, "spent_usd": round(float(spent_usd), 6), "kind": kind,
            "key_source": key_source, "seckin_approved": {"heading": heading}, "model": model,
            "complete": bool(complete), "time_utc": _now()}


def open_spend(store, run_id, cap_usd, key_source, heading, run_folder, kind=SPEND_KIND):
    """Under the store's lock: nothing handed back unappended (lead_may_spend), the cap fits the API ceiling
    (api_room; no ceiling line refuses), this heading approved no other run, then the intent line."""
    import cloud_reference_spend as spend
    if not (isinstance(heading, str) and heading.strip()):
        raise ApiStop("a paid step names the FOR_SECKIN heading of the operator's evet line")
    try:
        with spend.StoreLock(store):
            reason = spend.lead_may_spend(store)
            if reason:
                raise ApiStop(reason)
            room = spend.api_room(store, kind, cap_usd)
            if not room["ok"]:
                raise ApiStop(room["reason"])
            used = sorted({r.get("run_id") for r in spend.read(store) if r.get("run_id") != run_id and (
                (r.get("seckin_approved") or {}).get("heading") if isinstance(r.get("seckin_approved"), dict)
                else r.get("seckin_approved_heading")) == heading})
            if used:
                raise ApiStop("the FOR_SECKIN heading %r approved another run already; one evet approves one run"
                              % heading)
            line = intent_line(run_id, cap_usd, key_source, heading, run_folder, kind)
            spend.append(store, line)
    except spend.SpendStoreError as exc:
        raise ApiStop(str(exc)) from None
    return line


def close_spend(store, run_id, spent_usd, key_source, heading, model, complete, kind=SPEND_KIND):
    import cloud_reference_spend as spend
    line = close_line(run_id, spent_usd, key_source, heading, model, complete, kind)
    spend.append(store, line)
    return line
