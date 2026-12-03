#!/usr/bin/env python3
"""Checks 730 to 765 (D-955, NEG-SYNTH-A): the synthetic generator's sealed pass, read and rated on the laptop.

Each proof is run as built (passes), neutralised (must fail), restored and run again (passes), on fixtures only: a
fake model, a fake sealed cache, the invented cards of tools/neg_synth_checks.py, temporary folders outside the
repository. No model is loaded, nothing is downloaded, no network, no real item.

- 730 round_trip: tools/neg_synth_gen.py build-pass renders each brief on the laptop into a `neg-synth-gen-pass-v1`
  file the sealer's own reader (replay_prompts.load_prompts) counts; the replay pass's own `main` hands it to
  neg_synth_gen_pass.run (a fake model, a fake sealed cache), which leaves one reply record per prompt as the
  runner's replay_observation counts them and prints counts only; read-pass writes the prompt and reply files that
  `neg_synth.py assemble` reads, and assemble accepts them. Neutralised: the replay dispatch no longer
  recognises the file;
- 731 generator_blind: the generator sees structure only: every prompt is the card's brief byte for byte, the file
  carries no key of a card's hidden part, a label or a key at any depth (refused at any depth), a card of another
  set, too few cards or a count above the draw refuse the build, and the pre-registration is named by its SHA-256.
  Neutralised: the hidden-field refusal;
- 732 model_and_decoding: the generator comes from the sealed cache alone (not sealed or not loadable passed over
  and counted, other terms refused, a Qwen, Granite or dated candidate refused through
  neg_synth.check_generator) and decodes under the frozen policy read at call time (DECODING-A): the kwargs reach
  generate, the policy's status, source and digest are recorded, a policy naming another family's stop set or a
  sampling one is refused. Neutralised: the family check; the stop-set refusal;
- 733 trial_declared: config/neg_synth.json declares the 24-item generation trial as one development set, marked,
  with its own seed range overlapping no other, never the pilot or the validation set and never scored; a
  second, a pilot-purposed, a stratified or a threshold-less declaration refuses. Neutralised: the declaration check;
- 734 first_pass_rate: the reporter counts per item validator pass and fail by reason over regeneration 0 only, prints
  the rate beside the pre-registered threshold, and holds no item id and no word of any reply. Neutralised: the
  validator.

Proofs 766 to 769 (D-1011, docs/loop/stages/GEN_FIX_PLAN_20261127.md sections 1.1 to 1.4; gate checks 767 to 770):
the per-slot mask of small mode, the revision call from a Python start, the Claude API generator's family guard
and its callable on a mocked client.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402
import neg_synth_checks as nsc  # noqa: E402
import neg_synth_gen as ngen  # noqa: E402
import neg_synth_gen_pass as gp  # noqa: E402
import neg_synth_small as nss  # noqa: E402
import neg_synth_label_pass as lp  # noqa: E402
import replay_prompts  # noqa: E402

CFG = nsc.CFG
CFG2 = ns.load_config(ns.CONFIG_V2_PATH)
SET = CFG["generation"]["trial"]["set"]
PREREG = ROOT / "docs" / "loop" / "stages" / "BETA_PREREG.md"
FIRST = CFG["generation"]["generator_candidates"][0]
SEALED = {"sealed": True, "revision": "f" * 40, "terms": "apache-2.0", "loadable": True, "model_type": "olmo2"}


def _card(seed):
    c = nsc._card(seed)
    c["set"] = SET
    return c


def _cards():
    return [_card(s) for s in nsc.SEEDS]


def _fake_info(table):
    return lambda repo: table.get(repo, {"sealed": False})


def fake_generate(cards, replies=None):
    """A fake model: the fixture's well-formed reply to each card's own brief (or `replies[item id]` text)."""
    table = {}
    for c in cards:
        text = (replies or {}).get(c["item_id"])
        table[ns.brief_of(c, CFG)] = text if text is not None else json.dumps(nsc.fixture_reply(c))

    def generate(prompt):
        reply = table[prompt]
        return {"reply": reply, "prompt_tokens": len(prompt.split()), "new_tokens": len(reply.split())}
    return generate


def build(cards, out, count=None):
    return ngen.build_pass(cards, PREREG, out, CFG, len(cards) if count is None else count)


def run_pass(prompts_path, evidence_root, generate, info=None, policy=None):
    """replay_prompts.main on the file (as the runner's replay pass calls it), then the folder archived as the
    controller collects it. Returns (exit code, archive path, pass folder, stdout)."""
    out = Path(evidence_root) / "evidence" / "b1" / "gen"
    buf = io.StringIO()
    with patch.object(gp, "hf_generate", lambda *a: generate), \
            patch.object(lp, "sealed_info", info or _fake_info({FIRST: SEALED})), \
            contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        code = replay_prompts.main(["run", "--prompts", str(prompts_path), "--out", str(out), "--paths", "sdpa"])
    archive = Path(evidence_root) / "collected_evidence.tar.gz"
    if out.is_dir():
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(Path(evidence_root) / "evidence", arcname="evidence")
    return code, archive, out, buf.getvalue()


def _attempt(fn):
    try:
        fn()
        return "ok"
    except ValueError:
        return "refused"


# ---------------------------------------------------------------------------
# 730


def observe_round_trip():
    import ordinary_final_run as runner
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = _cards()
        prompts_path = tmp / "work" / "gen_pass_prompts.json"
        value = build(cards, prompts_path)
        counted = len(replay_prompts.load_prompts(prompts_path))
        code, archive, folder, stdout = run_pass(prompts_path, tmp / "run", fake_generate(cards))
        seen = runner.replay_observation(folder, value["prompt_count"], ["sdpa"])
        record = ngen.read_pass(prompts_path, archive, tmp / "read")
        accepted = 0
        for c in cards:
            card_file = tmp / (c["item_id"] + ".card.json")
            ns._write_json(card_file, c)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                ns.main(["assemble", "--set", SET, "--card", str(card_file),
                         "--prompt", str(tmp / "read" / (c["item_id"] + ".prompt.md")),
                         "--reply", str(tmp / "read" / (c["item_id"] + ".reply.txt")),
                         "--set-dir", str(tmp / "sets" / SET), "--generator-family", record["assemble"]["generator_family"],
                         "--model-id", record["assemble"]["model_id"], "--decoding", record["assemble"]["decoding"]])
            accepted += buf.getvalue().startswith("accepted")
        leaked = [c["item_id"] for c in cards if c["item_id"] in stdout]
        return {"exit": code, "sealer_count_equal": counted == value["prompt_count"],
                "one_record_a_prompt": seen["reply_records"] == seen["items"] and seen["summary_written"],
                "model": record["model_id"], "family": record["family"], "accepted": accepted,
                "stdout_has_no_item_id": not leaked, "items": len(record["items"])}


def expected_round_trip():
    return {"exit": 0, "sealer_count_equal": True, "one_record_a_prompt": True, "model": FIRST, "family": "olmo",
            "accepted": 3, "stdout_has_no_item_id": True, "items": 3}


def neutralise_round_trip():
    return patch.object(replay_prompts, "is_neg_synth_gen", lambda path: False)


# ---------------------------------------------------------------------------
# 731


def observe_generator_blind():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = _cards()
        value = build(cards, tmp / "p.json")
        by_item = {c["item_id"]: c for c in cards}
        out = {"brief_exact": all(p["prompt"] == ns.brief_of(by_item[p["item_id"]], CFG) for p in value["prompts"]),
               "no_hidden_string": not any(s in json.dumps(value) for c in cards
                                           for s in (c["hidden"]["persona"], c["sampler_sha256"], "declared_key")),
               "prereg_named": value["prereg_sha256"] == ngen._lf_sha(PREREG), "trial": value["trial"] is True}

        def with_key(key, deep):
            v = copy.deepcopy(value)
            (v["prompts"][0] if deep else v)[key] = "x"
            return _attempt(lambda: gp.check_no_hidden(v))
        out["clean"] = _attempt(lambda: gp.check_file(copy.deepcopy(value)))
        out["closed_form"] = _attempt(lambda: gp.check_file(dict(copy.deepcopy(value), stance="x")))
        out["hidden_top"] = with_key("hidden", False)
        out["label_deep"] = with_key("stance", True)
        out["key_deep"] = with_key("declared_key", True)
        other = dict(cards[0], set="dev_1")
        out["other_set"] = _attempt(lambda: build([other] + cards[1:], tmp / "q.json"))
        out["too_few"] = _attempt(lambda: build(cards, tmp / "r.json", count=4))
        out["above_draw"] = _attempt(lambda: build(cards, tmp / "s.json", count=49))
        bad = copy.deepcopy(value)
        bad["prereg_sha256"] = "x"
        out["prereg_unnamed"] = _attempt(lambda: gp.check_file(bad))
        return out


def expected_generator_blind():
    return {"brief_exact": True, "no_hidden_string": True, "prereg_named": True, "trial": True, "clean": "ok", "closed_form": "refused",
            "hidden_top": "refused", "label_deep": "refused", "key_deep": "refused", "other_set": "refused",
            "too_few": "refused", "above_draw": "refused", "prereg_unnamed": "refused"}


def neutralise_generator_blind():
    return patch.object(gp, "check_no_hidden", lambda value: None)


# ---------------------------------------------------------------------------
# 732


def _policy(kwargs, status="new"):
    return lambda backend: {"backend": backend, "status": status, "source": "fixture", "sha256": "a" * 64,
                            "kwargs": dict(kwargs)}


def observe_model_and_decoding():
    import decoding_policy
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = _cards()
        value = build(cards, tmp / "p.json")

        def resolved(table):
            try:
                r = gp.resolve(value, _fake_info(table))
                return {"model": r["model_id"], "passed_over": r["passed_over"]}
            except ValueError:
                return "refused"
        second = CFG["generation"]["generator_candidates"][1]
        out["first_sealed"] = resolved({FIRST: SEALED})
        out["second_after_first_passed_over"] = resolved({second: SEALED})
        out["none_sealed"] = resolved({})
        out["not_loadable"] = resolved({FIRST: dict(SEALED, loadable=False)})
        out["other_terms"] = resolved({FIRST: dict(SEALED, terms="llama3")})
        gen = value["generator"]
        for name, mid in (("qwen", "Qwen/Qwen2.5-7B-Instruct"), ("granite", "ibm-granite/granite-3.3-8b-instruct"),
                          ("dated", "allenai/olmo-instruct-20261101"), ("claude", "claude-olmo")):
            out[name] = _attempt(lambda mid=mid: gp.check_model(mid, gen))
        greedy = {"do_sample": False, "num_beams": 1, "use_cache": True}
        live = gp.frozen_decoding(gen)
        want = decoding_policy.policy(gen["decoding"]["policy_from"])
        out["policy_read_live"] = {"kwargs_equal": live["kwargs"] == want["kwargs"], "source": live["source"],
                                   "sha_equal": live["sha256"] == want["sha256"], "status": live["status"],
                                   "allowance": live["max_new_tokens"] == CFG["generation"]["decoding"]["max_new_tokens"]}
        out["foreign_stop_set"] = _attempt(lambda: gp.frozen_decoding(gen, _policy(dict(greedy, eos_token_id=[1]))))
        out["foreign_pad"] = _attempt(lambda: gp.frozen_decoding(gen, _policy(dict(greedy, pad_token_id=0))))
        out["sampling"] = _attempt(lambda: gp.frozen_decoding(gen, _policy(dict(greedy, do_sample=True))))
        out["beams"] = _attempt(lambda: gp.frozen_decoding(gen, _policy(dict(greedy, num_beams=4))))
        # the live policy's kwargs are recorded by the replay pass's own main; an injected one is recorded as given
        _code, archive, folder, _ = run_pass(tmp / "p.json", tmp / "run", fake_generate(cards))
        m = json.loads((folder / gp.MEASUREMENT_FILE).read_text(encoding="utf-8"))
        out["recorded"] = {"status": m["decoding"]["status"], "kwargs": m["decoding"]["kwargs"] == want["kwargs"],
                           "backend": m["decoding"]["backend"], "model": m["model_id"]}
        with patch.object(lp, "sealed_info", _fake_info({FIRST: SEALED})):
            gp.run(tmp / "p.json", tmp / "run2", policy=_policy(dict(greedy, use_cache=False), status="restored"),
                   generate=fake_generate(cards))
        m2 = json.loads((tmp / "run2" / gp.MEASUREMENT_FILE).read_text(encoding="utf-8"))
        out["policy_injected_is_recorded"] = {"status": m2["decoding"]["status"], "kwargs": m2["decoding"]["kwargs"]}
        out["no_typed_decoding_in_pass"] = not any(
            token in Path(gp.__file__).read_text(encoding="utf-8") for token in ("do_sample=False", "num_beams=1"))
    return out


def expected_model_and_decoding():
    olmo = CFG["generation"]["generator_candidates"][0]
    greedy = {"do_sample": False, "num_beams": 1, "use_cache": True}
    return {"first_sealed": {"model": olmo, "passed_over": {}},
            "second_after_first_passed_over": {"model": CFG["generation"]["generator_candidates"][1],
                                               "passed_over": {olmo: "not_sealed"}},
            "none_sealed": "refused", "not_loadable": "refused", "other_terms": "refused",
            "qwen": "refused", "granite": "refused", "dated": "refused", "claude": "refused",
            "policy_read_live": {"kwargs_equal": True, "source": "config/decoding_policy.json", "sha_equal": True,
                                 "status": "new", "allowance": True},
            "foreign_stop_set": "refused", "foreign_pad": "refused", "sampling": "refused", "beams": "refused",
            "recorded": {"status": "new", "kwargs": True, "backend": "qwen_local", "model": olmo},
            "policy_injected_is_recorded": {"status": "restored", "kwargs": dict(greedy, use_cache=False)},
            "no_typed_decoding_in_pass": True}


def neutralise_model_and_decoding():
    stack = contextlib.ExitStack()
    stack.enter_context(patch.object(ns, "check_generator",
                                     lambda family, model_id, cfg, mode=None, registry=None: (family, str(model_id))))
    real = gp.frozen_decoding

    def loose(generator, policy=None):
        import decoding_policy
        got = (policy or decoding_policy.policy)(generator["decoding"]["policy_from"])
        return {"status": got["status"], "source": got["source"], "sha256": got["sha256"],
                "backend": generator["decoding"]["policy_from"], "kwargs": dict(got["kwargs"]),
                "max_new_tokens": int(generator["decoding"]["max_new_tokens"])}
    stack.enter_context(patch.object(gp, "frozen_decoding", loose))
    return stack


# ---------------------------------------------------------------------------
# 733


def observe_trial_declared():
    def split_with(change):
        cfg = copy.deepcopy(CFG)
        change(cfg)
        return _attempt(lambda: ns.check_split(cfg))

    def trial_of(cfg):
        return next(s for s in cfg["split"]["sets"] if s.get("generation_trial"))

    def second(cfg):
        extra = dict(trial_of(cfg), name="gen_trial_2", offset=40000)
        cfg["split"]["sets"].append(extra)

    def as_pilot(cfg):
        trial_of(cfg)["purpose"] = "pilot"

    def stratified(cfg):
        trial_of(cfg)["strata"] = {"teams": 24}

    def no_threshold(cfg):
        del cfg["generation"]["trial"]["first_pass_threshold"]

    def scored(cfg):
        cfg["generation"]["trial"]["scored"] = True

    def overlap(cfg):
        trial_of(cfg)["offset"] = 20000

    def unnamed(cfg):
        cfg["generation"]["trial"]["set"] = "dev_1"

    def final_purpose(cfg):
        trial_of(cfg)["purpose"] = "final"
    s = trial_of(CFG)
    others = [x for x in CFG["split"]["sets"] if x is not s]
    spans = [(x["offset"], x["offset"] + x["drawn"]) for x in others]
    return {"declared": _attempt(lambda: ns.check_split(CFG)),
            "shape": [s["purpose"], s["target"], s["drawn"], s["generation_trial"], "tops_up" in s, "fix" in s,
                      "strata" in s],
            "own_range": all(s["offset"] + s["drawn"] <= a or s["offset"] >= b for a, b in spans),
            "threshold": [CFG["generation"]["trial"]["first_pass_threshold"], CFG["generation"]["trial"]["scored"]],
            "second": split_with(second), "as_pilot": split_with(as_pilot), "stratified": split_with(stratified),
            "no_threshold": split_with(no_threshold), "scored": split_with(scored), "overlap": split_with(overlap),
            "unnamed": split_with(unnamed), "final_purpose": split_with(final_purpose),
            "drawn_seeds": len(ns.seeds_for(CFG, SET, 1000))}


def expected_trial_declared():
    return {"declared": "ok", "shape": ["development", 24, 48, True, False, False, False], "own_range": True,
            "threshold": [0.7, False], "second": "refused", "as_pilot": "refused", "stratified": "refused",
            "no_threshold": "refused", "scored": "refused", "overlap": "refused", "unnamed": "refused",
            "final_purpose": "refused", "drawn_seeds": 48}


def neutralise_trial_declared():
    return patch.object(ns, "check_trial", lambda cfg, sets: None)


# ---------------------------------------------------------------------------
# 734


def observe_first_pass_rate():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = _cards()
        by_item = {c["item_id"]: c for c in cards}
        good = json.dumps(nsc.fixture_reply(cards[0]))
        bracket = nsc.fixture_reply(cards[1])
        first_slot = next(iter(bracket["statements"]))
        bracket["statements"][first_slot]["in_favour"] = "[" + bracket["statements"][first_slot]["in_favour"] + "]"
        replies = {cards[0]["item_id"]: good, cards[1]["item_id"]: json.dumps(bracket),
                   cards[2]["item_id"]: good[: len(good) // 2]}
        prompts_path = tmp / "p.json"
        build(cards, prompts_path)
        _code, archive, _folder, _ = run_pass(prompts_path, tmp / "run", fake_generate(cards, replies))
        ngen.read_pass(prompts_path, archive, tmp / "read")
        rate = ngen.first_pass_rate(by_item, tmp / "read", CFG)
        text = json.dumps(rate)
        words = {w for r in replies.values() for w in r.split() if len(w) > 5}
        # a record whose items are all regeneration 1 counts none; a rate at the threshold is met
        record_file = tmp / "read" / ngen.RECORD_NAME
        record = json.loads(record_file.read_text(encoding="utf-8"))
        record["items"][1]["regeneration"] = 1
        record["items"][2]["regeneration"] = 1
        record_file.write_text(json.dumps(record), encoding="utf-8")
        only_first = ngen.first_pass_rate(by_item, tmp / "read", CFG)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = ngen.main(["rate", "--read", str(tmp / "read"), "--keys", str(_keys(tmp, cards))])
        return {"items": rate["items"], "passed": rate["passed"], "failed": rate["failed"], "rate": rate["rate"],
                "threshold": rate["threshold"], "meets": rate["meets_threshold"],
                "reasons": sorted(rate["by_reason"]), "no_item_id": not any(i in text for i in by_item),
                "no_reply_word": not any(w in text for w in words),
                "first_only": [only_first["items"], only_first["passed"], only_first["regenerations_excluded"],
                               only_first["meets_threshold"]],
                "printed_rate": "= 1.00" in buf.getvalue() and "met" in buf.getvalue() and code == 0,
                "printed_no_id": not any(i in buf.getvalue() for i in by_item)}


def _keys(tmp, cards):
    folder = Path(tmp) / "keys"
    folder.mkdir(exist_ok=True)
    for c in cards:
        ns._write_json(folder / (c["item_id"] + ".card.json"), c)
    return folder


def expected_first_pass_rate():
    return {"items": 3, "passed": 1, "failed": 2, "rate": 0.3333, "threshold": 0.7, "meets": False,
            "reasons": ["bracket", "reply_form:no_json_object"], "no_item_id": True, "no_reply_word": True,
            "first_only": [1, 1, 2, True], "printed_rate": True, "printed_no_id": True}


def neutralise_first_pass_rate():
    return patch.object(ns, "validate", lambda card, reply, cfg=None: ([], {}))


# ---------------------------------------------------------------------------
# 735 to 738 (D-999 steps 2 to 5): the generator's small-call mode, its retry count, the unchanged one-call mode
# and the option-mark boundary. A fake model that reads only the prompt it is handed.


SINGLE_GOLDEN = {"prompts_sha256": "79652ebd6eafb5f2e86860fd2744a4c1a008a80c57d58c2a7a1de397b0dea6e2",
                 "prompt_file_sha256": "6c1bc8862558fba6b25553f7e5ac2d59f537a17fd9a2bc651c3b3ead52820157"}
# The prereg as it stood at a1fbded3, when SINGLE_GOLDEN was set, committed with LF bytes so the golden no longer
# moves with the live prereg (the rented gate's checkout has no history). The live prereg stays proven in 731.
OLD_PREREG = ROOT / "tools" / "neg_synth_gen_old_prereg.md"
OLD_PREREG_SHA256 = "c8381696331369b547dde382efb009091400c8ba9f021bd801ca6e4d424d721c"


def _small_cfg(mode="small_calls", retries=1):
    cfg = copy.deepcopy(CFG)
    cfg["generation"]["call_mode"] = mode
    cfg["generation"]["small_calls"]["retries_per_field"] = retries
    return cfg


def revision_start_of(prompt):
    """The start a revision call (or its retry) asks for, read from its prompt, or None for another call."""
    import re
    if "Write a revised version of this one wording" not in prompt and \
            "The revision of this one wording needs to be written again" not in prompt:
        return None
    m = re.search(r'begin with exactly these words, unchanged and in the same order: "(.*?)"\.', prompt)
    return m.group(1) if m else None


def small_fake(card, bad_first=(), always_bad=()):
    """A fake model for small calls: it recognises each call from the text in its prompt (never an id) and answers
    in labelled lines from the fixture's well-formed reply. `bad_first`: statement variants (slot, variant) whose
    first answer holds a bracket; `always_bad`: variants whose every answer does."""
    fix, view = nsc.fixture_reply(card), ns.brief_view(card)
    lab = nss.load_small(CFG)["labels"]
    seen = {}

    def line(key, text):
        return "%s: %s" % (lab[key], text)

    def statement(x, asked):
        out = []
        for v in asked:
            n = seen.get((x["slot"], v), 0)
            seen[(x["slot"], v)] = n + 1
            bad = (x["slot"], v) in always_bad or ((x["slot"], v) in bad_first and n == 0)
            text = fix["statements"][x["slot"]][v]
            out.append(line(v, "[broken] " + text if bad else text))
        return "\n".join(out)

    def generate(prompt):
        if "Write a short title for each of" in prompt:
            return "Here you are.\n" + "\n".join(line("title", fix["titles"][a]) for a in view["titles"])
        if "Write its full text" in prompt:
            a = next(a for a in view["articles"] if a["agreed"] and '"%s"' % fix["titles"][a["id"]] in prompt)
            return line("text", fix["articles"][a["id"]]["agreed_text"])
        if "Write one lead-in sentence" in prompt:
            a = next(a for a in view["articles"] if not a["agreed"] and '"%s"' % fix["titles"][a["id"]] in prompt)
            body = fix["articles"][a["id"]]
            return "\n".join([line("chapeau", body["chapeau"])] +
                             [line("wording", body["wordings"][x]["wording"]) for x in a["slots"]])
        start = revision_start_of(prompt)
        if start is not None:   # a revision call (D-1011): the fixture's revision of the wording it starts
            got = [w["revision"] for a in view["articles"] if not a["agreed"]
                   for w in fix["articles"][a["id"]]["wordings"].values() if w["wording"].startswith(start + " ")]
            return line("revision", got[0]) if got else "nothing"
        x = next(x for x in view["statements"] if x["party"] in prompt and "round %d " % x["round"] in prompt
                 and nss._reference(view, fix, x) in prompt)
        if "Form to fill:" in prompt:
            form = prompt.split("Form to fill:")[1]
            return statement(x, [k for k in nss.VARIANT_LABELS if lab[k] + ":" in form])
        return statement(x, nss.VARIANT_LABELS)

    return generate


def _small_item(retries=1, **fake):
    card = _card(nsc.SEEDS[0])
    model = small_fake(card, **fake)
    calls = []

    def spy(prompt):
        calls.append(prompt)
        return model(prompt)
    reply, record = nss.generate_item(card, _small_cfg(retries=retries), spy)
    return card, reply, record, calls


def observe_small_calls():
    card, reply, record, calls = _small_item()
    view = ns.brief_view(card)
    problems, build = ns.validate(card, reply, CFG)
    # D-1011: one call per open slot's revision beside the titles, the articles and the statements
    want = 1 + len(view["articles"]) + len(view["statements"]) + sum(
        len(a["slots"]) for a in view["articles"] if not a["agreed"])
    return {"valid": problems == [] and build is not None, "reply_equals_fixture": reply == nsc.fixture_reply(card),
            "calls": record["calls"] == want == len(calls), "no_retry": record["retries"] == 0,
            "kinds": sorted(record["calls_by_kind"]),
            "no_id_in_a_prompt": not any(ns._SLOT_ID.search(p.replace(nss.load_small(CFG)["rules"], ""))
                                         for p in calls),
            "largest_in_record": record["largest_prompt_chars"] == max(len(p) for p in calls)}


def expected_small_calls():
    return {"valid": True, "reply_equals_fixture": True, "calls": True, "no_retry": True,
            "kinds": ["agreed", "article", "revision", "statement", "titles"], "no_id_in_a_prompt": True,
            "largest_in_record": True}


def neutralise_small_calls():
    return patch.object(nss, "parse_lines", lambda text, labels: [])


def observe_single_identical():
    cards = _cards()
    prompts = [ns.brief_of(c, CFG) for c in cards]
    with tempfile.TemporaryDirectory() as tmp, patch.object(gp, "_now", lambda: "2026-01-01T00:00:00+0000"):
        out = Path(tmp) / "p.json"
        ngen.build_pass(cards, OLD_PREREG, out, CFG, len(cards))
        file_sha = hashlib.sha256(out.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        prereg_named = json.loads(out.read_text(encoding="utf-8")).get("prereg_sha256") == OLD_PREREG_SHA256
        refused =_attempt(lambda: ngen.build_pass(cards, PREREG, Path(tmp) / "q.json", CFG, 1, "first"))
    absent = copy.deepcopy(CFG)
    absent["generation"].pop("call_mode", None)
    return {"mode_declared": CFG["generation"]["call_mode"], "absent_is_single": nss.call_mode(absent) == "single",
            "same_prompts": hashlib.sha256("\n--\n".join(prompts).encode()).hexdigest()
            == SINGLE_GOLDEN["prompts_sha256"],
            "same_prompt_file": file_sha == SINGLE_GOLDEN["prompt_file_sha256"],
            "old_prereg_named": prereg_named,
            "stage_refused_in_single": refused,
            "bad_mode_refused": _attempt(lambda: nss.call_mode({"generation": {"call_mode": "many"}}))}


def expected_single_identical():
    return {"mode_declared": "single", "absent_is_single": True, "same_prompts": True, "same_prompt_file": True, "old_prereg_named": True,
            "stage_refused_in_single": "refused", "bad_mode_refused": "refused"}


def neutralise_single_identical():
    real = ns.render_prompt
    return patch.object(ns, "render_prompt", lambda view, gen, cfg: real(view, gen, cfg) + " ")


def observe_retry_recorded():
    slot = ns.brief_view(_card(nsc.SEEDS[0]))["statements"][0]["slot"]
    card, once, rec_once, calls_once = _small_item(bad_first={(slot, "against")})
    _c, never, rec_never, _x = _small_item(retries=0, bad_first={(slot, "against")})
    _c, stuck, rec_stuck, _y = _small_item(always_bad={(slot, "against")})
    broke = lambda r: any(p.startswith("bracket:statement") for p in ns.reply_problems(card, r, CFG))  # noqa: E731
    return {"retried_once": rec_once["retries"] == 1 and rec_once["retries_by_kind"] == {"retry_statement": 1},
            "retry_fixed_it": ns.validate(card, once, CFG)[0] == [],
            "retry_prompt_asks_one_label": "AGAINST: ..." in calls_once[-1] and "FIRM LIMIT: ..." not in calls_once[-1],
            "retry_counted_as_call": rec_once["calls_by_kind"].get("retry_statement") == 1,
            "limit_recorded": rec_once["retries_per_field_limit"] == 1,
            "zero_means_none": rec_never["retries"] == 0 and broke(never),
            "limit_holds": rec_stuck["retries"] == 1 and broke(stuck)}


def expected_retry_recorded():
    return {"retried_once": True, "retry_fixed_it": True, "retry_prompt_asks_one_label": True,
            "retry_counted_as_call": True, "limit_recorded": True, "zero_means_none": True, "limit_holds": True}


def neutralise_retry_recorded():
    return patch.object(nss, "_retry_units", lambda problems: {})


def observe_option_mark_boundary():
    def marked(t):
        return "option_mark:x" in ns._text_problems("x", t, [1, 40], ns.option_mark_of(_small_cfg()))
    not_marks = ["Although the parties differ, they meet.", "The alter ego of the panel decides.",
                 "An optional annex may be added.", "Their altitude was fixed."]
    marks = ["Option 2: the parties pay.", "The alternative 3. holds.", "Alt. wording follows here.",
             "Take the option now.", "Both options remain open.", "Several alternatives are listed.",
             "The alts differ.", "Two alternatives follow."]
    return {"not_marks": [marked(t) for t in not_marks], "marks": [marked(t) for t in marks],
            "scorer_pattern_still_matches_prefix": bool(ns.sna._BRACKET_MARK.search("although"))}


def expected_option_mark_boundary():
    return {"not_marks": [False] * 4, "marks": [True] * 8, "scorer_pattern_still_matches_prefix": True}


def neutralise_option_mark_boundary():
    return patch.object(ns, "SMALL_OPTION_MARK", ns.sna._BRACKET_MARK)


# ---------------------------------------------------------------------------
# 739 to 745 (D-999, the rented pass in small-call mode): the pass drives generate_item, token counts and budget,
# allowances and the cap, the seed and the cut, the worked-example copy rule, the preflight, the staged smoke. A fake
# tokenizer and model only (no torch, no network); SmallEngine's own code runs, only the one `_run` is faked.


class FakeTok:
    """Whitespace-preserving fake tokenizer with a chat template that names the start marker."""

    def __init__(self, head="<|endoftext|><|user|>\n", template=None, bos=None):
        self.head = head
        self.chat_template = "<|endoftext|><|user|>\n{{ content }}\n<|assistant|>\n" if template is None else template
        self.bos_token, self.eos_token = bos, "<|endoftext|>"
        self.vocab, self.inv = {"<|endoftext|>": 1}, {1: "<|endoftext|>"}
        if bos:
            self.vocab[bos], self.inv[2] = 2, bos

    def apply_chat_template(self, messages, add_generation_prompt=True, tokenize=False, **_kw):
        return self.head + messages[0]["content"] + "\n<|assistant|>\n"

    def _split(self, text):
        import re
        return re.findall(r"<\|endoftext\|>|\s+|\S+", text)

    def __call__(self, text, add_special_tokens=True):
        ids = []
        for w in self._split(text):
            if w not in self.vocab:
                self.vocab[w] = len(self.vocab) + 2
                self.inv[self.vocab[w]] = w
            ids.append(self.vocab[w])
        return {"input_ids": ids}

    def convert_tokens_to_ids(self, token):
        return self.vocab.get(token)

    def decode(self, ids, skip_special_tokens=False):
        return "".join(self.inv[i] for i in ids if not (skip_special_tokens and i == 1))


class FakeModel:
    def __init__(self, positions=4096):
        from types import SimpleNamespace
        self.config = SimpleNamespace(max_position_embeddings=positions)


DECLARED_POSITIONS = nss.load_small(CFG)["limits"]["required_max_position_embeddings"]


class FakeEngine(gp.SmallEngine):
    """The real SmallEngine over a fake tokenizer and model; `_run` answers from the small fake of the card whose
    subject the prompt names, continuing after the seed. `cap(prompt)` true makes the reply run to the allowance."""

    def __init__(self, cards, tok=None, positions=4096, cap=None, gen_config=b'{"do_sample": false}', decorate=None,
                 fake=None):
        tok = tok or FakeTok()
        super().__init__(FakeModel(positions), tok, {"kwargs": {}, "max_new_tokens": 3072}, lambda: gen_config,
                         DECLARED_POSITIONS)
        self.models = {c["structure"]["subject"]: small_fake(c, **(fake or {}).get(c["item_id"], {})) for c in cards}
        self.cap, self.decorate, self.runs = cap, decorate, []

    def _run(self, ids, max_new_tokens):
        text = self.tok.decode(ids)
        prompt, _, seed = text[len(self.tok.head):].partition("\n<|assistant|>\n")
        self.runs.append({"prompt": prompt, "seed": seed, "max_new_tokens": max_new_tokens, "text": text})
        answer = next(m for subject, m in self.models.items() if subject in prompt)(prompt)
        if self.decorate:
            answer = self.decorate(prompt, answer)
        at = answer.find(seed) if seed else 0
        rest = answer[at + len(seed):] if at >= 0 else answer
        new = self.tok(rest)["input_ids"]
        if self.cap and self.cap(prompt):
            new = (new * (max_new_tokens // max(len(new), 1) + 1))[:max_new_tokens]
        return new[:max_new_tokens]


def _small_file(tmp, cards, stage=None):
    out = Path(tmp) / "small_prompts.json"
    ngen.build_pass(cards, PREREG, out, _small_cfg(), len(cards), stage)
    return out


def _run_small_pass(tmp, prompts_path, engine, stage=None):
    out = Path(tmp) / "evidence" / "b1" / "gen"
    buf = io.StringIO()
    with patch.object(gp, "hf_generate_small", lambda *a: engine), \
            patch.object(lp, "sealed_info", _fake_info({FIRST: SEALED})), \
            contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        if stage is None:
            # the replay pass's main gives no stage argument and the sealed environment holds no SHIMMER_ variable
            with patch.dict(os.environ, {k: v for k, v in os.environ.items() if not k.startswith("SHIMMER_")},
                            clear=True):
                code = replay_prompts.main(["run", "--prompts", str(prompts_path), "--out", str(out), "--paths",
                                            "sdpa"])
            m = json.loads((out / gp.MEASUREMENT_FILE).read_text(encoding="utf-8"))
        else:
            out = Path(tmp) / ("evidence_" + stage)
            m = gp.run(prompts_path, out, stage=stage, generate=engine, info=_fake_info({FIRST: SEALED}),
                       policy=None)
            code = 0
    return code, out, m, buf.getvalue()


def _two_cards():
    return [_card(s) for s in nsc.SEEDS[:2]]


def observe_pass_small():
    cards = _two_cards()
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)
        value = gp.read_file(path)
        engine = FakeEngine(sorted(cards, key=lambda c: c["seed"]))
        code, out, m, printed = _run_small_pass(tmp, path, engine)
        files = list((out / "audit" / "model_replies").glob("*.json"))
        hidden = [k for k in ("hidden", "declared_key", "persona", "stances", "fates", "seed") if k in path.read_text()]
        calls = m["calls"]
        later = [r for r in engine.runs if "Write four versions" in r["prompt"]]
        small = nss.load_small(CFG)
        refs = [nss._reference(ns.brief_view(c), nsc.fixture_reply(c), x) for c in sorted(cards, key=lambda c: c["seed"])
                for x in ns.brief_view(c)["statements"]]
        return {"exit": code, "prompts": m["prompts"] == 2, "all_validated": m["validator_passed"] == 2,
                "no_hidden_in_file": hidden == [], "block_present": "small_calls" in value,
                "records_one_per_call": len(files) == len(calls) == m["prompts"] + m["derived"],
                "call_fields": all(set(c) >= {"kind", "prompt_tokens", "new_tokens", "at_allowance", "retry"} for c in calls),
                "tokens_counted": all(isinstance(c["prompt_tokens"], int) and c["prompt_tokens"] > 0 for c in calls),
                "later_calls_carry_earlier_replies": all(any(ref in r["prompt"] for r in later) for ref in refs),
                "counts_only": printed.count("TITLE") == 0 and "item_id" not in printed,
                "validator_on_view": ns.reply_problems(value["small_calls"]["items"][0]["card_view"],
                                                       nsc.fixture_reply(sorted(cards, key=lambda c: c["seed"])[0]), CFG) == [],
                "labels_renamed": "labels" not in value["small_calls"]["template"]
                and "line_labels" in value["small_calls"]["template"],
                "stage_default": m["stage"] == "all"}


def expected_pass_small():
    return {"exit": 0, "prompts": True, "all_validated": True, "no_hidden_in_file": True, "block_present": True,
            "records_one_per_call": True, "call_fields": True, "tokens_counted": True,
            "later_calls_carry_earlier_replies": True, "counts_only": True, "validator_on_view": True,
            "labels_renamed": True, "stage_default": True}


def neutralise_pass_small():
    return patch.object(nss, "parse_lines", lambda text, labels, expect=None, paragraphs=None: [])


def _item_with(limits=None, **engine_kwargs):
    card = _card(nsc.SEEDS[0])
    engine = FakeEngine([card], **engine_kwargs)
    small = nss.load_small(CFG)
    if limits:
        small["limits"] = dict(small["limits"], **limits)
    reply, record = nss.generate_item(card, _small_cfg(), engine, small, engine)
    return card, engine, reply, record


def observe_token_budget():
    card, eng, reply, rec = _item_with()
    none_refused = not any(c.get("refused") for c in rec["call_log"])
    _c, eng2, reply2, rec2 = _item_with(limits={"context_limit_tokens": 40})
    refused = [c for c in rec2["call_log"] if c.get("refused")]
    return {"default_limit": nss.load_small(CFG)["limits"]["context_limit_tokens"],
            "default_none_refused": none_refused and rec["failed_fields"] == {},
            "default_valid": ns.reply_problems(card, reply, CFG) == [],
            "refused_all": len(refused) == len(rec2["call_log"]) and len(refused) > 0,
            "refused_not_generated": eng2.runs == [],
            "refused_counted_failed": rec2["failed_fields"].get("budget_refused") == len(refused),
            "refused_still_logged_with_tokens": all(c["prompt_tokens"] and c["kind"] for c in refused),
            "failed_fields_stay_empty": ns.reply_problems(card, reply2, CFG) != [],
            "boundary": nss.over_budget(3000, 500, {"context_limit_tokens": 3500}) is False
            and nss.over_budget(3001, 500, {"context_limit_tokens": 3500}) is True}


def expected_token_budget():
    return {"default_limit": 3500, "default_none_refused": True, "default_valid": True, "refused_all": True,
            "refused_not_generated": True, "refused_counted_failed": True, "refused_still_logged_with_tokens": True,
            "failed_fields_stay_empty": True, "boundary": True}


def neutralise_token_budget():
    return patch.object(nss, "over_budget", lambda prompt_tokens, allowance, limits: False)


def observe_allowances():
    small, cfg = nss.load_small(CFG), CFG
    bands = cfg["generation"]["word_bands"]
    lim = small["limits"]

    def want(fields, lines):
        words = sum(bands[f][1] for f in fields)
        return int(-(-words * lim["tokens_per_word"] // 1)) + lines * lim["tokens_per_label"] + lim["margin_tokens"]
    stmt = nss.allowance_of(list(nss.VARIANT_LABELS), small, cfg)
    capped = lambda prompt: "Write four versions" in prompt  # noqa: E731
    card, eng, reply, rec = _item_with(cap=capped)
    cap_rows = [c for c in rec["call_log"] if c["at_allowance"]]
    sent = [r for r in eng.runs if "Write four versions" in r["prompt"]]
    return {"titles": nss.allowance_of(["title"] * 3, small, cfg) == want(["title"] * 3, 3),
            "statement": stmt == want(["statement"] * 4, 4),
            "article": nss.allowance_of(["chapeau", "wording", "revision"], small, cfg)
            == want(["chapeau", "wording", "revision"], 3),
            "allowance_reaches_engine": all(r["max_new_tokens"] == stmt for r in sent) and bool(sent),
            "cap_logged": len(cap_rows) > 0 and all(c["kind"] == "statement" for c in cap_rows),
            "cap_failed_last_field": rec["failed_fields"].get("at_allowance") == len(cap_rows),
            "cap_triggers_retry": rec["retries"] > 0}


def expected_allowances():
    return {"titles": True, "statement": True, "article": True, "allowance_reaches_engine": True, "cap_logged": True,
            "cap_failed_last_field": True, "cap_triggers_retry": True}


def neutralise_allowances():
    return patch.object(nss, "allowance_of", lambda expect, small, cfg: 10 ** 6)


def observe_seed_and_cut():
    small = nss.load_small(CFG)
    lab, par = small["labels"], small["limits"]["paragraphs"]
    remark = "TITLE: Alpha port\nTITLE: Beta lamps\nI hope this helps.\nTITLE: stray extra"
    two = nss.parse_lines(remark, lab, ["title", "title"], par)
    last_remark = nss.parse_lines("TITLE: Alpha port\nTITLE: Beta lamps\nThat is all, thanks.", lab,
                                  ["title", "title"], par)
    text = "TEXT: First paragraph here.\n\nSecond paragraph here.\n\nClosing remark paragraph."
    para = nss.parse_lines(text, lab, ["text"], par)
    card, eng, reply, rec = _item_with(decorate=lambda prompt, answer: answer + "\nI hope this helps, good luck.")
    seeds = {r["seed"] for r in eng.runs}
    return {"extra_label_dropped": two == [("title", "Alpha port"), ("title", "Beta lamps")],
            "remark_not_joined": last_remark[-1] == ("title", "Beta lamps"),
            "paragraph_cap": para == [("text", "First paragraph here.\n\nSecond paragraph here.")],
            "old_form_unchanged": nss.parse_lines(remark, lab)[-1][1].endswith("stray extra"),
            "seed_is_first_label": seeds <= {"TITLE:", "TEXT:", "LEAD-IN:", "REVISION:", "IN FAVOUR:"}
            and "TITLE:" in seeds and "LEAD-IN:" in seeds and "REVISION:" in seeds and "IN FAVOUR:" in seeds,
            "seed_after_assistant_start": all(r["text"].endswith("\n<|assistant|>\n" + r["seed"]) for r in eng.runs),
            "prompt_tokens_include_seed": all(c["prompt_tokens"] > 0 for c in rec["call_log"]),
            "closing_remarks_do_not_break": ns.reply_problems(card, reply, CFG) == []}


def expected_seed_and_cut():
    return {"extra_label_dropped": True, "remark_not_joined": True, "paragraph_cap": True, "old_form_unchanged": True,
            "seed_is_first_label": True, "seed_after_assistant_start": True, "prompt_tokens_include_seed": True,
            "closing_remarks_do_not_break": True}


def neutralise_seed_and_cut():
    real = nss.parse_lines
    return patch.object(nss, "parse_lines", lambda text, labels, expect=None, paragraphs=None: real(text, labels))


def observe_example_copy():
    small = nss.load_small(CFG)
    example = nss.parse_lines(small["examples"]["statement"], small["labels"])[0][1]
    words = example.split()
    copied = " ".join(w.upper() for w in words[:6])
    near = " ".join(words[:4]) + " something else entirely"
    card = _card(nsc.SEEDS[0])
    first_slot = ns.brief_view(card)["statements"][0]["slot"]
    seen = {"n": 0}

    def decorate(prompt, answer):
        if "Write four versions" in prompt and seen["n"] == 0:
            seen["n"] = 1
            lines = answer.split("\n")
            lines = [("IN FAVOUR: " + copied + " and the rest differs.") if l.startswith("IN FAVOUR:") else l
                     for l in lines]
            return "\n".join(lines)
        return answer
    c, eng, reply, rec = _item_with(decorate=decorate)
    return {"run_detected": nss.run_words(copied + " x", 5) & nss.run_words(example, 5) != set(),
            "four_words_pass": nss.run_words(near, 5) & nss.run_words(example, 5) == set(),
            "casefold": nss.run_words(copied, 5) == nss.run_words(" ".join(words[:6]).lower(), 5),
            "counted_as_reason": rec["failed_fields"] == {"example_copy": 1},
            "retried": rec["retries"] == 1 and rec["retries_by_kind"] == {"retry_statement": 1},
            "fixed_by_retry": ns.reply_problems(c, reply, CFG) == [], "slot_seen": bool(first_slot)}


def expected_example_copy():
    return {"run_detected": True, "four_words_pass": True, "casefold": True, "counted_as_reason": True,
            "retried": True, "fixed_by_retry": True, "slot_seen": True}


def neutralise_example_copy():
    return patch.object(nss, "run_words", lambda text, n: set())


def _preflight(**kw):
    return FakeEngine([_card(nsc.SEEDS[0])], **kw).preflight(["a prompt"], "TITLE:")


def observe_preflight():
    ok = _preflight(gen_config=b'{"a": 1}')
    bos = _preflight(tok=FakeTok(head="<s> ", template="{{ bos_token }}{{ content }}", bos="<s>"))
    changed = FakeEngine([_card(nsc.SEEDS[0])], gen_config=b'{"a": 2}').preflight(["p"], "")
    return {"positions_recorded": ok["max_position_embeddings"] == 4096,
            "config_hash_recorded": ok["generation_config_sha256"] == hashlib.sha256(b'{"a": 1}').hexdigest()
            and changed["generation_config_sha256"] != ok["generation_config_sha256"],
            "config_absent_refused": _attempt(lambda: FakeEngine([_card(nsc.SEEDS[0])], gen_config=None)
                                              .preflight(["p"], "")),
            "marker_read_from_template": (ok["start_marker"], ok["start_marker_source"])
            == ("<|endoftext|>", "template_literal"),
            "bos_template": (bos["start_marker"], bos["start_marker_source"]) == ("<s>", "template_bos_token"),
            "wrong_positions_refused": _attempt(lambda: _preflight(positions=8192)),
            "double_marker_refused": _attempt(lambda: _preflight(tok=FakeTok(head="<|endoftext|><|endoftext|><|user|>\n"))),
            "no_marker_refused": _attempt(lambda: _preflight(tok=FakeTok(head="<|user|>\n", template="{{ content }}"))),
            "start_missing_refused": _attempt(lambda: _preflight(tok=FakeTok(head="<|user|>\n<|endoftext|>"))),
            "marker_alone_in_ids": FakeEngine([_card(nsc.SEEDS[0])]).ids("hello there", "TITLE:").count(1) == 1}


def expected_preflight():
    return {"positions_recorded": True, "config_hash_recorded": True, "config_absent_refused": "refused",
            "marker_read_from_template": True, "bos_template": True, "wrong_positions_refused": "refused",
            "double_marker_refused": "refused", "no_marker_refused": "refused", "start_missing_refused": "refused",
            "marker_alone_in_ids": True}


def neutralise_preflight():
    return patch.object(gp.SmallEngine, "ids", lambda self, prompt, seed="": self.encode(self.render(prompt) + seed))


def observe_stage():
    cards = _two_cards()   # distinct subjects, which the fake model dispatches on
    ordered = sorted(cards, key=lambda c: c["seed"])
    info = _fake_info({FIRST: SEALED})
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards, "first")
        (Path(tmp) / "r").mkdir()
        path_rest = _small_file(Path(tmp) / "r", cards, "rest")   # the second file, built at once, one per stage
        (Path(tmp) / "allfile").mkdir()
        path_all = _small_file(Path(tmp) / "allfile", cards)       # a file of every item: the argument slices it
        runs = {}

        def go(name, p=None, **kw):
            return gp.run(p or path, Path(tmp) / name, generate=FakeEngine(ordered), info=info, **kw)
        runs["file_default"] = go("a", stage="first")
        runs["rest_arg"] = go("b", path_all, stage="rest")
        wrong_file = _attempt(lambda: go("w", stage="rest"))
        with patch.dict(os.environ):
            os.environ.pop(gp.STAGE_ENV, None)
            runs["file_stage"] = go("n")
            runs["rest_file"] = go("m", path_rest)
        with patch.dict(os.environ, {gp.STAGE_ENV: "first"}):
            runs["env"] = go("c")
        with patch.dict(os.environ, {gp.STAGE_ENV: "rest"}):
            disagree = _attempt(lambda: go("h"))
            runs["arg_over_env"] = go("d", stage="first")
        runs["all"] = go("e", path_all, stage="all")
        bad = _attempt(lambda: go("f", stage="middle"))
        single_refused = _attempt(lambda: ngen.build_pass(cards, PREREG, Path(tmp) / "g.json", CFG, 2, "first"))
        ids = lambda m: [r["prompt_id"] for r in m["rows"] if not r.get("form")]  # noqa: E731
        first, rest = runs["file_default"], runs["rest_arg"]
        return {"first_runs_item_one": ids(first) == [ids(runs["all"])[0]] and first["prompts_run"] == 1
                and first["stage"] == "first",
                "first_writes_counts": all(isinstance(c["prompt_tokens"], int) for c in first["calls"])
                and first["validator_passed"] == 1 and first["prompts"] == 1,
                "rest_runs_the_others": ids(rest) == ids(runs["all"])[1:] and rest["prompts_run"] == 1,
                "union_is_every_item_once": ids(first) + ids(rest) == ids(runs["all"]) and len(set(ids(runs["all"]))) == 2,
                "env_fallback_when_it_agrees": runs["env"]["stage"] == "first",
                "env_disagreeing_refused": disagree,
                "no_argument_no_variable_takes_the_file_stage": runs["file_stage"]["stage"] == "first"
                and runs["rest_file"]["stage"] == "rest" and ids(runs["rest_file"]) == ids(runs["all"])[1:],
                "arg_over_env": runs["arg_over_env"]["stage"] == "first",
                "all_runs_all": runs["all"]["prompts_run"] == 2, "unknown_refused": bad,
                "stage_refused_in_single": single_refused, "other_stage_than_the_files_refused": wrong_file,
                "two_files_same_prompts_one_per_stage": [r["prompt_sha256"] for r in runs["rest_file"]["rows"]
                                                         if not r.get("form")]
                == [r["prompt_sha256"] for r in runs["all"]["rows"] if not r.get("form")][1:]
                and runs["rest_file"]["prompts_file_sha256"] != first["prompts_file_sha256"]}


def expected_stage():
    return {"first_runs_item_one": True, "first_writes_counts": True, "rest_runs_the_others": True,
            "union_is_every_item_once": True, "env_fallback_when_it_agrees": True,
            "env_disagreeing_refused": "refused", "no_argument_no_variable_takes_the_file_stage": True,
            "arg_over_env": True, "all_runs_all": True, "unknown_refused": "refused",
            "stage_refused_in_single": "refused", "other_stage_than_the_files_refused": "refused",
            "two_files_same_prompts_one_per_stage": True}


def neutralise_stage():
    return patch.object(gp, "STAGES", ("all",))


# ---------------------------------------------------------------------------
# 746 to 748 (D-999, the laptop reader of a small-call pass): read_pass holds every call to its digest and rebuilds
# the assembled reply per item, `measure` computes the pre-registered measures and the stop verdict from the read
# folder alone. Fake model and tokenizer only; the pass runs end to end through `_run_small` into evidence.

SMOKE_SEEDS = (424243, 424245, 424249, 424252, 424253, 424259)   # six distinct subjects, 380 expected fields in all


def _smoke_cards():
    return [_card(s) for s in SMOKE_SEEDS]


def _plan(cards, first=0, always=0):
    """Fake-model plan per item id: `first` statement fields in all (in seed order) whose first answer is bad and
    whose retry is good; the first `always` items hold one field whose every answer is bad."""
    plan, left = {}, first
    for i, c in enumerate(sorted(cards, key=lambda c: c["seed"])):
        view, bad = ns.brief_view(c), set()
        for x in view["statements"]:
            for v in nss.VARIANT_LABELS:
                if left > 0:
                    bad.add((x["slot"], v))
                    left -= 1
        kw = {"bad_first": bad}
        if i < always:
            kw["always_bad"] = {(view["statements"][-1]["slot"], "in_favour")}
        plan[c["item_id"]] = kw
    return plan


def _evidence(tmp, path, cards, name, run_stage=None, **engine_kw):
    """(evidence folder, measurement) of one fake small pass of the prompts file, into its own folder."""
    root = Path(tmp) / name
    root.mkdir()
    engine = FakeEngine(sorted(cards, key=lambda c: c["seed"]), **engine_kw)
    _code, out, m, _printed = _run_small_pass(root, path, engine, run_stage)
    return out, m


def _measured(tmp, path, out, name):
    ngen.read_pass(path, out, Path(tmp) / ("read_" + name))
    return ngen.measure([Path(tmp) / ("read_" + name)])


def _figures(m):
    return {k: m[k] for k in ("items", "complete", "fields_expected", "fields_first_pass", "field_first_pass",
                              "items_assembled", "verdict")}


def _copy_evidence(out, tmp, name):
    import shutil
    target = Path(tmp) / name
    shutil.copytree(out, target)
    return target


def _records(folder):
    files = sorted((Path(folder) / "audit" / "model_replies").glob("*.json"))
    return files, [json.loads(f.read_text(encoding="utf-8")) for f in files]


def observe_small_read():
    cards = _two_cards()
    ordered = sorted(cards, key=lambda c: c["seed"])
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)
        out, m = _evidence(tmp, path, cards, "a", fake=_plan(cards, first=2))
        record = ngen.read_pass(path, out, Path(tmp) / "read")
        read = Path(tmp) / "read"
        files, recs = _records(out)
        final0 = json.loads((read / (ordered[0]["item_id"] + ngen.REPLY_SUFFIX)).read_text(encoding="utf-8"))
        first0 = json.loads((read / (ordered[0]["item_id"] + ngen.FIRST_SUFFIX)).read_text(encoding="utf-8"))

        def refused_after(name, change):
            folder = _copy_evidence(out, tmp, "ev_" + name)
            fs, rs = _records(folder)
            change(folder, fs, rs)
            result = _attempt(lambda: ngen.read_pass(path, folder, Path(tmp) / ("read_" + name)))
            return result, not (Path(tmp) / ("read_" + name)).exists()

        def tamper(rewrite_sha):
            def change(folder, fs, rs):
                i = next(k for k, r in enumerate(rs) if ".c0" in r["doc_id"])
                rs[i]["reply"]["text"] += " tampered"
                if rewrite_sha:
                    rs[i]["reply"]["sha256"] = hashlib.sha256(rs[i]["reply"]["text"].encode("utf-8")).hexdigest()
                fs[i].write_text(json.dumps(rs[i]), encoding="utf-8")
            return change

        def tamper_first(folder, fs, rs):
            rs[0]["reply"]["text"] += " tampered"
            fs[0].write_text(json.dumps(rs[0]), encoding="utf-8")

        def extra(folder, fs, rs):
            (fs[0].with_name("999999_extra.json")).write_text(fs[1].read_text(encoding="utf-8"), encoding="utf-8")

        def missing(folder, fs, rs):
            fs[-1].rename(fs[-1].with_suffix(".bak"))

        def other_prompt(folder, fs, rs):
            i = next(k for k, r in enumerate(rs) if ".c0" in r["doc_id"])
            rs[i]["payload"]["sha256"] = "0" * 64
            fs[i].write_text(json.dumps(rs[i]), encoding="utf-8")
        return {"records_every_call": len(files) == len([c for c in m["calls"] if not c["refused"]])
                == len(record["calls"]) and m["derived"] == len(m["calls"]) - m["prompts"],
                "log_fields": all(set(c) >= set(ngen.CALL_KEYS) | {"item_id"} for c in record["calls"]),
                "retries_logged": sum(1 for c in record["calls"] if c["retry"]) == 1,
                "assembled_is_fixture": final0 == nsc.fixture_reply(ordered[0]),
                "first_holds_the_bad_field": first0 != final0 and "[broken]" in json.dumps(first0)
                and "[broken]" not in json.dumps(final0),
                "files": sorted(p.name for p in read.iterdir()) == sorted(
                    [c["item_id"] + suf for c in cards
                     for suf in (ngen.PROMPT_SUFFIX, ngen.REPLY_SUFFIX, ngen.FIRST_SUFFIX)] + [ngen.RECORD_NAME]),
                "mode_recorded": record["mode"] == "small_calls" and record["stage"] == "all",
                "tamper_refused": refused_after("t1", tamper(False)),
                "tamper_with_record_sha_refused": refused_after("t2", tamper(True)),
                "tamper_first_call_refused": refused_after("t3", tamper_first),
                "extra_record_refused": refused_after("t4", extra),
                "missing_record_refused": refused_after("t5", missing),
                "other_prompt_refused": refused_after("t6", other_prompt),
                "overwrite_refused": _attempt(lambda: ngen.read_pass(path, out, read)),
                "reread_equal": ngen.read_pass(path, out, Path(tmp) / "read_w")["items"] == record["items"]}


def expected_small_read():
    return {"records_every_call": True, "log_fields": True, "retries_logged": True, "assembled_is_fixture": True,
            "first_holds_the_bad_field": True, "files": True, "mode_recorded": True,
            "tamper_refused": ("refused", True), "tamper_with_record_sha_refused": ("refused", True),
            "tamper_first_call_refused": ("refused", True), "extra_record_refused": ("refused", True),
            "missing_record_refused": ("refused", True), "other_prompt_refused": ("refused", True),
            "overwrite_refused": "refused", "reread_equal": True}


def neutralise_small_read():
    return patch.object(ngen, "check_digest", lambda text, want, what: None)


def observe_small_measure():
    ordered = sorted(_two_cards(), key=lambda c: c["seed"])
    cards = ordered
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)
        # F1: five fields bad on the first call (four variants of one slot, one of the next), each slot fixed by one retry
        out, m = _evidence(tmp, path, cards, "f1", fake=_plan(cards, first=5))
        f1 = _measured(tmp, path, out, "f1")
        # F2: item 1 alone, every call refused for its size (the stage "first")
        f2_path = Path(tmp) / "first_prompts.json"
        real = nss.load_small

        def tiny(cfg):
            small = real(cfg)
            small["limits"] = dict(small["limits"], context_limit_tokens=40)
            return small
        with patch.object(nss, "load_small", tiny):
            ngen.build_pass(cards, PREREG, f2_path, _small_cfg(), 2, "first")
        out2, m2 = _evidence(tmp, f2_path, cards, "f2")
        f2 = _measured(tmp, f2_path, out2, "f2")
        # F3: the allowance reached on every statement call, and one worked-example copy
        example = nss.parse_lines(nss.load_small(CFG)["examples"]["statement"], nss.load_small(CFG)["labels"])[0][1]
        copied = " ".join(example.split()[:6])
        seen = {"n": 0}

        def decorate(prompt, answer):
            if "Write four versions" in prompt and seen["n"] == 0:
                seen["n"] = 1
                return "\n".join(("IN FAVOUR: " + copied + " and the rest differs.") if l.startswith("IN FAVOUR:")
                                 else l for l in answer.split("\n"))
            return answer
        one = cards[:1]
        path3 = _small_file(tmp, one)
        out3, m3 = _evidence(tmp, path3, one, "f3", cap=lambda prompt: "Write four versions" in prompt,
                             decorate=decorate)
        f3 = _measured(tmp, path3, out3, "f3")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = ngen.main(["measure", "--read", str(Path(tmp) / "read_f1"), "--out", str(Path(tmp) / "m.json")])
        printed, text = buf.getvalue(), json.dumps(f1)
        return {"f1": _figures(f1) | {"retries": f1["retries_by_kind"], "refused": f1["refused_calls"],
                                      "at_allowance": f1["calls_at_allowance"], "copies": f1["example_copies"]},
                "f2": _figures(f2) | {"all_refused": f2["refused_calls"] == f2["calls"] > 0,
                                      "stage": f2["stages"]},
                "f3": {"at_allowance": f3["calls_at_allowance"] > 0 and f3["calls_at_allowance"]
                       == sum(1 for c in m3["calls"] if c["at_allowance"]), "copies": f3["example_copies"],
                       "retries_equal_pass": f3["retries"] == sum(1 for c in m3["calls"] if c["retry"])},
                "printed_covers": "2 of 6 items read" in printed and "verdict: continue" in printed and code == 0,
                "no_id_no_text": not any(c["item_id"] in text + printed for c in cards)
                and "tampered" not in text and "[broken]" not in text + printed,
                "out_file": json.loads((Path(tmp) / "m.json").read_text(encoding="utf-8"))["verdict"] == "continue",
                "rate_refuses_small": _attempt(lambda: ngen.first_pass_rate(
                    {c["item_id"]: c for c in cards}, Path(tmp) / "read_f1", CFG))}


def expected_small_measure():
    return {"f1": {"items": 2, "complete": False, "fields_expected": 118, "fields_first_pass": 113,
                   "field_first_pass": 0.9576, "items_assembled": 2, "verdict": "continue",
                   "retries": {"retry_statement": 2}, "refused": 0, "at_allowance": 0, "copies": 0},
            "f2": {"items": 1, "complete": False, "fields_expected": 77, "fields_first_pass": 0,
                   "field_first_pass": 0.0, "items_assembled": 0,
                   "verdict": "stop: a call of item 1 was refused by the token limit", "all_refused": True,
                   "stage": ["first"]},
            "f3": {"at_allowance": True, "copies": 1, "retries_equal_pass": True},
            "printed_covers": True, "no_id_no_text": True, "out_file": True, "rate_refuses_small": "refused"}


def neutralise_small_measure():
    return patch.object(ngen, "failed_fields", lambda card_view, reply, cfg: (set(), 0))


def observe_small_stop_line():
    cards = _smoke_cards()
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)
        results = {}
        for name, plan in (("on_floor", _plan(cards, first=76)), ("under_floor", _plan(cards, first=77)),
                           ("three_items", _plan(cards, always=3)), ("two_items", _plan(cards, always=4))):
            out, _m = _evidence(tmp, path, cards, name, fake=plan)
            results[name] = _figures(_measured(tmp, path, out, name))
        # the same set read in the two stages of one rental (item 1, then the other five), pooled
        first_out, _a = _evidence(tmp, path, cards, "s1", run_stage="first", fake=_plan(cards, first=76))
        rest_out, _b = _evidence(tmp, path, cards, "s2", run_stage="rest", fake=_plan(cards, first=76))
        ngen.read_pass(path, first_out, Path(tmp) / "read_s1", "c" * 64)
        ngen.read_pass(path, rest_out, Path(tmp) / "read_s2", "c" * 64)
        only_first = ngen.measure([Path(tmp) / "read_s1"])
        pooled = ngen.measure([Path(tmp) / "read_s1", Path(tmp) / "read_s2"])
        results["stage_first_covers"] = [only_first["items"], only_first["verdict"], only_first["complete"]]
        results["stages_pooled"] = _figures(pooled) == results["on_floor"] | {"fields_first_pass": 304}
        results["units"] = [ngen.stop_verdict(304, 380, 6, 6, False), ngen.stop_verdict(303, 380, 6, 6, False),
                            ngen.stop_verdict(380, 380, 3, 6, False), ngen.stop_verdict(380, 380, 2, 6, False),
                            ngen.stop_verdict(0, 41, 0, 1, True)]
        return results


def expected_small_stop_line():
    base = {"items": 6, "complete": True, "fields_expected": 380}
    return {"on_floor": dict(base, fields_first_pass=304, field_first_pass=0.8, items_assembled=6,
                             verdict="continue"),
            "under_floor": dict(base, fields_first_pass=303, field_first_pass=0.7974, items_assembled=6,
                                verdict="stop: field-level first pass 0.7974 under 0.80"),
            "three_items": dict(base, fields_first_pass=377, field_first_pass=0.9921, items_assembled=3,
                                verdict="continue"),
            "two_items": dict(base, fields_first_pass=376, field_first_pass=0.9895, items_assembled=2,
                              verdict="stop: 2 of 6 items assembled, fewer than 3"),
            "stage_first_covers": [1, "continue", False], "stages_pooled": True,
            "units": ["continue", "stop: field-level first pass 0.7974 under 0.80", "continue",
                      "stop: 2 of 6 items assembled, fewer than 3",
                      "stop: a call of item 1 was refused by the token limit"]}


def neutralise_small_stop_line():
    return patch.multiple(ngen, FIELD_FLOOR=ngen.Fraction(0), ITEMS_MIN=0)


# ---------------------------------------------------------------------------
# 749 to 756 (D-999, the Opus review of ae9a4a8e: eight defects). Fixtures only, a fake model and tokenizer.

OLD_COMMIT = "aa6a4d6c"   # the code of attempt 4: the last commit before small calls

_OLD_RATER = r'''
import importlib.util, json, sys
root = sys.argv[1]
spec = importlib.util.spec_from_file_location("old_neg_synth", root + "/tools/neg_synth.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
cases = json.loads(sys.stdin.read())
out = [module.reply_problems(c["card"], c["reply"], c["cfg"]) for c in cases]
sys.stdout.write(json.dumps(out))
'''


def _archive_of(commit, folder):
    """The tools, scripts and config of one commit, extracted from `git archive` into an empty folder."""
    import subprocess
    data = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=tar", commit, "tools", "scripts", "config",
                           "benchmark/baselines"],
                          capture_output=True, check=True, timeout=300).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.endswith((".py", ".json")) and member.name.count("/") <= 2:
                tar.extract(member, folder)


def _rate_with_old_code(cases):
    import subprocess
    with tempfile.TemporaryDirectory() as old, tempfile.TemporaryDirectory() as scratch:
        _archive_of(OLD_COMMIT, old)
        script = Path(scratch) / "rate.py"
        script.write_text(_OLD_RATER, encoding="utf-8")
        got = subprocess.run([sys.executable, "-I", str(script), old], input=json.dumps(cases), capture_output=True,
                             text=True, check=True, timeout=300)
    return json.loads(got.stdout)


MARK_PHRASES = ["Both options remain open.", "Several alternatives are listed.", "The alts differ.",
                "Option 2: the parties pay.", "Although the parties differ, they meet.", "The alter ego decides.",
                "An optional annex may be added.", "Their altitude was fixed.", "Alt. wording follows here.",
                "Two alternatives follow."]


def _attempt4_shaped():
    """Attempt-4-shaped replies: the well-formed fixture reply of each card with one phrase added to one field,
    the field kind rotating through titles, the agreed text, the chapeau, a wording, a revision and a statement."""
    cases = []
    # Attempt 4 drew its cards before D-991's red-line rule existed: its cases are cards of a configuration that
    # declares none (v1), so the committed verdict fixture stays bound to them (D-1017; the rule is no part of
    # what this proof compares, and every v2 change is to red-line fields alone).
    v1 = {k: v for k, v in CFG.items() if k != "red_line_rule"}
    for card in [dict(ns.sample_card(s, v1, version="fixture"), set=SET) for s in nsc.SEEDS]:
        base = nsc.fixture_reply(card)
        cases.append({"card": card, "reply": base})
        for n, phrase in enumerate(MARK_PHRASES):
            reply = copy.deepcopy(base)
            view = ns.brief_view(card)
            open_art = [a for a in view["articles"] if not a["agreed"]][0]
            body = reply["articles"][open_art["id"]]
            slot = open_art["slots"][0]
            statement = reply["statements"][view["statements"][0]["slot"]]
            fields = [lambda: reply["titles"].__setitem__(next(iter(reply["titles"])), phrase),
                      lambda: body.__setitem__("chapeau", body["chapeau"] + " " + phrase),
                      lambda: body["wordings"][slot].__setitem__("wording", body["wordings"][slot]["wording"]
                                                                  + " " + phrase),
                      lambda: body["wordings"][slot].__setitem__("revision", body["wordings"][slot]["revision"]
                                                                  + " " + phrase),
                      lambda: statement.__setitem__("in_favour", statement["in_favour"] + " " + phrase)]
            fields[n % len(fields)]()
            cases.append({"card": card, "reply": reply})
    return cases


OLD_VERDICTS = ROOT / "tools" / "neg_synth_gen_old_verdicts.json"


def _cases_sha(cases):
    return hashlib.sha256(json.dumps([[c["card"], c["reply"]] for c in cases], sort_keys=True).encode()).hexdigest()


def _history_has_the_old_commit():
    import subprocess
    try:
        return subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", OLD_COMMIT + "^{commit}"],
                              capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def observe_single_mark_identical():
    """The verdicts of attempt 4's code (aa6a4d6c) are committed in tools/neg_synth_gen_old_verdicts.json, bound to
    the cases by a hash, so the proof runs everywhere (the rented gate's checkout has no history). Where the
    history holds the commit, the same code is also run from a git archive and must agree with the fixture."""
    cases = [dict(c, cfg=CFG) for c in _attempt4_shaped()]
    fixture = json.loads(OLD_VERDICTS.read_text(encoding="utf-8"))
    old = fixture["verdicts"]
    live = _rate_with_old_code(cases) if _history_has_the_old_commit() else None
    new = [ns.reply_problems(c["card"], c["reply"], CFG) for c in cases]
    small = [ns.reply_problems(c["card"], c["reply"], _small_cfg()) for c in cases]
    marked = lambda rows: sum(1 for r in rows if any(q.startswith("option_mark") for q in r))  # noqa: E731
    absent = copy.deepcopy(CFG)
    absent["generation"].pop("call_mode", None)
    return {"cases": len(cases), "fixture_bound_to_these_cases": fixture["cases_sha256"] == _cases_sha(cases)
            and fixture["commit"] == OLD_COMMIT, "archive_agrees_or_absent": live is None or live == old,
            "same_verdicts_as_attempt_4": new == old,
            "absent_mode_same": [ns.reply_problems(c["card"], c["reply"], absent) for c in cases] == old,
            "some_fail_on_the_option_mark": marked(old) > 0,
            "single_uses_the_scorer_pattern": ns.option_mark_of(CFG) is ns.sna._BRACKET_MARK
            and ns.option_mark_of(absent) is ns.sna._BRACKET_MARK,
            "small_mode_differs_on_the_prefix_words": marked(small) != marked(old),
            "small_is_never_stricter_on_a_word_the_scorer_passes": all(
                set(s) <= set(o) for s, o in zip(small, old))}


def expected_single_mark_identical():
    return {"cases": 33, "fixture_bound_to_these_cases": True, "archive_agrees_or_absent": True,
            "same_verdicts_as_attempt_4": True, "absent_mode_same": True,
            "some_fail_on_the_option_mark": True, "single_uses_the_scorer_pattern": True,
            "small_mode_differs_on_the_prefix_words": True,
            "small_is_never_stricter_on_a_word_the_scorer_passes": True}


def neutralise_single_mark_identical():
    return patch.object(ns, "option_mark_of", lambda cfg: ns.SMALL_OPTION_MARK)


def _article_with_slots(card, at_least=2):
    return next(a for a in ns.brief_view(card)["articles"] if not a["agreed"] and len(a["slots"]) >= at_least)


def _drop_line(text, label, nth=0):
    """The labelled-lines reply without the nth line that starts with the label."""
    lines, seen, out = text.split("\n"), -1, []
    for line in lines:
        if line.startswith(label + ":"):
            seen += 1
            if seen == nth:
                continue
        out.append(line)
    return "\n".join(out)


def observe_pairs_by_order():
    card = next(c for c in (_card(s) for s in nsc.SEEDS) if any(
        not a["agreed"] and len(a["slots"]) >= 2 for a in ns.brief_view(c)["articles"]))
    art = _article_with_slots(card)
    fix = nsc.fixture_reply(card)["articles"][art["id"]]
    lab = nss.load_small(CFG)["labels"]
    s1, s2 = art["slots"][0], art["slots"][1]
    title = nsc.fixture_reply(card)["titles"][art["id"]]

    def got(drop_label, nth):
        base, asked, view = small_fake(card), {"n": 0}, ns.brief_view(card)
        fixed = nsc.fixture_reply(card)
        s1_start = nss.revision_start(fix["wordings"][s1]["wording"], CFG)[1]

        def generate(prompt):
            if "Write four versions" in prompt:   # statements in order: a blank wording hides the slot from the fake
                x = view["statements"][asked["n"]]
                asked["n"] += 1
                return "\n".join("%s: %s" % (lab[v], fixed["statements"][x["slot"]][v]) for v in nss.VARIANT_LABELS)
            text = base(prompt)
            if drop_label == "wording" and "Write one lead-in sentence" in prompt and '"%s"' % title in prompt:
                return _drop_line(text, lab[drop_label], nth)
            if drop_label == "revision" and revision_start_of(prompt) == s1_start:
                return _drop_line(text, lab[drop_label], nth)   # D-1011: the revision is its own call
            return text
        reply, _rec = nss.generate_item(card, _small_cfg(retries=0), generate)
        return reply["articles"][art["id"]]["wordings"]
    no_rev = got("revision", 0)
    no_word = got("wording", 0)
    # D-1011: the article answer carries no REVISION line, so a missing wording has no anchor left: no line is
    # placed on a guess and every slot of the article fails (the rule of proof 758); a missing revision is its own
    # call's failed field and moves nothing.
    return {"missing_revision_slot1_failed": no_rev[s1]["revision"] == "" and no_rev[s1]["wording"]
            == fix["wordings"][s1]["wording"],
            "missing_revision_slot2_unshifted": no_rev[s2] == fix["wordings"][s2],
            "missing_wording_fails_every_slot": all(no_word[x] == {"wording": "", "revision": ""}
                                                    for x in art["slots"]),
            "no_wording_moves_to_another_slot": fix["wordings"][s2]["wording"] not in
            [no_word[x]["wording"] for x in art["slots"]],
            "pairs_in_order": nss._article_parts([("chapeau", "c"), ("wording", "a"), ("revision", "b"),
                                                  ("wording", "d"), ("revision", "e")], 2)
            == ("c", [("a", "b"), ("d", "e")])}


def expected_pairs_by_order():
    return {"missing_revision_slot1_failed": True, "missing_revision_slot2_unshifted": True,
            "missing_wording_fails_every_slot": True, "no_wording_moves_to_another_slot": True,
            "pairs_in_order": True}


def neutralise_pairs_by_order():
    def by_index(parsed, count):
        words = [v for k, v in parsed if k == "wording"]
        revs = [v for k, v in parsed if k == "revision"]
        chap = [v for k, v in parsed if k == "chapeau"]
        return (chap[0] if chap else ""), [(words[i] if i < len(words) else "", revs[i] if i < len(revs) else "")
                                           for i in range(count)]
    return patch.object(nss, "_article_parts", by_index)


def _old_parse_lines(text, labels, expect=None, paragraphs=None, loss=None):
    """parse_lines as ae9a4a8e had it: every declared label counts a place; a bare label's next line is lost
    under a paragraph allowance of one."""
    import re
    by_name = {v.upper(): k for k, v in labels.items()}
    head = re.compile(r"^[\s*#>\-]*(%s)\s*\**\s*:\s*\**\s*(.*)$" % "|".join(
        re.escape(n) for n in sorted(by_name, key=len, reverse=True)), re.I)
    out = []
    paragraphs = paragraphs or {}
    para, pending_blank, closed = 1, False, False
    for line in str(text).splitlines():
        m = head.match(line)
        if m:
            if expect is not None and len(out) >= len(expect):
                break
            out.append([by_name[m.group(1).upper()], m.group(2).strip()])
            para, pending_blank, closed = 1, False, False
            continue
        if not out or closed:
            continue
        if not line.strip():
            pending_blank = True
            continue
        sep = "\n"
        if pending_blank:
            para, pending_blank, sep = para + 1, False, "\n\n"
        cap = paragraphs.get(out[-1][0], 1)
        if para > cap:
            closed = True
        elif cap > 1:
            out[-1][1] += sep + line.strip()
    return [(k, v.strip()) for k, v in out]


def observe_parse_expected_only():
    lab = nss.load_small(CFG)["labels"]
    paras = nss.load_small(CFG)["limits"]["paragraphs"]
    lead, word, rev, text = lab["chapeau"], lab["wording"], lab["revision"], lab["text"]
    expect = ["chapeau", "wording", "revision"]
    lost = []
    stray = nss.parse_lines("%s: a\n%s: stray\nlost words\n%s: b\n%s: c" % (lead, lead, word, rev), lab, expect,
                            paras, lost)
    lost_text = []
    stray_text = nss.parse_lines("%s: a\n%s: not asked\n%s: b\n%s: c" % (lead, text, word, rev), lab, expect, paras,
                                 lost_text)
    bare = nss.parse_lines("**%s:**\n**First** line\n**%s:**\nSecond line" % (word, rev), lab,
                           ["wording", "revision"], paras)
    plain = nss.parse_lines("%s: a\n%s: b\n%s: c\nthanks" % (lead, word, rev), lab, expect, paras, [])
    cut = nss.parse_lines("%s: a\n%s: b\n%s: c\n%s: d" % (lead, word, rev, word), lab, expect, paras, [])

    def ask(reply):
        run = nss.Run(lambda prompt: reply, nss.load_small(CFG), CFG)
        run.ask("article", "p", expect)
        return dict(run.failures), (run.log[0].get("parse_loss"), run.losses)
    failures, entry_loss = ask("%s: a\n%s: stray\n%s: b\n%s: c" % (lead, lead, word, rev))
    return {"stray_label_uses_no_place": stray == [("chapeau", "a"), ("wording", "b"), ("revision", "c")]
            and lost == ["stray_label"],
            "unasked_label_uses_no_place": stray_text == [("chapeau", "a"), ("wording", "b"), ("revision", "c")]
            and lost_text == ["stray_label"],
            "bare_label_takes_next_line": bare == [("wording", "First line"), ("revision", "Second line")],
            "closing_remark_still_dropped": plain == [("chapeau", "a"), ("wording", "b"), ("revision", "c")],
            "extra_expected_label_ends_reading": cut == plain,
            "parse_loss_is_its_own_reason": failures == {} and entry_loss == (1, 1)}


def expected_parse_expected_only():
    return {"stray_label_uses_no_place": True, "unasked_label_uses_no_place": True, "bare_label_takes_next_line": True,
            "closing_remark_still_dropped": True, "extra_expected_label_ends_reading": True,
            "parse_loss_is_its_own_reason": True}


def neutralise_parse_expected_only():
    return patch.object(nss, "parse_lines", _old_parse_lines)


def observe_statement_follows_wording():
    card = next(c for c in (_card(s) for s in nsc.SEEDS) if _article_with_slots(c, 1))
    art = _article_with_slots(card, 1)
    slot = art["slots"][0]
    view = ns.brief_view(card)
    fix, other = nsc.fixture_reply(card), nsc.fixture_reply(card, salt="y")
    lab = nss.load_small(CFG)["labels"]
    title = fix["titles"][art["id"]]
    base = small_fake(card)
    new = other["articles"][art["id"]]["wordings"][slot]
    fix_wording = fix["articles"][art["id"]]["wordings"][slot]["wording"]
    first = {"done": False}
    prompts = []

    def generate(prompt):
        prompts.append(prompt)
        if "Write one lead-in sentence" in prompt and '"%s"' % title in prompt and not first["done"]:
            first["done"] = True
            text = base(prompt)
            return text.replace(lab["wording"] + ": ", lab["wording"] + ": [broken] ", 1)
        if "Form to fill:" in prompt and "Write four versions" not in prompt and lab["wording"] + ":" in \
                prompt.split("Form to fill:")[1]:
            return "%s: %s" % (lab["wording"], new["wording"])
        if revision_start_of(prompt) is not None and new["wording"].startswith(revision_start_of(prompt) + " "):
            return "%s: %s" % (lab["revision"], new["revision"])   # D-1011: asked again from the new wording
        # the fake finds a statement's slot from the reference text: hand it the fixture's wording back
        return base(prompt.replace("[broken] ", "").replace(new["wording"], fix_wording))
    reply, record = nss.generate_item(card, _small_cfg(retries=1), generate)
    changed = [x for x in view["statements"] if nss._reference(view, fix, x) != nss._reference(view, reply, x)]
    stale = [p for p in prompts if "Write four versions" in p and fix["articles"][art["id"]]["wordings"][slot][
        "wording"] in p]
    fresh_after = [p for p in prompts if "Write four versions" in p and new["wording"] in p]
    return {"a_wording_was_replaced": reply["articles"][art["id"]]["wordings"][slot]["wording"] == new["wording"],
            "statements_follow_it": len(changed) > 0 and record["retries_by_kind"].get("statement") == len(changed),
            "asked_from_the_new_wording": len(fresh_after) == len(changed) and len(stale) > 0,
            "counted_as_calls": record["calls_by_kind"].get("statement") == len(view["statements"]) + len(changed),
            "retry_of_the_slot_counted": record["retries_by_kind"].get("retry_slot") == 1}


def expected_statement_follows_wording():
    return {"a_wording_was_replaced": True, "statements_follow_it": True, "asked_from_the_new_wording": True,
            "counted_as_calls": True, "retry_of_the_slot_counted": True}


def neutralise_statement_follows_wording():
    return patch.object(nss, "_refresh_statements", lambda *a, **k: None)


def _declared_file(tmp, cards, positions):
    """A prompts file whose template declares `positions` as limits.required_max_position_embeddings."""
    real = nss.load_small

    def load(cfg):
        small = real(cfg)
        small["limits"] = dict(small["limits"], required_max_position_embeddings=positions)
        return small
    with patch.object(nss, "load_small", load):
        return _small_file(tmp, cards)


def observe_declared_positions():
    cards = _two_cards()
    ordered = sorted(cards, key=lambda c: c["seed"])
    info = _fake_info({FIRST: SEALED})
    import inspect
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "d8192").mkdir()
        p4096, p8192 = _small_file(tmp, cards), _declared_file(Path(tmp) / "d8192", cards, 8192)

        def go(path, name, positions):
            return gp.run(path, Path(tmp) / name, generate=FakeEngine(ordered, positions=positions), info=info,
                          stage="first")
        ok = go(p8192, "a", 8192)
        return {"declared_8192_holds_an_8192_model": ok["preflight"]["max_position_embeddings"] == 8192,
                "declared_8192_refuses_a_4096_model": _attempt(lambda: go(p8192, "b", 4096)),
                "declared_4096_refuses_an_8192_model": _attempt(lambda: go(p4096, "c", 8192)),
                "declared_4096_holds_a_4096_model": go(p4096, "d", 4096)["preflight"]["max_position_embeddings"] == 4096,
                "the_engine_has_no_figure_of_its_own": inspect.signature(gp.SmallEngine.__init__).parameters[
                    "required_positions"].default is None
                and _attempt(lambda: gp.SmallEngine(FakeModel(), FakeTok(), {}, lambda: b"{}").preflight(["p"], "")),
                "hf_engine_takes_the_declared_figure": "required_positions" in inspect.signature(
                    gp.hf_generate_small).parameters}


def expected_declared_positions():
    return {"declared_8192_holds_an_8192_model": True, "declared_8192_refuses_a_4096_model": "refused",
            "declared_4096_refuses_an_8192_model": "refused", "declared_4096_holds_a_4096_model": True,
            "the_engine_has_no_figure_of_its_own": "refused", "hf_engine_takes_the_declared_figure": True}


def neutralise_declared_positions():
    real = gp.SmallEngine.preflight

    def hard_coded(self, probes, seed="", required_positions=None):
        return real(self, probes, seed, 4096)
    return patch.object(gp.SmallEngine, "preflight", hard_coded)


def observe_config_required():
    cards = _two_cards()
    ordered = sorted(cards, key=lambda c: c["seed"])
    info = _fake_info({FIRST: SEALED})

    class Unreadable(FakeEngine):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)

            def read():
                raise OSError("unreadable")
            self.read_generation_config = read
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)

        def go(name, engine):
            out = Path(tmp) / name
            result = _attempt(lambda: gp.run(path, out, generate=engine, info=info, stage="first"))
            return result, out
        absent, out_a = go("a", FakeEngine(ordered, gen_config=None))
        unreadable, out_u = go("u", Unreadable(ordered))
        present, out_p = go("p", FakeEngine(ordered))
        failed = json.loads((out_a / gp.PREFLIGHT_FAILED_FILE).read_text(encoding="utf-8")) \
            if (out_a / gp.PREFLIGHT_FAILED_FILE).exists() else {}
        return {"absent_refused": absent, "unreadable_refused": unreadable,
                "failure_recorded": failed.get("preflight_failed") is True and failed.get("stage") == "first"
                and "generation_config" in failed.get("reason", ""),
                "unreadable_recorded": (out_u / gp.PREFLIGHT_FAILED_FILE).exists(),
                "no_measurement_after_failure": not (out_a / gp.MEASUREMENT_FILE).exists()
                and not (out_u / gp.MEASUREMENT_FILE).exists(),
                "no_reply_record_after_failure": not list((out_a / "audit" / "model_replies").glob("*.json"))
                if (out_a / "audit").exists() else True,
                "present_runs": present == "ok" and (out_p / gp.MEASUREMENT_FILE).exists(),
                "present_leaves_no_failure_file": not (out_p / gp.PREFLIGHT_FAILED_FILE).exists(),
                "hash_recorded_when_present": json.loads((out_p / gp.MEASUREMENT_FILE).read_text(
                    encoding="utf-8"))["preflight"]["generation_config_sha256"]
                == hashlib.sha256(b'{"do_sample": false}').hexdigest()}


def expected_config_required():
    return {"absent_refused": "refused", "unreadable_refused": "refused", "failure_recorded": True,
            "unreadable_recorded": True, "no_measurement_after_failure": True, "no_reply_record_after_failure": True,
            "present_runs": True, "present_leaves_no_failure_file": True, "hash_recorded_when_present": True}


def neutralise_config_required():
    real = gp.SmallEngine.preflight

    def lenient(self, probes, seed="", required_positions=None):
        raw = self.read_generation_config
        self.read_generation_config = lambda: (lambda b: b if b is not None else b"absent")(
            _first_of(raw))
        return real(self, probes, seed, required_positions)
    return patch.object(gp.SmallEngine, "preflight", lenient)


def _first_of(read):
    try:
        return read()
    except Exception:  # noqa: BLE001
        return None


def _tolerant(card):
    """The fixture's small fake, for an item whose titles call was refused: the article calls then carry an empty
    title, so the next article of that kind is answered in order, and a title retry is answered in order."""
    base, fix, view = small_fake(card), nsc.fixture_reply(card), ns.brief_view(card)
    lab = nss.load_small(CFG)["labels"]
    todo = {"agreed": [a for a in view["articles"] if a["agreed"]],
            "open": [a for a in view["articles"] if not a["agreed"]], "title": list(view["titles"])}

    def generate(prompt):
        form = prompt.split("Form to fill:")[1] if "Form to fill:" in prompt else ""
        if lab["title"] + ":" in form:
            return "%s: %s" % (lab["title"], fix["titles"][todo["title"].pop(0)])
        if '""' in prompt and "Write its full text" in prompt:
            return "%s: %s" % (lab["text"], fix["articles"][todo["agreed"].pop(0)["id"]]["agreed_text"])
        if '""' in prompt and "Write one lead-in sentence" in prompt:
            a = todo["open"].pop(0)
            body = fix["articles"][a["id"]]
            return "\n".join(["%s: %s" % (lab["chapeau"], body["chapeau"])] +
                             ["%s: %s" % (lab["wording"], body["wordings"][x]["wording"]) for x in a["slots"]])
        return base(prompt)
    return generate


def observe_first_call_carries_the_id():
    cards = _two_cards()
    ordered = sorted(cards, key=lambda c: c["seed"])
    info = _fake_info({FIRST: SEALED})
    state = {"n": 0}
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)
        out = Path(tmp) / "ev" / "b1" / "gen"
        engine = FakeEngine(ordered)
        engine.models = {c["structure"]["subject"]: _tolerant(c) for c in ordered}
        real_count = engine.count

        def count(prompt, seed=""):   # the first call is counted over the limit, so it is refused, replayably
            state["n"] += 1
            return 10 ** 6 if state["n"] == 1 else real_count(prompt, seed)
        engine.count = count
        m = gp.run(path, out, generate=engine, info=info, stage="first")
        files, recs = _records(out)
        row = next(r for r in m["rows"] if not r.get("form"))
        pid = row["prompt_id"]
        made = [c for c in m["calls"] if not c["refused"]]
        refused = [c for c in m["calls"] if c["refused"]]
        audit = [r for r in m["rows"] if r.get("form") == "audit"]
        with_id = [r for r in recs if r["doc_id"] == pid]
        read = Path(tmp) / "read"
        accepted = _attempt(lambda: ngen.read_pass(path, out, read))
        return {"first_call_was_refused": len(refused) == 1 and m["calls"][0]["refused"],
                "refused_wrote_no_record": len(recs) == len(made) and all(c["call_id"] is None for c in refused),
                "prompt_id_exactly_once": len(with_id) == 1,
                "row_names_the_first_generated_call": row["call_id"] == made[0]["call_id"] == with_id[0]["call_id"],
                "row_figures_from_that_call": row["prompt_tokens"] == made[0]["prompt_tokens"]
                and row["new_tokens"] == made[0]["new_tokens"],
                "not_filed_twice": made[0]["call_id"] not in {r["call_id"] for r in audit},
                "audit_is_the_rest": {r["call_id"] for r in audit} == {c["call_id"] for c in made[1:]}
                and m["derived"] == len(made) - 1,
                "the_reader_accepts": accepted}


def expected_first_call_carries_the_id():
    return {"first_call_was_refused": True, "refused_wrote_no_record": True, "prompt_id_exactly_once": True,
            "row_names_the_first_generated_call": True, "row_figures_from_that_call": True, "not_filed_twice": True,
            "audit_is_the_rest": True, "the_reader_accepts": "ok"}


def neutralise_first_call_carries_the_id():
    return patch.object(gp, "first_and_later", lambda calls: (calls[0], [c for c in calls[1:] if c["call_id"]]))


@contextlib.contextmanager
def _both(*patches):
    with contextlib.ExitStack() as stack:
        for p in patches:
            stack.enter_context(p)
        yield


def observe_stage_and_folder():
    cards = _two_cards()
    ordered = sorted(cards, key=lambda c: c["seed"])
    info = _fake_info({FIRST: SEALED})
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards, "first")
        (Path(tmp) / "a").mkdir()
        path_rest = _small_file(Path(tmp) / "a", cards, "rest")

        def go(name, p=None, **kw):
            return gp.run(p or path, Path(tmp) / name, generate=FakeEngine(ordered), info=info, **kw)
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop(gp.STAGE_ENV, None)
            neither = go("n")["stage"]
        with patch.dict(os.environ, {gp.STAGE_ENV: "rest"}):
            disagree = _attempt(lambda: go("d"))
            arg_wins = go("w", stage="first")["stage"]
        with patch.dict(os.environ, {gp.STAGE_ENV: "first"}):
            agrees = go("e")["stage"]
        first = go("f1", stage="first")
        again = _attempt(lambda: go("f1", stage="first"))
        rest = go("r1", path_rest, stage="rest")
        kept = Path(tmp) / "kept"
        kept.mkdir()
        (kept / "old.json").write_text("{}", encoding="utf-8")
        over_old = _attempt(lambda: go("kept", stage="first"))
        empty = Path(tmp) / "empty"
        empty.mkdir()
        into_empty = gp.run(path, empty, generate=FakeEngine(ordered), info=info, stage="first")["stage"]
        return {"neither_takes_the_file_stage": neither == "first", "env_disagreeing_with_file_refused": disagree,
                "argument_wins": arg_wins == "first", "env_agreeing_is_a_fallback": agrees == "first",
                "second_run_into_a_finished_folder_refused": again,
                "folder_with_files_refused": over_old,
                "old_file_untouched": sorted(p.name for p in kept.iterdir()) == ["old.json"],
                "an_empty_new_folder_is_taken": into_empty == "first",
                "each_stage_in_its_own_folder": first["stage"] == "first" and rest["stage"] == "rest"
                and (Path(tmp) / "f1" / gp.MEASUREMENT_FILE).exists()
                and (Path(tmp) / "r1" / gp.MEASUREMENT_FILE).exists()}


def expected_stage_and_folder():
    return {"neither_takes_the_file_stage": True, "env_disagreeing_with_file_refused": "refused", "argument_wins": True,
            "env_agreeing_is_a_fallback": True, "second_run_into_a_finished_folder_refused": "refused",
            "folder_with_files_refused": "refused", "old_file_untouched": True, "an_empty_new_folder_is_taken": True,
            "each_stage_in_its_own_folder": True}


def neutralise_stage_and_folder():
    def old_stage(argument, file_stage):
        return argument or os.environ.get(gp.STAGE_ENV) or file_stage

    def old_folder(out, stage):
        Path(out).mkdir(parents=True, exist_ok=True)
        return Path(out)
    return _both(patch.object(gp, "stage_of", old_stage), patch.object(gp, "new_folder", old_folder))


# ---------------------------------------------------------------------------
# 757 to 759 (D-999, the second Opus review of d05ee850): the sealed pass takes the file's stage with no variable,
# a gap or a swapped pair fails its slots, a parse loss is counted on its own and a closing remark is no value.


def observe_sealed_main_no_variable():
    cards = _two_cards()
    ordered = sorted(cards, key=lambda c: c["seed"])
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "r").mkdir()
        first_file = _small_file(tmp, cards, "first")
        rest_file = _small_file(Path(tmp) / "r", cards, "rest")
        seen = {}
        real = gp.stage_of

        def spy(argument, file_stage):
            seen["variables"] = sorted(k for k in os.environ if k.startswith("SHIMMER_"))
            seen["argument"] = argument
            return real(argument, file_stage)
        (Path(tmp) / "one").mkdir()
        (Path(tmp) / "two").mkdir()
        with patch.object(gp, "stage_of", spy):
            code1, _o1, m1, printed = _run_small_pass(Path(tmp) / "one", first_file, FakeEngine(ordered))
            code2, _o2, m2, _p2 = _run_small_pass(Path(tmp) / "two", rest_file, FakeEngine(ordered))
        ids = lambda m: [r["prompt_id"] for r in m["rows"] if not r.get("form")]  # noqa: E731
        return {"exit_codes": [code1, code2], "no_variable_no_argument": seen == {"variables": [], "argument": None},
                "first_file_runs_item_one": m1["stage"] == "first" and m1["prompts_run"] == 1,
                "rest_file_runs_the_others": m2["stage"] == "rest" and m2["prompts_run"] == 1
                and ids(m1) + ids(m2) == sorted(ids(m1) + ids(m2)) and len(set(ids(m1) + ids(m2))) == 2,
                "counts_only": "TITLE" not in printed}


def expected_sealed_main_no_variable():
    return {"exit_codes": [0, 0], "no_variable_no_argument": True, "first_file_runs_item_one": True,
            "rest_file_runs_the_others": True, "counts_only": True}


def neutralise_sealed_main_no_variable():
    def strict(argument, file_stage):
        env = os.environ.get(gp.STAGE_ENV)
        if argument:
            return argument
        if not env:
            raise ValueError("refused: a small-call pass needs an explicit stage")
        return env
    return patch.object(gp, "stage_of", strict)


def observe_slots_with_a_gap_or_swapped_fail():
    def parts(*keys):
        return nss._article_parts([(k, "%s%d" % (k[0], i)) for i, k in enumerate(keys)], 3)
    exact = parts("chapeau", "wording", "revision", "wording", "revision", "wording", "revision")
    gap = parts("chapeau", "wording", "revision", "wording")                              # two pairs are short
    both_missing = parts("chapeau", "wording", "revision", "wording", "revision")   # r of slot 1, w of slot 2 missing
    swapped = parts("chapeau", "revision", "wording", "wording", "revision", "wording", "revision")
    one_gap = nss._article_parts([("chapeau", "c"), ("wording", "w1"), ("wording", "w2"), ("revision", "r2"),
                                  ("wording", "w3"), ("revision", "r3")], 3)
    blank = [("", "")] * 3
    return {"exact_pairs_read": exact[1] == [("w1", "r2"), ("w3", "r4"), ("w5", "r6")] and exact[0] == "c0",
            "short_pair_fails_every_slot": gap[1] == blank,
            "revision_and_next_wording_missing_fail_every_slot": both_missing[1] == blank,
            "swapped_pair_fails_every_slot": swapped[1] == blank,
            "a_certain_single_gap_stays_local": one_gap[1] == [("w1", ""), ("w2", "r2"), ("w3", "r3")],
            "no_slot_takes_a_line_of_another": all(r != "r2" for _w, r in both_missing[1])}


def expected_slots_with_a_gap_or_swapped_fail():
    return {"exact_pairs_read": True, "short_pair_fails_every_slot": True,
            "revision_and_next_wording_missing_fail_every_slot": True, "swapped_pair_fails_every_slot": True,
            "a_certain_single_gap_stays_local": True, "no_slot_takes_a_line_of_another": True}


def neutralise_slots_with_a_gap_or_swapped_fail():
    def by_pairs(parsed, count):
        items = list(parsed)
        chap = items.pop(0)[1] if items and items[0][0] == "chapeau" else ""
        pairs = []
        for _slot in range(count):
            word = rev = ""
            if items and items[0][0] == "wording":
                word = items.pop(0)[1]
            if items and items[0][0] == "revision":
                rev = items.pop(0)[1]
            pairs.append((word, rev))
        return chap, pairs
    return patch.object(nss, "_article_parts", by_pairs)


def observe_parse_loss_on_its_own():
    lab = nss.load_small(CFG)["labels"]
    paras = nss.load_small(CFG)["limits"]["paragraphs"]
    lead, word, rev = lab["chapeau"], lab["wording"], lab["revision"]
    expect = ["wording", "revision"]
    closing = nss.parse_lines("%s: a\n%s:\n\nHope this helps." % (word, rev), lab, expect, paras, [])
    adjacent = nss.parse_lines("%s: a\n**%s:**\nthe value" % (word, rev), lab, expect, paras, [])
    remark_after_value = nss.parse_lines("%s: a\n%s: b\n\nHope this helps." % (word, rev), lab, expect, paras, [])
    label_next = nss.parse_lines("%s: a\n%s:\n%s: c" % (word, rev, word), lab, expect, paras, [])
    # an item whose article answer holds a second LEAD-IN: a parse loss, no failed field
    card = _card(nsc.SEEDS[0])
    base = small_fake(card)

    def generate(prompt):
        text = base(prompt)
        if "Write one lead-in sentence" in prompt:
            first, _, rest = text.partition("\n")
            return "%s\n%s: again\n%s" % (first, lead, rest)
        return text
    reply, record = nss.generate_item(card, _small_cfg(retries=0), generate)
    return {"closing_remark_is_not_the_value": closing == [("wording", "a"), ("revision", "")],
            "the_next_line_is_the_value": adjacent == [("wording", "a"), ("revision", "the value")],
            "remark_after_a_value_dropped": remark_after_value == [("wording", "a"), ("revision", "b")],
            "a_label_next_leaves_the_field_empty": label_next == [("wording", "a"), ("revision", "")],
            "loss_counted_alone": record["parse_loss"] > 0 and "parse_loss" not in record["failed_fields"],
            "no_field_lost_so_none_failed": record["failed_fields"] == {}
            and ns.reply_problems(card, reply, _small_cfg()) == []}


def expected_parse_loss_on_its_own():
    return {"closing_remark_is_not_the_value": True, "the_next_line_is_the_value": True,
            "remark_after_a_value_dropped": True, "a_label_next_leaves_the_field_empty": True,
            "loss_counted_alone": True, "no_field_lost_so_none_failed": True}


def neutralise_parse_loss_on_its_own():
    real = nss.Run.ask

    def summed(self, kind, prompt, expect, retry=False):
        before = self.losses
        got = real(self, kind, prompt, expect, retry)
        if self.losses > before:
            self.failures["parse_loss"] += self.losses - before
        return got
    return patch.object(nss.Run, "ask", summed)


# ---------------------------------------------------------------------------
# 760 to 763 (D-999, D-1003, the launch-folder review of the 6-item small-call smoke): the build-pass call-mode option,
# stage files holding only their own items that the runner counts complete, the rehearsal of both stage files and
# the digest of exactly the cards in a prompts file. Fixtures only; a fake model and tokenizer.


def _keys_folder(tmp, cards):
    folder = Path(tmp) / "keys"
    folder.mkdir()
    for c in cards:
        ns._write_json(folder / (c["item_id"] + ".card.json"), c)
    return folder


def _cli_build(tmp, folder, name, *extra):
    """The build-pass command as the launch folder gives it: (exit, printed summary, prompts file, summary file)."""
    out, summary = Path(tmp) / (name + ".json"), Path(tmp) / (name + ".summary.json")
    buf = io.StringIO()
    with patch.object(gp, "_now", lambda: "2026-11-26T00:00:00"), contextlib.redirect_stdout(buf):
        code = ngen.main(["build-pass", "--keys", str(folder), "--prereg", str(PREREG), "--out", str(out),
                          "--summary", str(summary)] + list(extra))
    return code, json.loads(buf.getvalue().strip().splitlines()[-1]), out, summary


def observe_call_mode_option():
    cards = _smoke_cards()
    with tempfile.TemporaryDirectory() as tmp:
        folder = _keys_folder(tmp, cards)
        code0, printed0, default, _s0 = _cli_build(tmp, folder, "default", "--count", "6")
        code1, printed1, single, _s1 = _cli_build(tmp, folder, "single", "--count", "6", "--call-mode", "single")
        code2, printed2, small, summary2 = _cli_build(tmp, folder, "small", "--count", "6", "--call-mode", "small_calls")
        # the file as it was before the option: the old build, constructed from its own parts
        gen = ns.load_generator(CFG)
        ordered = sorted(cards, key=lambda c: c["seed"])
        old_prompts = [{"prompt_id": "%s-%05d" % (SET, n), "set": SET, "item_id": c["item_id"],
                        "prompt": ns.brief_of(c, CFG, gen), "prompt_sha256": gp._sha(ns.brief_of(c, CFG, gen)),
                        "regeneration": 0} for n, c in enumerate(ordered, 1)]
        g = CFG["generation"]
        block = {"family": g["generator_family"], "candidates": list(g["generator_candidates"]),
                 "terms_required": g["generator_terms_required"],
                 "families_never_generator": list(g["families_never_generator"]),
                 "decoding": {k: g["decoding"][k] for k in ("policy_from", "max_new_tokens")}}
        with patch.object(gp, "_now", lambda: "2026-11-26T00:00:00"):
            gp.write_file(Path(tmp) / "old.json", block, SET, ngen._lf_sha(PREREG),
                          ngen._lf_sha(ROOT / g["template"]), old_prompts)
        value_small = gp.read_file(small)
        _c3, printed3, _f3, _s3 = _cli_build(tmp, folder, "stage", "--count", "6", "--call-mode", "small_calls",
                                             "--stage", "first")
        return {"config_default_is_single": nss.call_mode(CFG) == "single" and printed0["call_mode"] == "single",
                "exits": [code0, code1, code2],
                "default_byte_identical_to_before": default.read_bytes() == (Path(tmp) / "old.json").read_bytes(),
                "explicit_single_equals_default": single.read_bytes() == default.read_bytes(),
                "default_has_no_block": "small_calls" not in gp.read_file(default),
                "override_writes_the_small_block": value_small["small_calls"]["schema"] == gp.SMALL_SCHEMA
                and len(value_small["small_calls"]["items"]) == 6
                and value_small["prompts"][0]["prompt"] != gp.read_file(default)["prompts"][0]["prompt"],
                "mode_in_the_prompts_file": value_small["small_calls"]["call_mode"] == "small_calls",
                "mode_in_the_summary": printed2["call_mode"] == "small_calls" and printed1["call_mode"] == "single"
                and json.loads(summary2.read_text(encoding="utf-8")) == printed2,
                "stage_needs_small_mode": _attempt(lambda: ngen.build_pass(cards, PREREG, Path(tmp) / "x.json", CFG, 6,
                                                                            "first")),
                "stage_with_override_is_taken": printed3["stage"] == "first" and printed3["prompts"] == 1,
                "unknown_mode_refused": _attempt(lambda: ngen.build_pass(cards, PREREG, Path(tmp) / "y.json", CFG, 6,
                                                                          None, "double")),
                "config_unchanged_by_override": CFG["generation"]["call_mode"] == "single"}


def expected_call_mode_option():
    return {"config_default_is_single": True, "exits": [0, 0, 0], "default_byte_identical_to_before": True,
            "explicit_single_equals_default": True, "default_has_no_block": True,
            "override_writes_the_small_block": True, "mode_in_the_prompts_file": True, "mode_in_the_summary": True,
            "stage_needs_small_mode": "refused", "stage_with_override_is_taken": True,
            "unknown_mode_refused": "refused", "config_unchanged_by_override": True}


def neutralise_call_mode_option():
    return patch.object(ngen, "with_call_mode", lambda cfg, call_mode=None: cfg)


def _stage_run(tmp, cards, stage):
    """(prompts file, build value, runner observation, measurement, printed) of one stage's fake small pass, run
    through replay_prompts.main as the sealed runner calls it."""
    import ordinary_final_run as runner
    (Path(tmp) / stage).mkdir()
    path = Path(tmp) / stage / "gen_pass_prompts.json"
    value = ngen.build_pass(cards, PREREG, path, CFG, len(cards), stage, "small_calls")
    code, out, m, printed = _run_small_pass(Path(tmp) / stage, path, FakeEngine(sorted(cards, key=lambda c: c["seed"])))
    seen = runner.replay_observation(out, value["prompt_count"], ["sdpa"])
    return path, value, seen, m, printed, code, out


def observe_stage_files():
    cards = _smoke_cards()
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "all").mkdir()
        everything = _small_file(Path(tmp) / "all", cards)
        all_ids = [p["prompt_id"] for p in gp.read_file(everything)["prompts"]]
        runs = {st: _stage_run(tmp, cards, st) for st in ("first", "rest")}
        ids = {st: [p["prompt_id"] for p in runs[st][1]["prompts"]] for st in runs}
        out = {"files_hold_only_their_items": [len(ids["first"]), len(ids["rest"])] == [1, 5]
               and ids["first"] + ids["rest"] == all_ids,
               "ids_keep_their_position": ids["first"][0].endswith("-00001") and ids["rest"][0].endswith("-00002"),
               "block_names_stage_and_mode": [runs[st][1]["small_calls"]["stage"] for st in runs] == ["first", "rest"]
               and all(runs[st][1]["small_calls"]["call_mode"] == "small_calls" for st in runs),
               "one_card_view_per_prompt": all(len(runs[st][1]["small_calls"]["items"]) == len(ids[st]) for st in runs),
               "sealer_counts_the_file": all(len(replay_prompts.load_prompts(runs[st][0])) == len(ids[st])
                                             for st in runs),
               "exits": [runs[st][5] for st in runs]}
        for st in runs:
            path, value, seen, m, printed, _code, folder = runs[st]
            doc_of = {r["call_id"]: r["doc_id"] for r in _records(folder)[1]}
            firsts = [r["call_id"] for r in m["rows"] if not r.get("form")]
            out[st] = {"runner_counts_it_complete": seen["items_without_one_record"] == []
                       and seen["reply_records"] == seen["items"] == value["prompt_count"] + m["derived"]
                       and seen["summary_written"] and seen["derived"] == m["derived"] > 0,
                       "one_item_row_per_item": len(firsts) == value["prompt_count"] == m["prompts_run"],
                       "first_call_carries_the_prompt_id": [doc_of[c] for c in firsts] == ids[st],
                       "audit_rows_extra": m["derived"] > 0 and all(
                           doc_of[r["call_id"]].startswith(r["prompt_id"] + ".c")
                           for r in m["rows"] if r.get("form") == "audit"),
                       "counts_only": "TITLE" not in printed and "item_id" not in printed}
        out["rest_alone_refused_for_one"] = _attempt(lambda: ngen.build_pass(cards[:1], PREREG, Path(tmp) / "z.json",
                                                                              CFG, 1, "rest", "small_calls"))
        out["other_stage_than_the_files_refused"] = _attempt(
            lambda: gp.run(runs["first"][0], Path(tmp) / "w", generate=FakeEngine(sorted(cards, key=lambda c: c["seed"])),
                           info=_fake_info({FIRST: SEALED}), stage="rest"))
        return out


def expected_stage_files():
    held = {"runner_counts_it_complete": True, "one_item_row_per_item": True, "first_call_carries_the_prompt_id": True,
            "audit_rows_extra": True, "counts_only": True}
    return {"files_hold_only_their_items": True, "ids_keep_their_position": True, "block_names_stage_and_mode": True,
            "one_card_view_per_prompt": True, "sealer_counts_the_file": True, "exits": [0, 0], "first": held,
            "rest": held, "rest_alone_refused_for_one": "refused", "other_stage_than_the_files_refused": "refused"}


def neutralise_stage_files():
    return patch.object(ngen, "in_stage", lambda stage, position: True)


def observe_rehearsal_small():
    import neg_synth_gen_rehearsal as rehearsal
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = rehearsal.main_small(6)
    line = buf.getvalue().strip().splitlines()[-1]
    declared = json.loads((ROOT / "config" / "sealed_rehearsal.json").read_text(encoding="utf-8"))["passes"]["gen"]
    r = rehearsal.rehearse_small(6)
    a, b = r["stages"]["first"], r["stages"]["rest"]
    return {"exit": code, "line_starts_pass": line.startswith("REHEARSAL PASS small"),
            "both_stage_files": [a["prompts"], b["prompts"]] == [1, 5] and a["file_stage"] == "first"
            and b["file_stage"] == "rest" and not set(a["ids"]) & set(b["ids"]),
            "runner_counts_both_complete": all(x["reply_records"] == x["items"] == x["prompts"] + x["derived"]
                                               and x["derived"] > 0 and not x["missing"] and x["summary"]
                                               for x in (a, b)),
            "pooled_measure": [r["items_measured"], r["complete"], r["verdict"]] == [6, True, "continue"],
            "no_item_id_printed": a["ids_in_stdout"] + b["ids_in_stdout"] == 0 and "item_id" not in line,
            "declared_in_the_sealed_list": ["tools/neg_synth_gen_rehearsal.py", "6", "small"] in declared["proofs"]
            and "REHEARSAL PASS small" in declared["pass_line"]
            and "tools/neg_synth_gen_rehearsal.py" in declared["laptop_side"]}


def expected_rehearsal_small():
    return {"exit": 0, "line_starts_pass": True, "both_stage_files": True, "runner_counts_both_complete": True,
            "pooled_measure": True, "no_item_id_printed": True, "declared_in_the_sealed_list": True}


def neutralise_rehearsal_small():
    return patch.object(ngen, "in_stage", lambda stage, position: True)


def _digest(paths):
    h = hashlib.sha256()
    for q in sorted(paths, key=lambda q: q.name):
        h.update(q.name.encode("utf-8") + bytes([0]) + hashlib.sha256(q.read_bytes()).hexdigest().encode("ascii")
                 + bytes([10]))
    return h.hexdigest()


def observe_summary_cards_digest():
    cards = _smoke_cards()
    with tempfile.TemporaryDirectory() as tmp:
        folder = _keys_folder(tmp, cards)
        files = {c["item_id"]: folder / (c["item_id"] + ".card.json") for c in cards}
        ordered = [c["item_id"] for c in sorted(cards, key=lambda c: c["seed"])]
        printed = {}
        for st in ("first", "rest"):
            _code, printed[st], _f, summary = _cli_build(tmp, folder, st, "--count", "6", "--stage", st,
                                                         "--call-mode", "small_calls")
            printed[st]["written"] = json.loads(summary.read_text(encoding="utf-8")) == {
                k: v for k, v in printed[st].items() if k != "written"}
        _c, whole, _f, _s = _cli_build(tmp, folder, "whole", "--count", "6", "--call-mode", "small_calls")
        mine = {"first": [files[ordered[0]]], "rest": [files[i] for i in ordered[1:]]}
        want = {"first": _digest(mine["first"]), "rest": _digest(mine["rest"]), "folder": _digest(list(files.values()))}
        # a card outside a stage's file changes: that stage's digest holds, the other's moves, the folder's moves
        ns._write_json(files[ordered[0]], dict(cards_by_id(cards)[ordered[0]], note="changed"))
        _c, first_after, _f, _s = _cli_build(tmp, folder, "first2", "--count", "6", "--stage", "first",
                                             "--call-mode", "small_calls")
        _c, rest_after, _f, _s = _cli_build(tmp, folder, "rest2", "--count", "6", "--stage", "rest",
                                            "--call-mode", "small_calls")
        return {"counts": [printed["first"]["cards"], printed["rest"]["cards"], whole["cards"]],
                "digest_of_exactly_the_stage_cards": printed["first"]["cards_sha256"] == want["first"]
                and printed["rest"]["cards_sha256"] == want["rest"],
                "whole_draw_digest_is_the_folders": whole["cards_sha256"] == want["folder"]
                == printed["first"]["folder_cards_sha256"] == printed["rest"]["folder_cards_sha256"],
                "folder_digest_beside_it": printed["first"]["folder_cards"] == 6
                and printed["first"]["cards_sha256"] != printed["first"]["folder_cards_sha256"],
                "stages_differ": printed["first"]["cards_sha256"] != printed["rest"]["cards_sha256"],
                "written_to_the_summary_file": printed["first"]["written"] and printed["rest"]["written"],
                "unrelated_card_leaves_the_other_stage": rest_after["cards_sha256"] == printed["rest"]["cards_sha256"]
                and first_after["cards_sha256"] != printed["first"]["cards_sha256"]
                and first_after["folder_cards_sha256"] != printed["first"]["folder_cards_sha256"]}


def cards_by_id(cards):
    return {c["item_id"]: c for c in cards}


def expected_summary_cards_digest():
    return {"counts": [1, 5, 6], "digest_of_exactly_the_stage_cards": True, "whole_draw_digest_is_the_folders": True,
            "folder_digest_beside_it": True, "stages_differ": True, "written_to_the_summary_file": True,
            "unrelated_card_leaves_the_other_stage": True}


def neutralise_summary_cards_digest():
    return patch.object(ngen, "cards_digest", lambda paths: "0" * 64)


# ---------------------------------------------------------------------------
# 764 and 765 (D-999, the Opus review of 0745eb91): the stage folders are pooled only as one smoke, and the small-call
# block is schema v2 (it requires call_mode), v1 refused by name.


def _refused_for(fn, phrase):
    """"ok" when fn ran, "refused" when it raised a ValueError naming the phrase, else the other message."""
    try:
        fn()
        return "ok"
    except ValueError as exc:
        return "refused" if phrase in str(exc) else "other: " + str(exc)[:120]


def observe_pool_guard():
    import shutil
    cards = _smoke_cards()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        path = _small_file(tmp, cards)
        first_out, _a = _evidence(tmp, path, cards, "s1", run_stage="first")
        rest_out, _b = _evidence(tmp, path, cards, "s2", run_stage="rest")
        digest = "c" * 64

        def read(name, out, cards_sha=digest):
            ngen.read_pass(path, out, tmp / name, cards_sha)
            return tmp / name
        f, r = read("r_first", first_out), read("r_rest", rest_out)
        f_again = read("r_first_again", first_out)
        r_other_cards = read("r_rest_other", rest_out, "d" * 64)
        r_no_digest = read("r_rest_none", rest_out, None)
        r_short = tmp / "r_rest_short"
        shutil.copytree(r, r_short)
        rec = json.loads((r_short / ngen.RECORD_NAME).read_text(encoding="utf-8"))
        rec["items"] = rec["items"][:-1]
        (r_short / ngen.RECORD_NAME).write_text(json.dumps(rec), encoding="utf-8")
        r_other_set = tmp / "r_rest_set"
        shutil.copytree(r, r_other_set)
        rec = json.loads((r_other_set / ngen.RECORD_NAME).read_text(encoding="utf-8"))
        rec["prereg_sha256"] = "e" * 64
        (r_other_set / ngen.RECORD_NAME).write_text(json.dumps(rec), encoding="utf-8")
        good = ngen.measure([f, r])
        return {"pair_pools_to_six": [good["items"], good["complete"], good["verdict"]],
                "duplicate_position_refused": _refused_for(lambda: ngen.measure([f, f_again, r]), "positions"),
                "missing_position_refused": _refused_for(lambda: ngen.measure([f, r_short]), "positions"),
                "other_card_folder_refused": _refused_for(lambda: ngen.measure([f, r_other_cards]),
                                                          "folder_cards_sha256"),
                "absent_card_folder_digest_refused": _refused_for(lambda: ngen.measure([f, r_no_digest]),
                                                                  "folder_cards_sha256"),
                "other_prereg_refused": _refused_for(lambda: ngen.measure([f, r_other_set]), "prereg_sha256"),
                "one_folder_unchanged": ngen.measure([f])["items"] == 1}


def expected_pool_guard():
    return {"pair_pools_to_six": [6, True, "continue"], "duplicate_position_refused": "refused",
            "missing_position_refused": "refused", "other_card_folder_refused": "refused",
            "absent_card_folder_digest_refused": "refused", "other_prereg_refused": "refused",
            "one_folder_unchanged": True}


def neutralise_pool_guard():
    return patch.object(ngen, "check_poolable", lambda records: None)


def observe_schema_v2():
    cards = _two_cards()
    with tempfile.TemporaryDirectory() as tmp:
        path = _small_file(tmp, cards)
        value = gp.read_file(path)
        old = copy.deepcopy(value)
        old["small_calls"]["schema"] = "neg-synth-gen-small-v1"
        del old["small_calls"]["call_mode"]
        old_path = Path(tmp) / "old_small.json"
        old_path.write_text(json.dumps(old), encoding="utf-8")
        engine = FakeEngine(sorted(cards, key=lambda c: c["seed"]))
        return {"builder_writes_v2": value["small_calls"]["schema"] == "neg-synth-gen-small-v2"
                == gp.SMALL_SCHEMA,
                "handler_accepts_v2": len(gp.load_prompts(path)) == 2
                and len(replay_prompts.load_prompts(path)) == 2,
                "v1_refused_with_its_reason": _refused_for(lambda: gp.check_file(old), "lacks call_mode"),
                "v1_named": _refused_for(lambda: gp.check_file(old), "neg-synth-gen-small-v1"),
                "v1_refused_by_the_sealer_reader": _refused_for(lambda: replay_prompts.load_prompts(old_path),
                                                                "lacks call_mode"),
                "v1_pass_not_run": _refused_for(lambda: gp.run(old_path, Path(tmp) / "o", generate=engine,
                                                               info=_fake_info({FIRST: SEALED})), "lacks call_mode"),
                "v2_without_call_mode_refused": _attempt(lambda: gp.check_file(
                    dict(value, small_calls={k: v for k, v in value["small_calls"].items() if k != "call_mode"})))}


def expected_schema_v2():
    return {"builder_writes_v2": True, "handler_accepts_v2": True, "v1_refused_with_its_reason": "refused",
            "v1_named": "refused", "v1_refused_by_the_sealer_reader": "refused", "v1_pass_not_run": "refused",
            "v2_without_call_mode_refused": "refused"}


def neutralise_schema_v2():
    return patch.object(gp, "SMALL_SCHEMA_OLD", "never")


# ---------------------------------------------------------------------------
# 766 (D-1011, plan section 1.1): in small_calls mode the cross-field checks are skipped only for a slot whose own
# wording or revision is empty; single mode keeps attempt 4's whole-reply mask; the measure reads small_calls.

_CROSS = ("revision_share", "overlap", "overlap_chapeau", "duplicate")


def _mask_case():
    """The fixture reply of the first card with an empty title, an empty wording in the first open article and a
    revision of the second open article that shares no five-word run with its wording (a bad share)."""
    card = _card(nsc.SEEDS[0])
    arts = [a for a in ns.brief_view(card)["articles"] if not a["agreed"]]
    a1, a2 = arts[0], arts[1]
    reply, other = nsc.fixture_reply(card), nsc.fixture_reply(card, salt="y")
    reply["titles"][sorted(reply["titles"])[0]] = ""
    reply["articles"][a1["id"]]["wordings"][a1["slots"][0]]["wording"] = ""
    s2 = a2["slots"][0]
    reply["articles"][a2["id"]]["wordings"][s2]["revision"] = other["articles"][a2["id"]]["wordings"][s2]["revision"]
    return card, reply, a1["slots"][0], s2


def observe_validator_mask():
    card, reply, s1, s2 = _mask_case()
    single = ns.reply_problems(card, reply, CFG)
    small = ns.reply_problems(card, reply, _small_cfg())
    cross = lambda p: p.split(":")[0] in _CROSS  # noqa: E731
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cards = _two_cards()
        path = _small_file(tmp, cards)
        out, _m = _evidence(tmp, path, cards, "a")
        read = tmp / "read"
        ngen.read_pass(path, out, read)
        record = json.loads((read / ngen.RECORD_NAME).read_text(encoding="utf-8"))
        file_cfg = record["small"]["validator_cfg"]
        view = record["small"]["card_views"][card["item_id"]]
        (read / (card["item_id"] + ngen.FIRST_SUFFIX)).write_text(json.dumps(reply), encoding="utf-8")
        failed, unattributed = ngen.failed_fields(view, reply, file_cfg)
        m = ngen.measure([read])
    return {"single_masks_every_article": not any(cross(p) for p in single),
            "small_names_the_share_of_article_2": "revision_share:" + s2 in small,
            "small_skips_only_the_empty_slot": not any(cross(p) and p.endswith(":" + s1) for p in small),
            "form_codes_alike": single == [p for p in small if not cross(p)],
            "measure_reads_small_calls": file_cfg["generation"].get("call_mode") == "small_calls",
            "measure_fails_the_shared_slot": ("revision", s2) in failed,
            "measure_counts_it": m["fields_expected"] - m["fields_first_pass"]
            == len(failed) + unattributed}


def expected_validator_mask():
    return {"single_masks_every_article": True, "small_names_the_share_of_article_2": True,
            "small_skips_only_the_empty_slot": True, "form_codes_alike": True, "measure_reads_small_calls": True,
            "measure_fails_the_shared_slot": True, "measure_counts_it": True}


def neutralise_validator_mask():
    real = ns._masked_slots
    return patch.object(ns, "_masked_slots", lambda slot_codes, out, small: real(slot_codes, out, False))


# ---------------------------------------------------------------------------
# 767 (D-1011, plan section 1.2): the revision is its own call. Python takes the first k words of the wording, the
# model writes the rest; Python checks the start with the scorer's own tokens; the retry unit "revision" asks the
# revision alone, and a slot asked again asks its revision again from the new start.


def _one_slot(wording, chapeau="the lead in sentence of this article stands here"):
    view = {"subject": "a fixture subject", "articles": [{"id": "A1", "agreed": False, "slots": ["A1.1"]}],
            "statements": []}
    reply = {"titles": {"A1": "fixture title"}, "articles": {"A1": {"chapeau": chapeau, "wordings": {
        "A1.1": {"wording": wording, "revision": ""}}}}, "statements": {}}
    return view, reply


def _echo_revision(n, tail=8):
    """(share, revision kept) of a fake model that echoes the Python start and adds `tail` new words, for a
    wording of n distinct words, through ask_revision as generate_item calls it."""
    small = nss.load_small(CFG)
    wording = " ".join("word%d" % i for i in range(n)) + "."
    view, reply = _one_slot(wording)
    k, start = nss.revision_start(wording, CFG)
    run = nss.Run(lambda prompt: "REVISION: %s %s." % (start, " ".join("fresh%d" % i for i in range(tail))), small,
                  CFG)
    nss.ask_revision(run, small, CFG, view, reply, "A1.1")
    revision = reply["articles"]["A1"]["wordings"]["A1.1"]["revision"]
    return round(ns._share(wording, revision), 4), revision != "" and k == len(start.split())


def observe_revision_call():
    small = nss.load_small(CFG)
    lab, lo_hi = small["labels"], CFG["generation"]["revision_share_band"]
    art = nss.parse_lines(small["examples"]["article"], lab)
    chap = [v for k, v in art if k == "chapeau"][0]
    w1, w2 = [v for k, v in art if k == "wording"]
    rev_example = nss.parse_lines(small["examples"]["revision"], lab)
    r1 = rev_example[0][1]
    k1, _start1 = nss.revision_start(w1, CFG)
    g = ns._grams
    examples_pass = (not (g(w1) & g(w2)) and not (g(w1) & g(chap)) and not (g(w2) & g(chap))
                     and ns.sna.norm_text(w1) != ns.sna.norm_text(w2)
                     and w1 in small["examples"]["revision"] and nss.start_kept(w1, r1, k1)
                     and lo_hi[0] <= ns._share(w1, r1) <= lo_hi[1]
                     and not (g(r1) & g(chap)) and not (g(r1) & g(w2))
                     and [k for k, _v in rev_example] == ["revision"]
                     and [k for k, _v in nss.parse_lines(small["examples"]["retry"], lab)] == ["wording"])
    shares = {n: _echo_revision(n) for n in (10, 20, 40)}
    comma = "the parties agree that each one sends, every single year, a report to the panel on its fleet."
    kc, sc = nss.revision_start(comma, CFG)
    # an item: the article prompt asks no REVISION; the first wording of one slot is bad, so the slot is asked
    # again, then its revision is asked again from the new wording's start
    card = _card(nsc.SEEDS[0])
    view = ns.brief_view(card)
    art0 = [a for a in view["articles"] if not a["agreed"]][0]
    slot = art0["slots"][0]
    fix, other = nsc.fixture_reply(card), nsc.fixture_reply(card, salt="y")
    new = other["articles"][art0["id"]]["wordings"][slot]
    base, prompts, state = small_fake(card), [], {"bad": True, "miss": True}
    title = fix["titles"][art0["id"]]

    def generate(prompt):
        prompts.append(prompt)
        if "Write one lead-in sentence" in prompt and '"%s"' % title in prompt and state["bad"]:
            state["bad"] = False
            return base(prompt).replace(lab["wording"] + ": ", lab["wording"] + ": [broken] ", 1)
        if "Form to fill:" in prompt and lab["wording"] + ":" in prompt.split("Form to fill:")[1]:
            return "%s: %s" % (lab["wording"], new["wording"])
        start = revision_start_of(prompt)
        if start is not None and new["wording"].startswith(start + " "):
            return "%s: %s" % (lab["revision"], new["revision"])
        if start is not None and state["miss"]:   # one revision that drops a word of its start: a failed field
            text = base(prompt)
            if not text.startswith(lab["revision"] + ":"):
                return text
            state["miss"] = False
            words = text.split(" ")
            return " ".join(words[:2] + words[3:])
        return base(prompt.replace(new["wording"], fix["articles"][art0["id"]]["wordings"][slot]["wording"]))
    reply, record = nss.generate_item(card, _small_cfg(retries=1), generate)
    article_prompts = [p for p in prompts if "Write one lead-in sentence" in p]
    slot_retries = [p for p in prompts if "Form to fill:" in p and lab["wording"] + ":" in p.split("Form to fill:")[1]]
    after = [revision_start_of(p) for p in prompts[prompts.index(slot_retries[0]):] if revision_start_of(p)]
    return {"examples_pass_the_cross_field_checks": examples_pass,
            "echo_in_band_at_10_20_40": all(lo_hi[0] <= s <= lo_hi[1] and kept for s, kept in shares.values()),
            "shares": sorted(s for s, _kept in shares.values()),
            "punctuation_kept": nss.start_kept(comma, sc + " each year a report goes to the panel.", kc)
            and not nss.start_kept(comma, sc.replace("sends,", "sends") + " each year a report goes out.", kc)
            if "sends," in sc else "start too short",
            "next_word_must_differ": not nss.start_kept(comma, " ".join(comma.split()[:kc + 1]) + " more words here",
                                                        kc),
            "units": [nss.unit_of(p)[0] for p in ("revision_share:A1.1", "words:revision:A1.1",
                                                   "reply_form:revision:A1.1", "bracket:revision:A1.1",
                                                   "wording:A1.1", "overlap:A1.1", "duplicate:A1.1")],
            "article_asks_no_revision": bool(article_prompts) and all(
                lab["revision"] + ":" not in p for p in article_prompts),
            "slot_retry_asks_no_revision": len(slot_retries) == 1
            and lab["revision"] + ":" not in slot_retries[0].split("Form to fill:")[1],
            "revision_asked_from_the_new_start": nss.revision_start(new["wording"], CFG)[1] in after,
            "miss_is_a_failed_field": record["failed_fields"].get("revision_start") == 1,
            "revision_retry_counted": record["retries_by_kind"].get("retry_revision", 0) >= 2,
            "item_valid_after_retries": ns.reply_problems(card, reply, _small_cfg()) == []}


def expected_revision_call():
    return {"examples_pass_the_cross_field_checks": True, "echo_in_band_at_10_20_40": True,
            "shares": [0.5, 0.5, 0.5], "punctuation_kept": True, "next_word_must_differ": True,
            "units": ["revision", "revision", "revision", "revision", "slot", "slot", "slot"],
            "article_asks_no_revision": True, "slot_retry_asks_no_revision": True,
            "revision_asked_from_the_new_start": True, "miss_is_a_failed_field": True,
            "revision_retry_counted": True, "item_valid_after_retries": True}


def neutralise_revision_call():
    return patch.object(nss, "start_kept", lambda wording, revision, k: True)


# ---------------------------------------------------------------------------
# 768 (D-1011, plan section 1.3): the family guard of the Claude API generator (check_generator mode "api"), its
# roles read from the registry, passed through provenance_row and the assemble command; the default path unchanged.

REGISTRY = json.loads((ROOT / "config" / "agent_registry.json").read_text(encoding="utf-8"))
# fixture aliases, never a provider's id; the generator's matches a config/pricing.json row by its family word
GEN_ALIAS, ANN_A, ANN_B = ("claude-sonnet-fixture-generator", "claude-fixture-annotator-a",
                           "claude-fixture-annotator-b")


def _api_cfg(active=True):
    cfg = copy.deepcopy(_small_cfg())
    cfg["generation"]["api_generator"]["active"] = active
    return cfg


def _v2_inactive():
    """The v2 config with its API block set inactive (a fixture)."""
    cfg = ns.load_config(ns.CONFIG_V2_PATH)
    cfg["generation"]["api_generator"]["active"] = False
    return cfg


def _api_registry(alias=GEN_ALIAS, annotators=(ANN_A, ANN_B)):
    reg = copy.deepcopy(REGISTRY)
    block = CFG["generation"]["api_generator"]
    reg["tool_roles"][block["generator_role"]]["model"] = alias
    reg["tool_roles"][block["annotators_role"]]["models"] = list(annotators)
    return reg


def observe_api_family_guard():
    block = CFG["generation"]["api_generator"]
    reference = ns.api_roles(CFG)[3]

    def api(mid, alias=None, annotators=(ANN_A, ANN_B), family="claude", cfg=None):
        reg = _api_registry(mid if alias is None else alias, annotators)
        return _attempt(lambda: ns.check_generator(family, mid, cfg or _api_cfg(), mode="api", registry=reg))
    card = _card(nsc.SEEDS[0])
    prompt = ns.brief_of(card, CFG)
    reply_bytes = json.dumps(nsc.fixture_reply(card)).encode("utf-8")
    problems, built = ns.validate(card, nsc.fixture_reply(card), CFG)

    def row(family, mid, mode, cfg):
        with patch.object(ns, "load_config", lambda: cfg), \
                patch.object(ns, "api_roles", lambda c, registry=None, real=ns.api_roles: real(c, _api_registry())):
            return _attempt(lambda: ns.provenance_row(card, SET, prompt, reply_bytes, built, family=family,
                                                      model_id=mid, decoding={}, regeneration=0, cfg=cfg, mode=mode))

    def cli(family, mid, *extra, active=False):
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            tmp = Path(tmp)
            (tmp / "card.json").write_text(json.dumps(card), encoding="utf-8")
            (tmp / "p.md").write_text(prompt, encoding="utf-8")
            (tmp / "r.json").write_bytes(reply_bytes)
            if active:   # the command under an active block and the fixture split
                real_cfg = ns.load_config()
                real_cfg["generation"]["api_generator"]["active"] = True
                stack.enter_context(patch.object(ns, "load_config", lambda: real_cfg))
                stack.enter_context(patch.object(ns, "api_roles", lambda c, registry=None, real=ns.api_roles:
                                                 real(c, _api_registry())))
            with contextlib.redirect_stdout(io.StringIO()):
                return _attempt(lambda: ns.main(["assemble", "--set", SET, "--card", str(tmp / "card.json"),
                                                 "--prompt", str(tmp / "p.md"), "--reply", str(tmp / "r.json"),
                                                 "--set-dir", str(tmp / "sets" / SET), "--generator-family", family,
                                                 "--model-id", mid] + list(extra)))
    # D-1013: the shipped block is active and names its split; an inactive fixture block is still refused
    return {"shipped_block_not_active": [block["active"], api(GEN_ALIAS, cfg=_api_cfg(False))],
            "registry_owns_the_choice": [ns.api_roles(CFG)[1] == REGISTRY["tool_roles"][block["generator_role"]]["model"],
                                         ns.api_roles(CFG)[2] == REGISTRY["tool_roles"][block["annotators_role"]]["models"]
                                         and len(ns.api_roles(CFG)[2]) >= block["annotators_min"],
                                         reference is not None],
            "shipped_split_passes": _attempt(lambda: ns.check_generator(
                block["family"], ns.api_roles(CFG)[1], CFG, mode="api")),
            # the v2 config (D-1018, D-1025): the same block and roles, active, its split passing; an inactive copy refused
            "v2_shipped_split_passes": [CFG2["generation"]["api_generator"] == dict(block),
                                        ns.api_roles(CFG2)[1:] == ns.api_roles(CFG)[1:],
                                        _attempt(lambda: ns.check_generator(block["family"], ns.api_roles(CFG2)[1],
                                                                            CFG2, mode="api")),
                                        _attempt(lambda: ns.check_generator(block["family"], ns.api_roles(CFG2)[1],
                                                                            _v2_inactive(), mode="api"))],
            "active_split_passes": api(GEN_ALIAS),
            "four_annotators_pass": api(GEN_ALIAS, annotators=(ANN_A, ANN_B, ANN_A + "-c", ANN_B + "-d")),
            "family_differs": api(GEN_ALIAS, family="olmo"),
            "id_without_the_family": api("fixture-generator"),
            "qwen_phi_gpt_still_refused": [api("claude-qwen-fixture"), api("claude-phi-fixture"),
                                           api("claude-gpt-fixture")],
            "dated_refused": api(GEN_ALIAS + "-20261101"),
            "not_the_registry_alias": api(GEN_ALIAS, alias="claude-fixture-other"),
            "cloud_reference_refused": api(reference),
            "annotator_refused": api(ANN_A),
            "annotators_fail_closed": [api(GEN_ALIAS, annotators=()), api(GEN_ALIAS, annotators=(ANN_A,)),
                                       api(GEN_ALIAS, annotators=(ANN_A, ANN_A)),
                                       api(GEN_ALIAS, annotators=(ANN_A, ANN_B, "claude-c", "claude-d", "claude-e"))],
            "default_path_unchanged": [_attempt(lambda: ns.check_generator("olmo", "olmo-fixture", CFG)),
                                       _attempt(lambda: ns.check_generator("claude", GEN_ALIAS, CFG)),
                                       _attempt(lambda: ns.check_generator("claude", GEN_ALIAS, _api_cfg()))],
            "provenance_row_passes_the_mode": [problems == [], row("claude", GEN_ALIAS, "api", _api_cfg()),
                                               row("claude", GEN_ALIAS, None, _api_cfg()),
                                               row("claude", GEN_ALIAS, "api", _api_cfg(False))],
            "assemble_passes_the_mode": [cli("olmo", "olmo-fixture"),
                                         cli("olmo", "olmo-fixture", "--generator-mode", "api"),
                                         cli("claude", GEN_ALIAS, "--generator-mode", "api"),
                                         cli("claude", GEN_ALIAS, "--generator-mode", "api", active=True),
                                         cli("claude", GEN_ALIAS, active=True)]}


def expected_api_family_guard():
    return {"shipped_block_not_active": [True, "refused"], "registry_owns_the_choice": [True, True, True],
            "shipped_split_passes": "ok", "v2_shipped_split_passes": [True, True, "ok", "refused"],
            "active_split_passes": "ok", "four_annotators_pass": "ok", "family_differs": "refused",
            "id_without_the_family": "refused", "qwen_phi_gpt_still_refused": ["refused"] * 3,
            "dated_refused": "refused", "not_the_registry_alias": "refused", "cloud_reference_refused": "refused",
            "annotator_refused": "refused", "annotators_fail_closed": ["refused"] * 4,
            "default_path_unchanged": ["ok", "refused", "refused"],
            "provenance_row_passes_the_mode": [True, "ok", "refused", "refused"],
            "assemble_passes_the_mode": ["ok", "refused", "refused", "ok", "refused"]}


def neutralise_api_family_guard():
    return patch.object(ns, "_check_api_generator", lambda fam, mid, gen, registry=None: (fam, mid))


# ---------------------------------------------------------------------------
# 769 (D-1011, plan section 1.4): the Claude API callable on a mocked client only (no network, no key file): one
# reply record per call, the key never written, no seed sent, the cost from the pricing rows, a dated alias and the
# shipped (not active) block refused before any key is read, and the spend lines check_api_key reads.

FIXTURE_KEY = "FIXTUREKEY" + "0" * 6 + "NOTAREALVALUE"   # no provider's key form; only its absence is proved


class _FakeClient:
    """A mocked Anthropic client: the live list it is given, and replies from `answer(prompt)` with a usage."""

    def __init__(self, answer, live, fail=False, record=None, served=None):
        from types import SimpleNamespace as NS
        self.listed, self.requests, self.fail, self.answer = 0, [], fail, answer
        self.retrieved, self.served = [], served

        def listing():
            self.listed += 1
            return [NS(id=i) for i in live]

        def retrieve(model):
            self.retrieved.append(model)
            return _Record(dict({"id": model, "display_name": "fixture", "type": "model"}, **(record or {})))
        self.models = NS(list=listing, retrieve=retrieve)
        self.messages = NS(create=self._create)

    def _create(self, **kw):
        from types import SimpleNamespace as NS
        self.requests.append(kw)
        if self.fail:
            raise RuntimeError("connection refused while sending with key " + FIXTURE_KEY)
        prompt = kw["messages"][0]["content"]
        text = self.answer(prompt)
        return NS(content=[NS(type="text", text=text)], stop_reason="end_turn", model=self.served or kw["model"],
                  usage=NS(input_tokens=len(prompt) // 4, output_tokens=max(1, len(text) // 4),
                           cache_read_input_tokens=0, cache_creation_input_tokens=0))


class _Record:
    """A model record as the SDK gives it: to_dict(mode=...) of its fields."""

    def __init__(self, fields):
        self.fields = fields

    def to_dict(self, mode=None):
        return dict(self.fields)


DEPRECATION_READ = "https://docs.example.invalid/deprecations, 2026-11-27, not deprecated"


class _Ctx:
    def __init__(self, texts):
        self.texts = texts

    def private_text(self, name):
        return self.texts.get(name)


def observe_api_callable():
    import neg_synth_api as napi
    import reply_records
    import cost_tracker
    import cloud_reference_spend as spend
    import standing_orders_check as soc
    card = _card(nsc.SEEDS[0])
    cfg, reg = _api_cfg(), _api_registry()
    loads = {"n": 0}

    def key_loader():
        loads["n"] += 1
        return FIXTURE_KEY, "SHIMMER_CONFIG_PATH"

    def start(run_dir, client, cfg=cfg, reg=reg, cap=5.0):
        return napi.ApiGenerator(napi.RunContext(run_dir, "neg-synth-api-fixture"), cap, cfg=cfg, registry=reg,
                                 client=client, key_loader=key_loader,
                                 deprecation_checked=DEPRECATION_READ).for_item(card["item_id"])
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        client = _FakeClient(small_fake(card), [GEN_ALIAS, ANN_A])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            gen = start(tmp / "run", client)
            reply, record = nss.generate_item(card, cfg, gen, engine=napi.CharEngine())
        folder = tmp / "run" / "audit" / reply_records.DIRNAME
        recs = reply_records.records(folder)
        texts = [p.read_text(encoding="utf-8") for p in folder.glob("*.json")]
        made = [c for c in record["call_log"] if not c.get("refused")]
        want_cost = sum(cost_tracker._calc_cost("claude", len(q["messages"][0]["content"]) // 4,
                                                max(1, len(client.answer(q["messages"][0]["content"])) // 4),
                                                model=GEN_ALIAS, backend="claude_api") for q in client.requests)
        # a failed call: recorded with its error scrubbed of the key, and the step stops
        failing = start(tmp / "fail", _FakeClient(small_fake(card), [GEN_ALIAS], fail=True))
        try:
            failing.generate("a prompt", max_new_tokens=16)
            stopped = "sent"
        except napi.ApiStop as exc:
            stopped = "stopped" if FIXTURE_KEY not in str(exc) else "key in the stop"
        fail_texts = [p.read_text(encoding="utf-8") for p in (tmp / "fail" / "audit" / reply_records.DIRNAME)
                      .glob("*.json")]
        before = loads["n"]
        dated_client = _FakeClient(small_fake(card), [GEN_ALIAS + "-20261101"])
        dated = _attempt(lambda: start(tmp / "d", dated_client, reg=_api_registry(alias=GEN_ALIAS + "-20261101")))
        shipped = _attempt(lambda: start(tmp / "s", dated_client, cfg=_api_cfg(False)))   # an inactive block (fixture)
        shipped_v2 = _attempt(lambda: start(tmp / "s2", dated_client, cfg=_v2_inactive()))   # the v2 config's, inactive
        no_key_read = loads["n"] == before and dated_client.listed == 0 and dated_client.requests == []
        gone = _FakeClient(small_fake(card), [ANN_A])
        try:
            start(tmp / "g", gone)
            deprecated = "ran"
        except napi.ApiStop:
            deprecated = "stopped"
        tiny = _FakeClient(small_fake(card), [GEN_ALIAS])
        try:
            start(tmp / "c", tiny, cap=1e-9).generate("a prompt of some length", max_new_tokens=64)
            capped = "sent"
        except napi.ApiStop:
            capped = "stopped" if tiny.requests == [] else "sent then stopped"
        # the spend lines
        store = tmp / "private" / spend.STORE_NAME
        store.parent.mkdir()
        store.write_text(json.dumps({"event": "ceiling", "time_utc": "2026-11-27T00:00:00+00:00",
                                     "ceiling_usd": 20.0, "warning_usd": 15.0}) + "\n", encoding="utf-8")
        heading = "## 2026-11-27 12:00 fixture paid step"
        intent = napi.open_spend(store, "run-a", 3.0, gen.key_source, heading, tmp / "run")
        close = napi.close_spend(store, "run-a", gen.spent_usd, gen.key_source, heading, gen.alias, True)
        again = "refused"
        try:
            napi.open_spend(store, "run-b", 1.0, gen.key_source, heading, tmp / "run")
            again = "opened"
        except napi.ApiStop:
            pass
        rows = spend.read(store)
        approved = "# FOR_SECKIN\n\n%s\n\nSeckin: evet (27 November 2026 12:05)\n" % heading
        names = {"SHIMMER_CONFIG_PATH"}
        ok_check = soc.check_api_key(_Ctx({spend.STORE_NAME: store.read_text(encoding="utf-8"),
                                          "FOR_SECKIN.md": approved}), names)[0]
        no_evet = soc.check_api_key(_Ctx({spend.STORE_NAME: store.read_text(encoding="utf-8"),
                                         "FOR_SECKIN.md": "# FOR_SECKIN\n\n%s\n" % heading}), names)[0]
        return {"item_valid": ns.reply_problems(card, reply, cfg) == [],
                "one_record_per_call": len(recs) == len(made) == len(client.requests) == len(gen.calls) > 0,
                "records_name_agent_alias_item": all(r["agent"] == napi.AGENT and r["model_id"] == GEN_ALIAS
                                                     and r["doc_id"] == card["item_id"] and r["phase"] == napi.PHASE
                                                     for r in recs),
                "no_seed_no_prefill_sent": all(set(q) == {"model", "max_tokens", "messages"}
                                               and len(q["messages"]) == 1 for q in client.requests)
                and all(r["decoding"]["seed"].startswith("not sent") and r["decoding"]["answer_seed"]
                        .startswith("not sent") for r in recs),
                "allowance_sent": [q["max_tokens"] for q in client.requests] == [c["allowance"] for c in made],
                "alias_sent": {q["model"] for q in client.requests} == {GEN_ALIAS},
                "cost_from_pricing": abs(gen.spent_usd - want_cost) < 1e-6 and gen.spent_usd > 0,
                "key_source_named": gen.key_source == "SHIMMER_CONFIG_PATH",
                "key_never_written": not any(FIXTURE_KEY in t for t in texts + fail_texts)
                and FIXTURE_KEY not in out.getvalue() + json.dumps(record) + json.dumps(gen.calls),
                "failed_call_recorded_and_stopped": [stopped, len(fail_texts)],
                "dated_and_shipped_refused_before_the_key": [dated, shipped, shipped_v2, no_key_read],
                "deprecated_stops": deprecated, "cap_holds": capped,
                "spend_lines_carry_the_fields": all(l.get("run_id") and l.get("key_source") == "SHIMMER_CONFIG_PATH"
                                                    and l.get("seckin_approved") == {"heading": heading}
                                                    for l in (intent, close)),
                "store_reads_them": [r["event"] for r in rows] == ["ceiling", "intent", "close"],
                "one_evet_one_run": again,
                "check_api_key": [ok_check, no_evet]}


def expected_api_callable():
    return {"item_valid": True, "one_record_per_call": True, "records_name_agent_alias_item": True,
            "no_seed_no_prefill_sent": True, "allowance_sent": True, "alias_sent": True, "cost_from_pricing": True,
            "key_source_named": True, "key_never_written": True, "failed_call_recorded_and_stopped": ["stopped", 1],
            "dated_and_shipped_refused_before_the_key": ["refused", "refused", "refused", True],
            "deprecated_stops": "stopped",
            "cap_holds": "stopped", "spend_lines_carry_the_fields": True, "store_reads_them": True,
            "one_evet_one_run": "refused", "check_api_key": [True, False]}


def neutralise_api_callable():
    import neg_synth_api as napi
    return patch.object(napi, "_scrub", lambda text, key: str(text or ""))


# ---------------------------------------------------------------------------
# The two code reviews of the D-1011 commits (Opus, Sonnet): one proof per fix, each in the group of its section.


def _fix_item(generate, cfg=None, retries=1):
    card = _card(nsc.SEEDS[0])
    return card, nss.generate_item(card, cfg or _small_cfg(retries=retries), generate)


def _two_slot_article(card):
    return next(a for a in ns.brief_view(card)["articles"] if not a["agreed"] and len(a["slots"]) >= 2)


def observe_retry_order():
    """A round holding a slot unit (wording y broken) and a revision unit (revision x missed its start) of one
    article: the revision of x is asked after y is written again, so its prompt carries y's new wording."""
    card = _card(nsc.SEEDS[0])
    art = _two_slot_article(card)
    x, y = art["slots"][0], art["slots"][1]
    lab = nss.load_small(CFG)["labels"]
    fix, other = nsc.fixture_reply(card), nsc.fixture_reply(card, salt="y")
    body, new = fix["articles"][art["id"]], other["articles"][art["id"]]["wordings"][y]
    title, base, prompts, state = fix["titles"][art["id"]], small_fake(card), [], {"miss": True}
    x_start = nss.revision_start(body["wordings"][x]["wording"], CFG)[1]

    def generate(prompt):
        prompts.append(prompt)
        if "Write one lead-in sentence" in prompt and '"%s"' % title in prompt:
            text = base(prompt)
            return text.replace(lab["wording"] + ": " + body["wordings"][y]["wording"],
                                lab["wording"] + ": [broken] " + body["wordings"][y]["wording"])
        if "Form to fill:" in prompt and lab["wording"] + ":" in prompt.split("Form to fill:")[1]:
            return "%s: %s" % (lab["wording"], new["wording"])
        start = revision_start_of(prompt)
        if start is not None and new["wording"].startswith(start + " "):
            return "%s: %s" % (lab["revision"], new["revision"])
        if start == x_start and state["miss"]:
            state["miss"] = False
            return "%s: %s" % (lab["revision"], " ".join(body["wordings"][x]["revision"].split()[1:]))
        return base(prompt.replace(new["wording"], body["wordings"][y]["wording"]))
    reply, record = nss.generate_item(card, _small_cfg(retries=1), generate)
    x_retry = [p for p in prompts if revision_start_of(p) == x_start and "needs to be written again" in p]
    return {"x_revision_retried_once": len(x_retry) == 1,
            "asked_after_the_new_wording": bool(x_retry) and new["wording"] in x_retry[0]
            and "[broken]" not in x_retry[0],
            "order": [k for (k, _key), _v in nss._retry_order({("title", "A1"): 0, ("revision", "A1.1"): 0,
                                                                ("slot", "A1.2"): 0, ("chapeau", "A1"): 0})],
            "item_valid": ns.reply_problems(card, reply, _small_cfg()) == []}


def expected_retry_order():
    return {"x_revision_retried_once": True, "asked_after_the_new_wording": True,
            "order": ["chapeau", "slot", "title", "revision"], "item_valid": True}


def neutralise_retry_order():
    return patch.object(nss, "_retry_order", lambda todo: sorted(todo.items()))


def observe_revision_overlap_code():
    """Only the revision's tail shares a 5-gram with the lead-in: small mode names the revision (routed to the
    revision unit), single mode keeps attempt 4's overlap_chapeau code."""
    card = _card(nsc.SEEDS[0])
    reply = nsc.fixture_reply(card)
    art = [a for a in ns.brief_view(card)["articles"] if not a["agreed"]][0]
    x = art["slots"][0]
    body = reply["articles"][art["id"]]
    k, start = nss.revision_start(body["wordings"][x]["wording"], CFG)
    body["wordings"][x]["revision"] = start + " " + " ".join(body["chapeau"].split()[:8])
    small = ns.reply_problems(card, reply, _small_cfg())
    single = ns.reply_problems(card, reply, CFG)
    return {"small_names_the_revision": ns.REVISION_CHAPEAU + ":" + x in small
            and "overlap_chapeau:" + x not in small,
            "routed_to_the_revision": nss.unit_of(ns.REVISION_CHAPEAU + ":" + x)[:2] == ("revision", x),
            "single_unchanged": "overlap_chapeau:" + x in single and ns.REVISION_CHAPEAU + ":" + x not in single,
            "wording_overlap_still_the_wordings": ns._chapeau_codes("A1.1", body["chapeau"], "", ns._grams(
                body["chapeau"]), True) == ["overlap_chapeau:A1.1"]}


def expected_revision_overlap_code():
    return {"small_names_the_revision": True, "routed_to_the_revision": True, "single_unchanged": True,
            "wording_overlap_still_the_wordings": True}


def neutralise_revision_overlap_code():
    real = ns._chapeau_codes
    return patch.object(ns, "_chapeau_codes", lambda x, w, r, c, small: real(x, w, r, c, False))


def observe_short_wording_to_slot():
    """A wording that passes its own checks but gives no Python start (five scorer tokens, under a fixture band):
    no revision call is made for it, the retry asks the wording again (slot, reason no_start) without spending the
    revision's retry, and the revision is then asked from the new wording."""
    card = _card(nsc.SEEDS[0])
    art = [a for a in ns.brief_view(card)["articles"] if not a["agreed"]][0]
    x = art["slots"][0]
    lab = nss.load_small(CFG)["labels"]
    fix = nsc.fixture_reply(card)
    full = fix["articles"][art["id"]]["wordings"][x]["wording"]
    short = " ".join(full.split()[:5])
    cfg = _small_cfg(retries=1)
    cfg["generation"]["word_bands"]["wording"] = [1, 40]
    base, prompts, state = small_fake(card), [], {"done": False}
    title = fix["titles"][art["id"]]

    def generate(prompt):
        prompts.append(prompt)
        if "Write one lead-in sentence" in prompt and '"%s"' % title in prompt and not state["done"]:
            state["done"] = True
            return base(prompt).replace(lab["wording"] + ": " + full, lab["wording"] + ": " + short, 1)
        if "Form to fill:" in prompt and lab["wording"] + ":" in prompt.split("Form to fill:")[1]:
            return "%s: %s" % (lab["wording"], full)
        return base(prompt.replace(short + "\n", full + "\n"))
    reply, record = nss.generate_item(card, cfg, generate)
    view = ns.brief_view(card)
    routed = nss._route_no_start({("revision", x): (set(), "reply_form")}, view,
                                 {"titles": {}, "articles": {art["id"]: {"wordings": {x: {"wording": short}}}}}, cfg)
    return {"routed_to_the_slot": routed == {("slot", x): (set(), "no_start")},
            "no_revision_call_for_the_short_wording": not any(
                revision_start_of(p) and short.startswith(revision_start_of(p)) for p in prompts),
            "slot_retried": record["retries_by_kind"].get("retry_slot") == 1,
            "revision_asked_from_the_new_wording": record["retries_by_kind"].get("retry_revision") == 1,
            "item_valid": ns.reply_problems(card, reply, cfg) == []}


def expected_short_wording_to_slot():
    return {"routed_to_the_slot": True, "no_revision_call_for_the_short_wording": True, "slot_retried": True,
            "revision_asked_from_the_new_wording": True, "item_valid": True}


def neutralise_short_wording_to_slot():
    return patch.object(nss, "_route_no_start", lambda units, view, reply, cfg: units)


def observe_revision_call_limit():
    """A round holding both the slot unit and the revision unit of one slot (its wording broken, so its revision
    could not be asked): the slot retry asks the revision once, and no second revision call is made for it."""
    card = _card(nsc.SEEDS[0])
    art = [a for a in ns.brief_view(card)["articles"] if not a["agreed"]][0]
    y = art["slots"][0]
    lab = nss.load_small(CFG)["labels"]
    fix, other = nsc.fixture_reply(card), nsc.fixture_reply(card, salt="y")
    old, new = fix["articles"][art["id"]]["wordings"][y], other["articles"][art["id"]]["wordings"][y]
    title, base, prompts = fix["titles"][art["id"]], small_fake(card), []

    def generate(prompt):
        prompts.append(prompt)
        if "Write one lead-in sentence" in prompt and '"%s"' % title in prompt:
            return base(prompt).replace(lab["wording"] + ": " + old["wording"],
                                        lab["wording"] + ": [broken] " + old["wording"])
        if "Form to fill:" in prompt and lab["wording"] + ":" in prompt.split("Form to fill:")[1]:
            return "%s: %s" % (lab["wording"], new["wording"])
        start = revision_start_of(prompt)
        if start is not None and new["wording"].startswith(start + " "):
            return "%s: %s" % (lab["revision"], new["revision"])
        return base(prompt.replace(new["wording"], old["wording"]))
    reply, record = nss.generate_item(card, _small_cfg(retries=1), generate)
    new_start = nss.revision_start(new["wording"], CFG)[1]
    asked = [p for p in prompts if revision_start_of(p) == new_start]
    return {"revision_calls_of_the_new_wording": len(asked), "within_one_plus_the_limit": len(
                [p for p in prompts if revision_start_of(p) and (old["wording"].startswith(revision_start_of(p))
                 or ("[broken] " + old["wording"]).startswith(revision_start_of(p))
                 or new["wording"].startswith(revision_start_of(p)))]) <= 1 + 1,
            "item_valid": ns.reply_problems(card, reply, _small_cfg()) == []}


def expected_revision_call_limit():
    return {"revision_calls_of_the_new_wording": 1, "within_one_plus_the_limit": True, "item_valid": True}


def neutralise_revision_call_limit():
    return patch.object(nss, "_covered_dropped", lambda todo, tries, limit: todo)


def observe_annotator_entries():
    ref = ns.api_roles(CFG)[3]

    def api(annotators):
        reg = _api_registry(annotators=annotators)
        return _attempt(lambda: ns.check_generator("claude", GEN_ALIAS, _api_cfg(), mode="api", registry=reg))
    card = _card(nsc.SEEDS[0])
    _problems, built = ns.validate(card, nsc.fixture_reply(card), CFG)

    def row(annotators):
        reg = _api_registry(annotators=annotators)
        with patch.object(ns, "api_roles", lambda c, registry=None, real=ns.api_roles: real(c, reg)):
            r = ns.provenance_row(card, SET, "p", b"r", built, family="claude", model_id=GEN_ALIAS, decoding={},
                                  regeneration=0, cfg=_api_cfg(), mode="api")
        return r["annotator_is_cloud_reference"]
    return {"good": api((ANN_A, ANN_B)), "non_string": api((ANN_A, 7)), "blank": api((ANN_A, "  ")),
            "dated": api((ANN_A, ANN_B + "-20261101")), "other_family": api((ANN_A, "gpt-fixture-annotator")),
            "duplicate": api((ANN_A, ANN_A)), "none": api(()),
            # D-1002: an annotator may be the cloud reference's model (recorded), the generator may not
            "annotator_is_the_reference_accepted": api((ANN_A, ref)),
            "recorded_in_provenance": [row((ANN_A, ref)), row((ANN_A, ANN_B))],
            "generator_is_the_reference_refused": _attempt(lambda: ns.check_generator(
                "claude", ref, _api_cfg(), mode="api", registry=_api_registry(alias=ref, annotators=(ANN_A, ref)))),
            "generator_is_an_annotator_refused": api((GEN_ALIAS, ANN_B))}


def expected_annotator_entries():
    return {"good": "ok", "non_string": "refused", "blank": "refused", "dated": "refused", "other_family": "refused",
            "duplicate": "refused", "none": "refused", "annotator_is_the_reference_accepted": "ok",
            "recorded_in_provenance": [True, False], "generator_is_the_reference_refused": "refused",
            "generator_is_an_annotator_refused": "refused"}


def neutralise_annotator_entries():
    return patch.object(ns, "_check_annotators", lambda annotators, family, reference, lo, hi:
                        [str(a).lower() for a in annotators or [None]])


class _FakeAnthropic:
    """A stand-in for the SDK module: its client records what it was built with and which credential variables
    the environment still held at that moment (names only)."""

    def __init__(self, client):
        self.built, self.client = [], client
        outer = self

        class Anthropic:
            def __init__(self, **kw):
                outer.built.append({"kw": kw, "env": sorted(k for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN",
                                                                        "ANTHROPIC_BASE_URL") if k in os.environ)})
                self.models, self.messages = outer.client.models, outer.client.messages
        self.Anthropic = Anthropic


def observe_api_client_environment():
    import neg_synth_api as napi
    import cloud_reference
    card = _card(nsc.SEEDS[0])
    fake = _FakeAnthropic(_FakeClient(small_fake(card), [GEN_ALIAS]))
    planted = {"ANTHROPIC_API_KEY": "planted-env-value", "ANTHROPIC_AUTH_TOKEN": "planted-env-token",
               "ANTHROPIC_BASE_URL": "https://planted.example.invalid"}
    with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, {"anthropic": fake}), \
            patch.dict(os.environ, planted):
        napi.ApiGenerator(napi.RunContext(tmp, "env-fixture"), 1.0, cfg=_api_cfg(), registry=_api_registry(),
                          key_loader=lambda: (FIXTURE_KEY, "SHIMMER_CONFIG_PATH"),
                          deprecation_checked=DEPRECATION_READ)
        gone = [k for k in planted if k in os.environ]
    kw = fake.built[0]["kw"] if fake.built else {}
    return {"built_once": len(fake.built), "env_cleared_before_build": fake.built[0]["env"] if fake.built else None,
            "variables_gone": gone, "base_url_fixed": kw.get("base_url") == cloud_reference.API_BASE_URL,
            "no_token": "auth_token" in kw and kw["auth_token"] is None, "key_is_the_rules": kw.get("api_key") == FIXTURE_KEY,
            "no_retry": kw.get("max_retries") == 0}


