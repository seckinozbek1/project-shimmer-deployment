#!/usr/bin/env python3
"""The synthetic generator's pass on the sealed replay pass (D-955, NEG-SYNTH-A; the 24-item OLMo generation trial).

The label pass's pattern (neg_synth_label_pass.py), for the other side of the same-family rule. The generator is the
OLMo model already sealed on the rented file system; the labeller, also OLMo, runs in a SEPARATE sealed pass of its
own and never sees this pass's prompts, metadata or model id. An exposed B1 bundle sealed with `--replay-prompts
<this file>`; replay_prompts.py hands a file of this schema to `run` here, so no bound controller file changes.

The split, so nothing on the instance needs the laptop's role folders:
  - laptop, before the seal (tools/neg_synth_gen.py `build-pass`): the trial set's cards are read where role S keeps
    them, each brief is rendered from the card's STRUCTURE alone (neg_synth.brief_of: no stance, fate, red-line
    mark, persona, key or seed) and held equal to the one the assembler will later require, and the briefs are
    written here with the generator block of config/neg_synth.json and the pre-registration's digest;
  - instance (`run`): the declared generator resolved from the SEALED model cache only (the run's network is denied
    and the hub is offline), the first candidate whose snapshot is sealed, whose config the pinned transformers
    knows, whose card states the declared terms and whose id passes tools/neg_synth.check_generator (a Qwen, Phi,
    Claude, GPT, a family other than the declared one or a dated id is refused); decoding read at call time from
    the frozen decoding declaration (DECODING-A, scripts/decoding_policy.py), never typed here; one reply record
    per call (REPLIES-A) and replay_measurement.json with digests and counts only;
  - laptop, after the fetch (tools/neg_synth_gen.py `read-pass`): each saved reply, held to the digest the pass
    recorded, written as the prompt and reply files `neg_synth.py assemble` reads, with the generation record.

The generator never sees a label: the file carries no key of the hidden part of a card at any depth, and the
validator, the labels and the key stay on the laptop. Nothing here prints a text, a quote, an item id or a label:
counts and digests only.

Small-call mode (D-999; a prompts file carrying the optional `small_calls` block, written by `build-pass` only when
config/neg_synth.json generation.call_mode is "small_calls"; a file without the block is the one-prompt pass above,
byte for byte): the pass drives neg_synth_small.generate_item inside the one sealed pass. The file carries, beside
the prompts, the small-call template, its limits, the slice of the validator's config and one structure-only card
view per item (the fields the brief and the form validator read, never a stance, fate, key, persona or seed), so the
validator runs on the machine and the key never travels. Each item is many small calls; later calls carry the
earlier replies. Every model call writes one reply record (REPLIES-A; doc id `<prompt id>.cNNN`, the item's first
call under the prompt id itself, the others declared as derived `audit` rows of the measurement, D-810). The
measurement records per call: kind, prompt_tokens, new_tokens, at_allowance, retry flag (and the allowance and a
refusal). The real tokenizer counts every call before it is made; a call whose prompt tokens plus its allowance pass
the declared limit is refused and counts as a failed field. Before any generation the pass asserts the model's
max_position_embeddings, records the generation_config.json content hash and asserts that every rendered prompt
holds exactly one start marker (the chat template's own: "<|endoftext|>" or the tokenizer's bos_token as the
template names it).

Staged smoke inside one rental: the stage is the `stage` argument of run(); without it, the prompts file's own
`small_calls.stage` (the replay pass's main gives no argument, and the sealed environment holds no SHIMMER_
variable). SHIMMER_GEN_STAGE, when set, must equal the file's stage (a disagreement refuses). The sequence on one
rental is two invocations on TWO prompts files built at once from the same cards, one per stage, both sealed, each
into its own NEW folder (a folder that exists is refused): the "first" file (item 1 only; its measurement is the
smoke's counts), then the "rest" file (the remaining items). Each such file holds only its own items and the pass runs
all of them, so each folder holds one item row per prompt, the item's first call under the prompt id and the later
calls as audit rows, which is what the runner's replay observation counts as complete; the two folders together hold
every item once. A file built for the stage "all" keeps the argument's slicing (first = its item 1, rest = the others).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPTS = ROOT / "scripts"
TOOLS = ROOT / "tools"
for _p in (str(HERE), str(SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth_label_pass as lp  # noqa: E402  (the one sealed-cache, preflight and stop-set code)

SCHEMA = "neg-synth-gen-pass-v1"
MEASUREMENT_SCHEMA = "neg-synth-gen-pass-measurement-v1"
MEASUREMENT_FILE = lp.MEASUREMENT_FILE
PROGRESS_FILE = "gen_progress.json"
AGENT_GEN = "NEG_SYNTH_GENERATOR"
PHASE = "neg_synth_generate"
PATH = lp.PATH
GENERATOR_KEYS = ("family", "candidates", "terms_required", "families_never_generator", "decoding")
DECODING_KEYS = {"policy_from", "max_new_tokens"}
PROMPT_KEYS = {"prompt_id", "set", "item_id", "prompt", "prompt_sha256", "regeneration"}
FILE_KEYS = {"schema", "written_at", "generator", "set", "trial", "prereg_sha256", "template_sha256",
             "prompt_count", "prompts"}
SMALL_KEY = "small_calls"
SMALL_SCHEMA = "neg-synth-gen-small-v2"
SMALL_SCHEMA_OLD = "neg-synth-gen-small-v1"
SMALL_BLOCK_KEYS = {"schema", "stage", "call_mode", "template", "retries_per_field", "validator_cfg", "items"}
STAGES = ("all", "first", "rest")
STAGE_ENV = "SHIMMER_GEN_STAGE"
PREFLIGHT_FAILED_FILE = "gen_preflight_failed.json"
VALIDATOR_CFG_KEYS = ("word_bands", "revision_share_band", "variants")
# Tables whose own keys are hidden-field names at any depth (labels, firm_limit, firm) travel as lists of
# [key, value] pairs under another name, and are restored on the machine.
LABELS_KEY, LABELS_KEY_IN_FILE = "labels", "line_labels"
# A key of a card's hidden part or of a label or key, at any depth of the file: the generator never sees one.
HIDDEN_KEYS = frozenset({"hidden", "declared_key", "persona", "fates", "removed_articles", "stances", "red_lines",
                         "firm", "trades", "seed", "card", "card_sha256", "labels", "label", "key", "answers",
                         "stance", "firm_limit", "stratum", "sampler_sha256"})
# What the model's own stop set governs: a policy naming another family's stop or pad ids is refused.
FOREIGN_STOP_KEYS = ("eos_token_id", "pad_token_id")
SET_NAME = lp.SET_NAME


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


# ---------------------------------------------------------------------------
# the model rule (the one tools/neg_synth.check_generator)


def _neg_synth():
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import neg_synth
    return neg_synth


def check_model(model_id, generator):
    """The generator's model: the declared family, a bare id, none of the families the system under test uses.
    The refusal is tools/neg_synth.check_generator's own, run over the file's generator block."""
    block = {"generation": {"generator_family": generator["family"],
                            "families_never_generator": generator["families_never_generator"]}}
    return _neg_synth().check_generator(generator["family"], model_id, block)[1]


# ---------------------------------------------------------------------------
# the file


def is_prompts_file(value):
    return isinstance(value, dict) and value.get("schema") == SCHEMA


def is_prompts_path(path):
    try:
        with open(path, "rb") as fh:
            head = fh.read(256)
    except OSError:
        return False
    return (b'"schema": "' + SCHEMA.encode() + b'"') in head or (b'"schema":"' + SCHEMA.encode() + b'"') in head


def check_no_hidden(value):
    """The generator's inputs hold no key of a card's hidden part, a label or a key, at any depth."""
    stack = [value]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            bad = sorted(k for k in node if k in HIDDEN_KEYS)
            if bad:
                raise ValueError("refused: the generation inputs carry a hidden or label field (%s)" % bad[0])
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)


def write_file(path, generator, set_name, prereg_sha256, template_sha256, prompts, small_calls=None):
    value = {"schema": SCHEMA, "written_at": _now(), "generator": {k: generator[k] for k in GENERATOR_KEYS},
             "set": set_name, "trial": True, "prereg_sha256": prereg_sha256, "template_sha256": template_sha256,
             "prompt_count": len(prompts), "prompts": prompts}
    if small_calls is not None:
        value[SMALL_KEY] = small_calls
    check_file(value)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return value


def check_file(value):
    """Every refusal of a generation prompts file; returns its prompts."""
    if not is_prompts_file(value):
        raise ValueError("not a generation pass file (%s)" % SCHEMA)
    if set(value) not in (FILE_KEYS, FILE_KEYS | {SMALL_KEY}):
        raise ValueError("the file carries other fields than %s" % sorted(FILE_KEYS))
    check_no_hidden(value)
    gen = value["generator"]
    if not isinstance(gen, dict) or set(gen) != set(GENERATOR_KEYS) or not gen["candidates"]:
        raise ValueError("the file's generator block is not the declared one")
    if set(gen["decoding"]) != DECODING_KEYS or int(gen["decoding"]["max_new_tokens"]) <= 0 \
            or not gen["decoding"]["policy_from"]:
        raise ValueError("the generator's decoding names a frozen policy and a reply allowance, nothing else")
    for repo in gen["candidates"]:
        check_model(repo, gen)
    if value["trial"] is not True or not SET_NAME.match(str(value["set"])):
        raise ValueError("a generation pass file is one declared trial set")
    if not re.fullmatch(r"[0-9a-f]{64}", str(value["prereg_sha256"])):
        raise ValueError("the file names the pre-registration by its SHA-256 (BETA_PREREG.md section 7)")
    prompts = value["prompts"]
    if not isinstance(prompts, list) or not prompts or value["prompt_count"] != len(prompts):
        raise ValueError("the file holds no prompt, or its count is wrong")
    ids, items = set(), set()
    for p in prompts:
        if set(p) != PROMPT_KEYS:
            raise ValueError("a prompt carries other fields than %s" % sorted(PROMPT_KEYS))
        if not isinstance(p["prompt"], str) or _sha(p["prompt"]) != p["prompt_sha256"]:
            raise ValueError("a prompt does not match its SHA-256")
        if p["set"] != value["set"] or p["prompt_id"] in ids or p["item_id"] in items \
                or type(p["regeneration"]) is not int or p["regeneration"] < 0:
            raise ValueError("a prompt repeats, names another set or carries a bad regeneration count")
        ids.add(p["prompt_id"])
        items.add(p["item_id"])
    if SMALL_KEY in value:
        check_small_block(value[SMALL_KEY], ids)
    return prompts


def check_small_block(block, prompt_ids):
    """The small-call block: its own keys, a known stage, one structure-only card view per prompt, the validator's
    config slice. Hidden fields were refused over the whole file already."""
    if isinstance(block, dict) and block.get("schema") == SMALL_SCHEMA_OLD:
        raise ValueError("the small-call block is %s, which lacks call_mode; rebuild the prompts file as %s"
                         % (SMALL_SCHEMA_OLD, SMALL_SCHEMA))
    if not isinstance(block, dict) or set(block) != SMALL_BLOCK_KEYS or block["schema"] != SMALL_SCHEMA:
        raise ValueError("the small-call block is not the declared one (%s)" % SMALL_SCHEMA)
    if block["stage"] not in STAGES:
        raise ValueError("the small-call stage is one of %s" % ", ".join(STAGES))
    if block["call_mode"] != "small_calls":
        raise ValueError("the small-call block records call_mode small_calls")
    if type(block["retries_per_field"]) is not int or block["retries_per_field"] < 0:
        raise ValueError("the small-call block declares retries_per_field as a whole number")
    cfg = block["validator_cfg"]
    if not isinstance(cfg, dict) or set(cfg) != {"generation"} or set(cfg["generation"]) != set(VALIDATOR_CFG_KEYS)             or not isinstance(cfg["generation"]["variants"], list):
        raise ValueError("the validator config slice is not the declared one")
    items = block["items"]
    if not isinstance(items, list) or {i.get("prompt_id") for i in items if isinstance(i, dict)} != set(prompt_ids) \
            or len(items) != len(prompt_ids) or any(set(i) != {"prompt_id", "card_view"} for i in items):
        raise ValueError("the small-call block holds one card view for each prompt")
    if LABELS_KEY in block["template"] or LABELS_KEY_IN_FILE not in block["template"]:
        raise ValueError("the small-call template carries its labels under %s" % LABELS_KEY_IN_FILE)


def read_file(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_prompts(path):
    return check_file(read_file(path))


# ---------------------------------------------------------------------------
# on the instance: the sealed cache, offline, the frozen decoding policy


def resolve(value, info=None):
    """The first declared candidate the sealed cache holds, that the pinned transformers can load, whose card
    states the declared terms and whose id passes check_model; every candidate passed over is counted by why.
    None resolving refuses the run."""
    gen = value["generator"]
    info = info or lp.sealed_info
    passed = {}
    for repo in gen["candidates"]:
        meta = info(repo) or {}
        why = ("not_sealed" if not meta.get("sealed") else "not_loadable" if not meta.get("loadable")
               else "other_terms" if str(meta.get("terms", "")).lower() != gen["terms_required"] else None)
        if why is None:
            return {"model_id": check_model(repo, gen), "revision": meta.get("revision"),
                    "terms": gen["terms_required"], "passed_over": passed}
        passed[repo] = why
    raise ValueError("refused: no declared generator candidate is sealed, loadable and %s (%s)"
                     % (gen["terms_required"], ", ".join("%s" % w for w in passed.values())))


def frozen_decoding(generator, policy=None):
    """The decoding of the run, read NOW from the frozen declaration under the backend the file names (DECODING-A):
    {status, source, sha256, kwargs, max_new_tokens}. A policy that names another family's stop set refuses, so the
    model's own stop set governs, as the frozen policies' own evaluation did for a family with no protocol."""
    import decoding_policy
    declared = generator["decoding"]
    got = (policy or decoding_policy.policy)(declared["policy_from"])
    kwargs = dict(got["kwargs"])
    if any(k in kwargs for k in FOREIGN_STOP_KEYS):
        raise ValueError("refused: the decoding policy %s names another family's stop set" % declared["policy_from"])
    if kwargs.get("do_sample") is not False or kwargs.get("num_beams") != 1:
        raise ValueError("refused: the generator decodes greedily with one beam")
    return {"status": got["status"], "source": got["source"], "sha256": got["sha256"], "backend": declared["policy_from"],
            "kwargs": kwargs, "max_new_tokens": int(declared["max_new_tokens"])}


def hf_generate(model_id, revision, decoding):
    """Generation with the sealed model on the instance's GPU (never in a proof)."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id, revision=revision, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(model_id, revision=revision, local_files_only=True,
                                                 torch_dtype=torch.bfloat16, device_map="cuda",
                                                 attn_implementation=PATH)
    model.eval()
    checked = lp.model_preflight(model_id, model, tok)
    generate = make_generate(model, tok, decoding)
    generate.preflight = checked
    return generate


def make_generate(model, tok, decoding):
    """`generate(prompt) -> {reply, prompt_tokens, new_tokens}` over a loaded model and tokenizer (the sealed
    generator on the instance; a fake tokenizer and model in the proofs). The kwargs are the frozen policy's, the
    allowance the declared one; nothing is typed here."""
    import torch

    def generate(prompt):
        ids = tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True,
                                      return_tensors="pt").to(model.device)
        kwargs = dict(decoding["kwargs"], attention_mask=torch.ones_like(ids),
                      max_new_tokens=int(decoding["max_new_tokens"]), pad_token_id=tok.eos_token_id)
        with torch.no_grad():
            gen = model.generate(ids, **kwargs)
        new = gen[0, ids.shape[1]:].tolist()
        return {"reply": tok.decode(new, skip_special_tokens=True), "prompt_tokens": int(ids.shape[1]),
                "new_tokens": len(new)}
    return generate


# ---------------------------------------------------------------------------
# small-call mode: the engine (the real tokenizer, the allowance, the seed) and the preflight


def _small():
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import neg_synth_small
    return neg_synth_small


def small_from_file(block):
    """The template dict neg_synth_small reads, rebuilt from the file's block (the labels key restored)."""
    small = dict(block["template"])
    small[LABELS_KEY] = dict(small.pop(LABELS_KEY_IN_FILE))
    small["retries_per_field"] = block["retries_per_field"]
    limits = dict(small.get("limits") or {})
    limits["band_of_label"] = dict(limits.get("band_of_label") or [])
    small["limits"] = _small().check_limits(limits)
    return small