def expected_api_client_environment():
    return {"built_once": 1, "env_cleared_before_build": [], "variables_gone": [], "base_url_fixed": True,
            "no_token": True, "key_is_the_rules": True, "no_retry": True}


def neutralise_api_client_environment():
    import cloud_reference
    return patch.object(cloud_reference, "clear_environment", lambda: None)


def observe_api_deprecation():
    import neg_synth_api as napi
    card = _card(nsc.SEEDS[0])
    loads = {"n": 0}

    def start(client, reading=DEPRECATION_READ):
        def key_loader():
            loads["n"] += 1
            return FIXTURE_KEY, "SHIMMER_CONFIG_PATH"
        with tempfile.TemporaryDirectory() as tmp:
            try:
                napi.ApiGenerator(napi.RunContext(tmp, "dep-fixture"), 1.0, cfg=_api_cfg(), registry=_api_registry(),
                                  client=client, key_loader=key_loader, deprecation_checked=reading)
                return "ran"
            except napi.ApiStop:
                return "stopped"
    listed_deprecated = _FakeClient(small_fake(card), [GEN_ALIAS], record={"deprecated_at": "2026-12-01"})
    good = _FakeClient(small_fake(card), [GEN_ALIAS])
    result = {"listed_but_deprecated_stops": start(listed_deprecated),
              "record_read": listed_deprecated.retrieved == [GEN_ALIAS], "clean_record_runs": start(good)}
    before = loads["n"]
    result["no_page_reading_stops_before_the_key"] = [start(good, None), start(good, "not deprecated"),
                                                      loads["n"] == before]
    return result