def validator_cfg_from_file(block):
    """The config slice `neg_synth.reply_problems` reads, rebuilt from the file's block."""
    generation = dict(block["validator_cfg"]["generation"])
    generation["variants"] = dict(generation["variants"])
    generation["call_mode"] = "small_calls"  # the file's block is a small-call pass: its option mark is the small one
    return {"generation": generation}


def validator_cfg_for_file(cfg):
    g = cfg["generation"]
    return {"generation": {"word_bands": g["word_bands"], "revision_share_band": g["revision_share_band"],
                           "variants": [[k, v] for k, v in g["variants"].items()]}}


def template_for_file(small):
    """The template as the file carries it: labels under another key, no retries (declared beside it)."""
    out = {k: v for k, v in small.items() if k not in ("retries_per_field", LABELS_KEY)}
    out[LABELS_KEY_IN_FILE] = [[k, v] for k, v in small[LABELS_KEY].items()]
    out["limits"] = dict(small["limits"], band_of_label=[[k, v] for k, v in small["limits"]["band_of_label"].items()])
    return out


def _generation_config_bytes(model_id, revision):
    """The model snapshot's generation_config.json bytes from the sealed cache, or None when it holds none."""
    from huggingface_hub import hf_hub_download
    try:
        path = hf_hub_download(model_id, "generation_config.json", revision=revision, local_files_only=True)
    except Exception:  # noqa: BLE001 - a snapshot without the file is recorded as absent
        return None
    return Path(path).read_bytes()