def expected_api_deprecation():
    return {"listed_but_deprecated_stops": "stopped", "record_read": True, "clean_record_runs": "ran",
            "no_page_reading_stops_before_the_key": ["stopped", "stopped", True]}


def neutralise_api_deprecation():
    import neg_synth_api as napi
    return patch.object(napi, "check_model_record", lambda client, model, reading: {})


def observe_api_served_ids():
    import neg_synth_api as napi
    import reply_records
    card = _card(nsc.SEEDS[0])
    served = GEN_ALIAS + "-served-fixture"
    client = _FakeClient(lambda prompt: "TITLE: a fixture answer", [GEN_ALIAS], served=served)
    with tempfile.TemporaryDirectory() as tmp:
        gen = napi.ApiGenerator(napi.RunContext(tmp, "ids-fixture"), 1.0, cfg=_api_cfg(), registry=_api_registry(),
                                client=client, key_loader=lambda: (FIXTURE_KEY, "SHIMMER_CONFIG_PATH"),
                                deprecation_checked=DEPRECATION_READ)
        gen.generate("a prompt for the served id", max_new_tokens=32)
        recs = reply_records.records(Path(tmp) / "audit" / reply_records.DIRNAME)
    return {"record_alias": [r["model_id"] for r in recs] == [GEN_ALIAS],
            "record_names_live_and_served": all(GEN_ALIAS in r["model_mode"] and served in r["model_mode"]
                                                and "exact" in r["model_mode"] for r in recs) and len(recs) == 1,
            "calls_name_them": [(c["alias"], c["live_model_id"], c["served_model_id"]) for c in gen.calls]
            == [(GEN_ALIAS, GEN_ALIAS, served)]}


def expected_api_served_ids():
    return {"record_alias": True, "record_names_live_and_served": True, "calls_name_them": True}


def neutralise_api_served_ids():
    import neg_synth_api as napi
    return patch.object(napi.ApiGenerator, "_mode", lambda self, served: "live")


PROOFS = {"round_trip": "730", "generator_blind": "731", "model_and_decoding": "732", "trial_declared": "733",
          "first_pass_rate": "734", "small_calls": "735", "single_identical": "736", "retry_recorded": "737",
          "option_mark_boundary": "738", "pass_small": "739", "token_budget": "740", "allowances": "741",
          "seed_and_cut": "742", "example_copy": "743", "preflight": "744", "stage": "745", "small_read": "746",
          "small_measure": "747", "small_stop_line": "748", "single_mark_identical": "749",
          "pairs_by_order": "750", "parse_expected_only": "751", "statement_follows_wording": "752",
          "declared_positions": "753", "config_required": "754", "first_call_carries_the_id": "755",
          "stage_and_folder": "756", "sealed_main_no_variable": "757",
          "slots_with_a_gap_or_swapped_fail": "758", "parse_loss_on_its_own": "759",
          "call_mode_option": "760", "stage_files": "761", "rehearsal_small": "762", "summary_cards_digest": "763",
          "pool_guard": "764", "schema_v2": "765", "validator_mask": "766",
          "revision_call": "767", "api_family_guard": "768",
          "api_callable": "769",
          # the code reviews of the D-1011 commits: each fix proved in its section's group
          "retry_order": "767", "revision_overlap_code": "767", "short_wording_to_slot": "767",
          "revision_call_limit": "767", "annotator_entries": "768", "api_client_environment": "769",
          "api_deprecation": "769", "api_served_ids": "769"}