class SmallEngine:
    """The sealed generator for small calls: the real tokenizer counts a call's prompt tokens before it is made,
    the answer is seeded after the chat template's assistant start, the call gets its own allowance.
    `count(prompt, seed) -> tokens`; `__call__(prompt, seed, max_new_tokens) -> {reply (seed included),
    prompt_tokens, new_tokens}`; `preflight(probes)` before any generation. `_run` is the one place a model runs
    (a fake overrides it in the proofs)."""

    START_MARKER = "<|endoftext|>"

    def __init__(self, model, tok, decoding, read_generation_config=None, required_positions=None):
        self.model, self.tok, self.decoding = model, tok, decoding
        self.read_generation_config = read_generation_config or (lambda: None)
        self.required_positions = required_positions
        self.preflight_record = None

    def render(self, prompt):
        return self.tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True,
                                            tokenize=False)

    def encode(self, text):
        got = self.tok(text, add_special_tokens=False)
        return list(got["input_ids"] if not isinstance(got, list) else got)

    def marker(self):
        """(marker, source): the start token the chat template itself defines, read from the template."""
        template = getattr(self.tok, "chat_template", None) or ""
        if isinstance(template, dict):
            template = "\n".join(str(v) for v in template.values())
        if self.START_MARKER in template:
            return self.START_MARKER, "template_literal"
        bos = getattr(self.tok, "bos_token", None)
        if bos and "bos_token" in template:
            return bos, "template_bos_token"
        raise ValueError("refused: the chat template names no start marker (neither %s nor bos_token)"
                         % self.START_MARKER)

    def ids(self, prompt, seed=""):
        """The token ids of one call: the rendered chat prompt, then the seed. Exactly one start marker in the
        text and in the ids, the text starting with it, or the call is refused."""
        text = self.render(prompt)
        marker, _source = self.marker()
        if not text.startswith(marker) or text.count(marker) != 1:
            raise ValueError("refused: a rendered prompt does not start with exactly one %s" % marker)
        ids = self.encode(text + seed)
        marker_id = self.tok.convert_tokens_to_ids(marker)
        if ids.count(marker_id) != 1 or ids[0] != marker_id:
            raise ValueError("refused: a rendered prompt's ids do not start with exactly one start marker")
        return ids

    def count(self, prompt, seed=""):
        return len(self.ids(prompt, seed))

    def _run(self, ids, max_new_tokens):
        import torch
        ids_t = torch.tensor([ids], device=self.model.device)
        kwargs = dict(self.decoding["kwargs"], attention_mask=torch.ones_like(ids_t),
                      max_new_tokens=int(max_new_tokens), pad_token_id=self.tok.eos_token_id)
        with torch.no_grad():
            gen = self.model.generate(ids_t, **kwargs)
        return gen[0, ids_t.shape[1]:].tolist()

    def __call__(self, prompt, seed="", max_new_tokens=None):
        ids = self.ids(prompt, seed)
        new = self._run(ids, int(max_new_tokens or self.decoding["max_new_tokens"]))
        return {"reply": seed + self.tok.decode(new, skip_special_tokens=True), "prompt_tokens": len(ids),
                "new_tokens": len(new)}

    def preflight(self, probes, seed="", required_positions=None):
        """Before any generation: max_position_embeddings is the declared figure (limits.required_max_position_
        embeddings of the template, given here or at construction, never typed in), the generation_config.json is
        read and its content hash recorded (absent or unreadable refuses), every probe prompt (the item's first
        prompt) renders with one start marker."""
        want = required_positions if required_positions is not None else self.required_positions
        if want is None:
            raise ValueError("refused: no declared max_position_embeddings to hold the model to")
        positions = getattr(getattr(self.model, "config", None), "max_position_embeddings", None)
        if positions != want:
            raise ValueError("refused: the model's max_position_embeddings is %s, not %s" % (positions, want))
        try:
            raw = self.read_generation_config()
        except Exception:  # noqa: BLE001 - unreadable is the same refusal as absent
            raw = None
        if raw is None:
            raise ValueError("refused: the model snapshot's generation_config.json is absent or unreadable")
        marker, source = self.marker()
        for prompt in probes:
            self.ids(prompt, seed)
        template = getattr(self.tok, "chat_template", None) or ""
        self.preflight_record = {
            "max_position_embeddings": positions,
            "generation_config_sha256": hashlib.sha256(raw).hexdigest(),
            "start_marker": marker, "start_marker_source": source,
            "bos_token": getattr(self.tok, "bos_token", None),
            "chat_template_sha256": _sha(str(template)), "prompts_checked": len(probes)}
        return self.preflight_record


def hf_generate_small(model_id, revision, decoding, required_positions=None):
    """The small-call engine over the sealed model on the instance's GPU (never in a proof)."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id, revision=revision, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(model_id, revision=revision, local_files_only=True,
                                                 torch_dtype=torch.bfloat16, device_map="cuda",
                                                 attn_implementation=PATH)
    model.eval()
    checked = lp.model_preflight(model_id, model, tok)
    engine = SmallEngine(model, tok, decoding, lambda: _generation_config_bytes(model_id, revision),
                         required_positions)
    engine.base_preflight = checked
    return engine


def _reason_head(problem):
    parts = str(problem).split(":")
    return ":".join(parts[:2]) if parts[0] == "key" else parts[0]


def first_and_later(item_calls):
    """(the item's first call, the calls generated after it): the first is the first one actually generated, which
    alone carries the prompt id; a refused call wrote no reply record and is never the item's first. An item with no
    generated call names its first logged call, which holds no call id."""
    generated = [c for c in item_calls if c["call_id"]]
    return (generated[0] if generated else item_calls[0]), generated[1:]


def new_folder(out, stage):
    """The stage's own folder, created new: one that exists (a finished stage, a failed one) is refused, an existing
    empty one (the replay pass's own check lets it be) is taken."""
    out = Path(out)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("refused: the folder of stage %s exists; each stage writes to its own new folder" % stage)
    out.mkdir(parents=True, exist_ok=True)
    return out


def stage_of(argument, file_stage):
    """The stage of a small-call pass: the explicit argument; else the prompts file's own stage, which is how the
    sealed replay pass runs (replay_prompts.main gives no argument and the sealed environment holds no SHIMMER_
    variable). SHIMMER_GEN_STAGE, when set, must equal the file's stage; a disagreement refuses."""
    if argument:
        return argument
    env = os.environ.get(STAGE_ENV)
    if env and env != file_stage:
        raise ValueError("refused: %s is %s but the prompts file's stage is %s" % (STAGE_ENV, env, file_stage))
    return file_stage


def _run_small(value, prompts, model, decoding, engine, out, prompts_path, run_id, stage):
    """The small-call pass: every item of the stage by neg_synth_small.generate_item, a reply record per model
    call, the validator (the form check over the structure-only card view) run here. Counts and digests only."""
    import bare_model
    import decoding_policy
    import reply_records
    nss, ns = _small(), _neg_synth()
    block = value[SMALL_KEY]
    stage = stage_of(stage, block["stage"])
    if stage not in STAGES:
        raise ValueError("refused: the stage is one of %s" % ", ".join(STAGES))
    if block["stage"] != "all":
        # a file built for one stage holds only that stage's items (a bundle seals one prompts file): all of them run,
        # so the runner's replay observation counts the pass complete; another stage than the file's is refused
        if stage != block["stage"]:
            raise ValueError("refused: the prompts file holds only the items of stage %s, not %s"
                             % (block["stage"], stage))
        chosen = prompts
    else:
        chosen = {"all": prompts, "first": prompts[:1], "rest": prompts[1:]}[stage]
    if not chosen:
        raise ValueError("refused: the stage %s holds no prompt" % stage)
    small, cfg = small_from_file(block), validator_cfg_from_file(block)
    views = {i["prompt_id"]: i["card_view"] for i in block["items"]}
    seed0 = small[LABELS_KEY]["title"] + ":"
    for p in chosen:
        view = ns.brief_view(views[p["prompt_id"]])
        if p["prompt"] != nss.prompt_of("titles", small, cfg, setting=view["subject"], count=len(view["titles"])):
            raise ValueError("refused: a prompt is not the first small-call prompt of its card view")
    out = new_folder(out, stage)
    try:
        preflight = engine.preflight([p["prompt"] for p in chosen], seed0,
                                     small["limits"]["required_max_position_embeddings"])
    except Exception as exc:  # noqa: BLE001 - the failure is recorded, then the run stops
        (out / PREFLIGHT_FAILED_FILE).write_text(json.dumps(
            {"schema": MEASUREMENT_SCHEMA, "stage": stage, "preflight_failed": True, "error": type(exc).__name__,
             "reason": str(exc)[:300], "finished_at": _now()}, indent=1, sort_keys=True), encoding="utf-8")
        raise
    preflight = dict(preflight, **({"model": engine.base_preflight} if hasattr(engine, "base_preflight") else {}))
    context = bare_model.RunContext(out, run_id or ("gen-" + uuid.uuid4().hex[:12]))
    usage = decoding_policy.usage_fields({k: decoding[k] for k in ("status", "source", "sha256", "kwargs")})
    started, rows, calls, at_allowance, failed = time.perf_counter(), [], [], 0, {}
    parse_loss = 0
    for n, p in enumerate(chosen, 1):
        t0, made, shas = time.perf_counter(), [], []

        def traced(prompt, seed="", max_new_tokens=None, _p=p, _made=made, _shas=shas):
            got = engine(prompt, seed=seed, max_new_tokens=max_new_tokens)
            _shas.append(_sha(got["reply"]))
            doc = _p["prompt_id"] if not _made else "%s.c%03d" % (_p["prompt_id"], len(_made) + 1)
            call = reply_records.write(context, agent=AGENT_GEN, backend="local_generator", model_id=model["model_id"],
                                       model_mode="sealed", payload=prompt, payload_form="chat_user",
                                       reply=got["reply"], ok=True, error="",
                                       decoding=dict(usage, max_new_tokens=max_new_tokens), sensitive=False,
                                       phase=PHASE, doc_id=doc,
                                       attention={"implementation": PATH, "revision": model["revision"]})
            if not call:
                raise RuntimeError("a reply record of prompt %d could not be written" % n)
            _made.append(call)
            return got

        reply, record = nss.generate_item(views[p["prompt_id"]], cfg, traced, small, engine)
        problems = ns.reply_problems(views[p["prompt_id"]], reply, cfg)
        reasons = {}
        for q in problems:
            reasons[_reason_head(q)] = reasons.get(_reason_head(q), 0) + 1
        ids, digests = iter(made), iter(shas)
        item_calls = []
        for entry in record["call_log"]:
            row = {k: entry.get(k) for k in ("kind", "prompt_tokens", "new_tokens", "at_allowance", "retry",
                                              "allowance", "example_copy")}
            row["refused"] = bool(entry.get("refused"))
            row["call_id"] = None if row["refused"] else next(ids)
            row["reply_sha256"] = None if row["refused"] else next(digests)
            item_calls.append(row)
        for k, v in record["failed_fields"].items():
            failed[k] = failed.get(k, 0) + v
        parse_loss += record["parse_loss"]
        item_capped = sum(1 for c in item_calls if c["at_allowance"])
        at_allowance += item_capped
        calls.extend(dict(c, prompt_id=p["prompt_id"]) for c in item_calls)
        # the item's first call is the first one actually generated (it alone carries the prompt id); a refused call
        # wrote no reply record and is never the item's first
        first, later = first_and_later(item_calls)
        rows.append({"prompt_id": p["prompt_id"], "set": p["set"], "prompt_sha256": p["prompt_sha256"],
                     "regeneration": p["regeneration"],
                     "reply_sha256": _sha(json.dumps(reply, sort_keys=True, ensure_ascii=False)),
                     "call_id": first["call_id"], "prompt_tokens": first["prompt_tokens"],
                     "new_tokens": first["new_tokens"], "at_allowance": bool(item_capped),
                     "calls": len(item_calls), "retries": record["retries"], "parse_loss": record["parse_loss"], "failed_fields": record["failed_fields"],
                     "validator_problems": len(problems), "validator_by_reason": dict(sorted(reasons.items())),
                     "validator_passed": not problems, "seconds": round(time.perf_counter() - t0, 3)})
        rows.extend({"form": "audit", "prompt_id": p["prompt_id"], "call_id": c["call_id"], "kind": c["kind"]}
                    for c in later)
        (out / PROGRESS_FILE).write_text(json.dumps({"done": n, "prompts": len(chosen), "stage": stage,
                                                     "seconds": round(time.perf_counter() - started, 1)}),
                                         encoding="utf-8")
    derived = sum(1 for r in rows if r.get("form") == "audit")
    measurement = {"schema": MEASUREMENT_SCHEMA, "mode": "small_calls", "stage": stage, "model_id": model["model_id"],
                   "revision": model["revision"], "terms": model["terms"], "passed_over": model["passed_over"],
                   "decoding": decoding, "path": PATH,
                   "prompts_file_sha256": hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest(),
                   "template_sha256": value["template_sha256"], "prereg_sha256": value["prereg_sha256"],
                   "set": value["set"], "trial": True, "rows": rows, "calls": calls, "derived": derived,
                   "limits": small["limits"], "at_allowance": at_allowance, "failed_fields": dict(sorted(failed.items())),
                   "parse_loss": parse_loss,
                   "prompts": len(prompts), "prompts_run": len(chosen), "failures": 0, "preflight": preflight,
                   "validator_passed": sum(1 for r in rows if r.get("validator_passed")),
                   "seconds": round(time.perf_counter() - started, 1), "finished_at": _now()}
    (out / MEASUREMENT_FILE).write_text(json.dumps(measurement, indent=1, sort_keys=True), encoding="utf-8")
    return measurement


def run(prompts_path, out, *, paths=(PATH,), decision=None, max_new_tokens=None, generate=None, info=None,
        run_id=None, policy=None, stage=None):
    """Every prompt asked once, one reply record each; the measurement written only when every call was saved.
    `generate(prompt) -> {reply, prompt_tokens, new_tokens}`, `info(repo)` and `policy(backend)` are injected by
    the proofs. The measurement carries digests and counts, never a text or a label."""
    import bare_model
    import decoding_policy
    import reply_records
    if list(paths) != [PATH] or decision is not None or max_new_tokens is not None:
        raise ValueError("a generation pass runs the %s path alone, no decision, no token allowance" % PATH)
    value = read_file(prompts_path)
    prompts = check_file(value)
    model = resolve(value, info)
    decoding = frozen_decoding(value["generator"], policy)
    if SMALL_KEY in value:
        engine = generate or hf_generate_small(
            model["model_id"], model["revision"], decoding,
            small_from_file(value[SMALL_KEY])["limits"]["required_max_position_embeddings"])
        return _run_small(value, prompts, model, decoding, engine, out, prompts_path, run_id, stage)
    if stage is not None:
        raise ValueError("a stage is given only to a small-call pass")
    gen = generate or hf_generate(model["model_id"], model["revision"], decoding)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    context = bare_model.RunContext(out, run_id or ("gen-" + uuid.uuid4().hex[:12]))
    usage = decoding_policy.usage_fields({k: decoding[k] for k in ("status", "source", "sha256", "kwargs")})
    started, rows, at_allowance = time.perf_counter(), [], 0
    for n, p in enumerate(prompts, 1):
        t0 = time.perf_counter()
        got = gen(p["prompt"])
        reply, prompt_tokens, new_tokens = got["reply"], got["prompt_tokens"], got["new_tokens"]
        call = reply_records.write(context, agent=AGENT_GEN, backend="local_generator", model_id=model["model_id"],
                                   model_mode="sealed", payload=p["prompt"], payload_form="chat_user",
                                   reply=reply, ok=True, error="",
                                   decoding=dict(usage, max_new_tokens=decoding["max_new_tokens"]),
                                   sensitive=False, phase=PHASE, doc_id=p["prompt_id"],
                                   attention={"implementation": PATH, "revision": model["revision"]})
        if not call:
            raise RuntimeError("the reply record of prompt %d could not be written" % n)
        capped = int(new_tokens >= decoding["max_new_tokens"])
        at_allowance += capped
        rows.append({"prompt_id": p["prompt_id"], "set": p["set"], "prompt_sha256": p["prompt_sha256"],
                     "regeneration": p["regeneration"], "reply_sha256": _sha(reply), "call_id": call,
                     "prompt_tokens": prompt_tokens, "new_tokens": new_tokens, "at_allowance": bool(capped),
                     "seconds": round(time.perf_counter() - t0, 3)})
        (out / PROGRESS_FILE).write_text(json.dumps({"done": n, "prompts": len(prompts),
                                                     "seconds": round(time.perf_counter() - started, 1)}),
                                         encoding="utf-8")
    measurement = {"schema": MEASUREMENT_SCHEMA, "model_id": model["model_id"], "revision": model["revision"],
                   "terms": model["terms"], "passed_over": model["passed_over"], "decoding": decoding,
                   "path": PATH, "prompts_file_sha256": hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest(),
                   "template_sha256": value["template_sha256"], "prereg_sha256": value["prereg_sha256"],
                   "set": value["set"], "trial": True, "rows": rows, "at_allowance": at_allowance,
                   "prompts": len(prompts), "failures": 0, "preflight": getattr(gen, "preflight", None),
                   "seconds": round(time.perf_counter() - started, 1), "finished_at": _now()}
    (out / MEASUREMENT_FILE).write_text(json.dumps(measurement, indent=1, sort_keys=True), encoding="utf-8")
    return measurement