def run_group(number):
    space, done = globals(), []
    for name in sorted(n for n, num in PROOFS.items() if num == str(number)):
        observe, expected, neutralise = space["observe_" + name], space["expected_" + name], space["neutralise_" + name]
        try:
            first = observe()
            with neutralise():
                try:
                    broken = observe()
                except Exception as exc:  # noqa: BLE001 - a neutralised proof may raise; that is its failure
                    broken = "raised %s" % type(exc).__name__
            again = observe()
        except Exception as exc:  # noqa: BLE001
            return "FAIL", "%s: %s %s" % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return "FAIL", "%s as built: %s" % (name, str(first)[:900])
        if broken == expected():
            return "FAIL", "%s still passes when neutralised" % name
        if again != expected():
            return "FAIL", "%s after restore: %s" % (name, str(again)[:400])
        done.append(name)
    if not done:
        return "FAIL", "no proof is named for check %s" % number
    return "PASS", "%d proof(s), each neutralise, fail, restore, pass, no model: %s (D-955)" % (len(done), ", ".join(done))


if __name__ == "__main__":
    for n in ("730", "731", "732", "733", "734", "735", "736", "737", "738", "739", "740", "741", "742", "743", "744",
              "745", "746", "747", "748", "749", "750", "751", "752", "753", "754", "755", "756", "757", "758", "759", "760", "761", "762", "763", "764", "765", "766", "767", "768", "769"):
        print(n, run_group(n))
