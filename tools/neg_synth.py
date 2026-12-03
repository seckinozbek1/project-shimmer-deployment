#!/usr/bin/env python3
"""Synthetic negotiation items: the seeded sampler, the generator's brief, the assembler, the validator and the
provenance record (standing order 102, D-707; docs/loop/stages/NEG_FINAL_ITEMS_METHOD.md section 2;
docs/loop/stages/NEG_SYNTH_PIPELINE.md).

Synthetic items are made for the development sets, the validation set and the pilots only, NEVER for the final
test (D-707): every build file says `synthetic: true`, a set folder is marked with its declared set, and
`refuse_synthetic_in_final` is the freeze's guard.

The answer comes from a structure; the model only writes prose (DyVal, Perez et al.). A card has two parts,
drawn from two separate random streams of one seed:

- `structure`: what any reader of the item may see (round k, the parties and their kinds, the articles of the
  excerpt and of the two indexes, the number of competing wordings per article, and the statement slots: who
  spoke, in which round, about which article or wording);
- `hidden`: what decides the key (the persona, every wording's fate in round k+1, whole articles gone in round
  k+1, every statement's stance, the persona's red lines, which statements use the firm wording, the trades on
  record), with `declared_key`, the labels the scorer's own rules give from it.

The brief is made from `structure` alone, so it is the same for any two hidden draws (proof: check 456). The
generator writes every variant of every slot (a wording and its revision, four versions of each statement);
Python alone picks the variant each item uses from `hidden`. The generator therefore never learns a fate, a
stance, a red line or the persona, and it never sees a key, a rubric or a Shimmer prompt.

The validator (`validate`) checks the reply's form and the texts' structure by Python (every slot present,
word bands, no bracket, identifier or option marker in a text, a revision inside its declared share band, no
shared 5-gram between two wordings of one article), assembles the build file, runs the scorer's own
`build_item` on it and refuses any field of the key that differs from the card's declared key. Meaning (does a
statement say what its variant says) is role V's labelling, never a word table here (WORDS-A).

Commands (role S, in its own folder; every path written is refused inside the repository). The card folder
is found by the tool from the set name (D-716): `<role root>/work/keys/<set>`, the role root read from
SHIMMER_ROLE_S_ROOT or, unset, the parent of this code checkout (role S runs from `<S>/code`), as declared in
`config/neg_synth.json` `card_folder`. The session names no card path; `--keys` and `--card` stay for the lead's
side and the fixtures.

    seed-base   --out <S>/SEED_BASE.json                     the run's random base, drawn once, never shown
    check-split                                             the split plan's form, its sets and ranges
    draw        --set dev_1 --seed-base F --briefs <S>/briefs   cards and prompts; counts only [--keys DIR]
    assemble    --set dev_1 --item <item id> --prompt P --reply R --set-dir <S>/sets/dev_1
                --generator-family olmo --model-id <live alias> [--decoding JSON] [--regeneration N]
                                                            [--card C in place of --item]
    coverage    --set dev_1                                   class counts of the drawn cards only [--keys DIR]
    set-check   --set-dir <S>/sets/dev_1                      D-711: both record kinds held, each item records it
    select      --set dev_1 --set-dir <S>/sets/dev_1 --dropped <B's check> <label-compare>
                --out <S>/sets/dev_1/KEPT.json                the first `target` items in seed order no screen
                                                            dropped; counts printed, ids only in --out [--keys DIR]
    label-sheets --set-dir <S>/sets/dev_1 --out <V>/sheets_dev_1.json   what role V labels from: no stance,
                                                            no target article or wording, no red-line mark
    label-compare --set dev_1 --set-dir <S>/sets/dev_1 --labels <V's labels .json> --out <S>/label_compare.json
                                                            role V's labels of every built item against its card:
                                                            counts and kappa printed, dropped ids only in --out
                                                            [--keys DIR in place of --set]

A set declaring `strata` (a stratified draw, D-711 items 2 and 3, D-715 item 1, D-732; a top-up set such as
`validation_strata` names the set it joins in `tops_up`) draws each seed inside one party structure, (seed // 2)
modulo its strata in the scorer's order, crossed with the record kind; `draw`, `coverage` and `select` read it
from the set name alone, and `select` keeps the declared count of each structure. The seed scheme is unchanged
(base + offset + i, the set's own range).

It prints counts and problem codes only, never a text, a seed or a label. No model is called here.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
import re
import secrets
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sna = _load("score_neg_advisor", ROOT / "tools" / "score_neg_advisor.py")
na = sna.na
af = sna.answer_form
SELECT_SCHEMA = "neg-synth-kept-v1"

CONFIG_PATH = ROOT / "config" / "neg_synth.json"
CONFIG_SCHEMA = "neg-synth-config-v1"
# D-1017, D-1018: sampler v2 (the fate rule) has its own config file and card schema; every v1 function keeps its v1
# behaviour for a v1 config and dispatches a v2 config by its schema (docs/loop/stages/NEG_FATE_RULE_DESIGN_20261127.md).
CONFIG_V2_PATH = ROOT / "config" / "neg_synth_v2.json"
CONFIG_SCHEMA_V2 = "neg-synth-config-v2"
CARD_SCHEMA_V2 = "neg-synth-card-v2"
FATE_RULE_V2 = "neg-synth-fate-rule-v2"
GENERATOR_SCHEMA = "neg-synth-generator-v1"
CARD_SCHEMA = "neg-synth-card-v1"
SEED_BASE_SCHEMA = "neg-synth-seed-base-v1"
SET_MARK_SCHEMA = "neg-synth-set-v1"
PROVENANCE_SCHEMA = "neg-synth-provenance-v1"
PROVENANCE_FILE = "PROVENANCE.jsonl"
SET_MARK = "SYNTHETIC_SET.json"
# The files whose bytes decide a card and its key: the sampler, its two declarations, and the scorer whose
# label rules the declared key mirrors. Their LF digest is each card's sampler_sha256.
VERSION_FILES = ("tools/neg_synth.py", "config/neg_synth.json", "config/neg_synth_generator.json",
                 "tools/score_neg_advisor.py")
VERSION_FILES_V2 = ("tools/neg_synth.py", "config/neg_synth_v2.json", "config/neg_synth_generator_v2.json",
                    "tools/score_neg_advisor.py")
STRUCTURE_FIELDS = ("process", "subject", "round", "parties", "articles", "round_ids", "previous_ids", "slots",
                    "record_kind", "missing_parties")
HIDDEN_FIELDS = ("persona", "fates", "removed_articles", "stances", "red_lines", "firm", "trades")
# D-1017 (#278): the id prefix of a card's entered red lines in the build's persona.operator_red_lines.
ENTERED_ID_PREFIX = "OP-"
KEY_PROPOSAL_FIELDS = ("article", "conflict", "fate", "advanced", "red_line", "supported_earlier")
REPLY_KEYS = ("titles", "articles", "statements")
WORDING_KEYS = ("wording", "revision")
# Sampler v2 (D-1018 section 2): the round-before version of a wording, asked by the v2 small-call template's earlier
# call; its reply key, its problem code heads and the build field it is given under (key side of nothing: a text).
EARLIER_KEY = "earlier_text"
EARLIER_FIELD = "earlier"
EARLIER_SHARE = "earlier_share"
EARLIER_BUILD_FIELD = "earlier_wordings"
# its cross-field codes (the five-word run rule its prompt states): the lead-in, the other wordings of the article
# (their revisions and earlier versions too), and its own revision beyond the start they share
EARLIER_CHAPEAU = "earlier_overlap_chapeau"
EARLIER_OVERLAP = "earlier_overlap"
EARLIER_REVISION = "earlier_overlap_revision"
PROVENANCE_REQUIRED = ("schema", "item_id", "set", "synthetic", "seed", "sampler_sha256", "card_sha256",
                       "brief_sha256", "reply_sha256", "build_sha256", "generator_family", "generator_model_id",
                       "decoding", "regeneration", "generated_at", "validator")
_SLOT_ID = re.compile(r"\b[AS]\d+(?:\.\d+)?\b")
# D-999 step 3 (review defect 1): single mode judges a generated text by exactly the scorer's own pattern
# (sna._BRACKET_MARK, frozen, no closing boundary: it also matches the start of "although", "alter" or "optional"
# and the plurals), so attempt 4's verdicts stay identical. Only small_calls mode uses this local pattern: a leading
# boundary and an optional plural ending, so "options", "alternatives" and "alts" are marks but "although", "alter",
# "optional" and "altitude" are not. "Alt." is a mark (the dot is not a word character).
SMALL_OPTION_MARK = re.compile(r"\b(?:alt|alternative|option)(?:s|es)?\b", re.I)
_DATED = re.compile(r"(?:^|[-_@])20\d{2}-?\d{2}-?\d{2}$")


class SeedRefused(ValueError):
    """No hidden draw of this seed met the declared constraints; the seed is counted, never used."""


# ---------------------------------------------------------------------------
# declarations


def load_config(path=CONFIG_PATH):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    if is_v2(cfg):
        check_split(cfg)
        check_fate_rule(cfg)
        return cfg
    if cfg.get("schema") != CONFIG_SCHEMA:
        raise ValueError("the synthetic config's schema is not %s" % CONFIG_SCHEMA)
    check_split(cfg)
    return cfg


def load_generator(cfg):
    gen = json.loads((ROOT / cfg["generation"]["template"]).read_text(encoding="utf-8"))
    if gen.get("schema") != GENERATOR_SCHEMA:
        raise ValueError("the generator template's schema is not %s" % GENERATOR_SCHEMA)
    return gen


def check_split(cfg):
    """The split plan's form: unique names, declared purposes (never a final test), at least one development
    set, exactly one validation set, at least two pilots, a target no larger than its draw, and seed ranges
    that never overlap. A top-up set (`tops_up`, a stratified draw, `check_strata`) adds items to the declared
    set it names and is not counted as a set of its own. A fix set (`fix`, `check_fix`: one fix's own fresh
    validation or pilot set, D-789) is not counted either. Returns the sets."""
    split = cfg.get("split") or {}
    sets = split.get("sets") or []
    refused = {str(p).lower() for p in split.get("refused_purposes") or []}
    names, spans = set(), []
    purposes = Counter()
    fixes = Counter()
    for s in sets:
        name, purpose = s.get("name"), str(s.get("purpose", "")).lower()
        if not name or name in names:
            raise ValueError("a split set has no name or repeats one")
        if purpose in refused or purpose not in ("development", "validation", "pilot"):
            raise ValueError("refused: set %s declares purpose %r; synthetic items are for development, "
                             "validation and pilots only, never the final test (D-707)" % (name, purpose))
        for f in ("target", "drawn", "offset"):
            if type(s.get(f)) is not int or s[f] < 0:
                raise ValueError("set %s: %s is a whole number" % (name, f))
        if not 0 < s["target"] <= s["drawn"]:
            raise ValueError("set %s: its target is above zero and at most its draw" % name)
        names.add(name)
        spans.append((s["offset"], s["offset"] + s["drawn"], name))
        fix = check_fix(s)
        if fix is not None:
            fixes[(fix, purpose)] += 1
        elif "tops_up" not in s:
            purposes[purpose] += 1
    if any(n > 1 for n in fixes.values()):
        raise ValueError("a fix declares at most one validation set and one pilot set")
    by_name = {s["name"]: s for s in sets}
    for s in sets:
        check_strata(s, by_name)
        up = by_name.get(s.get("tops_up"))
        if up is not None and "fix" in up:
            raise ValueError("set %s tops up a fix set; a fix set takes no top-up" % s["name"])
    check_trial(cfg, sets)
    if purposes["development"] < 1 or purposes["validation"] != 1 or purposes["pilot"] < 2:
        raise ValueError("the split needs at least one development set, exactly one validation set and at "
                         "least two pilots")
    spans.sort()
    for (a0, a1, an), (b0, b1, bn) in zip(spans, spans[1:]):
        if b0 < a1:
            raise ValueError("the seed ranges of %s and %s overlap" % (an, bn))
    return sets


def check_trial(cfg, sets):
    """The generation trial's declaration (D-955, docs/loop/stages/BETA_PREREG.md section 5): at most one set
    carries `generation_trial` true, it is the set `generation.trial.set` names, it is a development set that tops
    up nothing, takes no fix and no strata, names its decision, and the trial block declares the first-pass
    threshold as a share. It is never the pilot or the validation set and is never scored for a claim."""
    trial = (cfg.get("generation") or {}).get("trial")
    marked = [s for s in sets if "generation_trial" in s]
    if trial is None and not marked:
        return None
    if len(marked) != 1 or marked[0]["generation_trial"] is not True or not isinstance(trial, dict) \
            or trial.get("set") != marked[0]["name"]:
        raise ValueError("the generation trial is one set, marked generation_trial and named by generation.trial.set")
    s = marked[0]
    if str(s.get("purpose", "")).lower() != "development" or any(k in s for k in ("tops_up", "fix", "strata")):
        raise ValueError("set %s: the generation trial is a plain development set, never a pilot, a validation "
                         "set, a top-up, a fix or a stratified draw" % s["name"])
    if not isinstance(s.get("trial_decision"), str) or not s["trial_decision"].strip():
        raise ValueError("set %s: the generation trial names its decision (trial_decision)" % s["name"])
    threshold = trial.get("first_pass_threshold")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not 0 < threshold <= 1 \
            or trial.get("scored") is not False:
        raise ValueError("the generation trial declares a first-pass threshold in (0, 1] and is never scored")
    return s


FIX_ID = re.compile(r"^[A-Z][A-Z0-9]{0,15}$")
FIX_PURPOSES = ("validation", "pilot")


def check_fix(s):
    """A fix set's declaration (D-789: every fix is measured on its own fresh validation and pilot sets, built
    before the fix is tried; config/neg_synth.json `split.fix_rule`): `fix` names the fix (an upper-case id such as
    C4), `fix_decision` the decision that orders it; its purpose is validation or pilot, it tops up nothing, and it
    is never counted as the plan's one validation set or one of its pilots. None for a set without `fix`."""
    if "fix" not in s:
        return None
    fix, name = s.get("fix"), s["name"]
    if not isinstance(fix, str) or not FIX_ID.match(fix):
        raise ValueError("set %s: fix is an upper-case id of a declared fix (for example C4)" % name)
    if not isinstance(s.get("fix_decision"), str) or not s["fix_decision"].strip():
        raise ValueError("set %s: a fix set names the decision that orders it (fix_decision)" % name)
    if str(s.get("purpose", "")).lower() not in FIX_PURPOSES:
        raise ValueError("set %s: a fix set is a validation or a pilot set" % name)
    if "tops_up" in s:
        raise ValueError("set %s: a fix set tops up no other set" % name)
    return fix


def check_strata(s, by_name):
    """A stratified draw's declaration (D-711 items 2 and 3, D-715 item 1, D-732; config/neg_synth.json
    `strata`): `strata` {party structure: the fewest items the set keeps of it}, each a structure the scorer
    computes (score_neg_advisor.STRUCTURES), each at least one, its target their sum, and at least two seeds per
    item it keeps of each structure. `tops_up` names the declared set the items join, of the same purpose, which
    is no top-up itself and draws no strata; a top-up always draws strata. A set without either draws as before."""
    name, strata, up = s["name"], s.get("strata"), s.get("tops_up")
    if strata is None and up is None:
        return None
    if up is not None:
        base = by_name.get(up)
        if base is None or up == name or "tops_up" in base or "strata" in base:
            raise ValueError("set %s tops up %r, which is not a declared plain set" % (name, up))
        if str(base.get("purpose", "")).lower() != str(s.get("purpose", "")).lower():
            raise ValueError("set %s tops up a set of another purpose" % name)
        if strata is None:
            raise ValueError("set %s: a top-up set declares its strata" % name)
    if not isinstance(strata, dict) or not strata or set(strata) - set(sna.STRUCTURES):
        raise ValueError("set %s: strata name the scorer's party structures only: %s"
                         % (name, ", ".join(sna.STRUCTURES)))
    if any(type(v) is not int or v < 1 for v in strata.values()):
        raise ValueError("set %s: each stratum keeps a whole number of items, at least one" % name)
    if s["target"] != sum(strata.values()):
        raise ValueError("set %s: its target is the sum of its strata" % name)
    if any(s["drawn"] // len(strata) < 2 * v for v in strata.values()):
        raise ValueError("set %s: it draws at least two seeds per item it keeps of each stratum" % name)
    return strata


def strata_order(s):
    """A stratified set's structures in the scorer's order: the one order its seeds are assigned in."""
    strata = s.get("strata") or {}
    return [x for x in sna.STRUCTURES if x in strata]


def stratum_of(seed, s):
    """The party structure a stratified set's seed is drawn in (D-732): (seed // 2) modulo the number of strata,
    so with the record kind (seed modulo 2, D-711) the two are crossed and every stratum holds both kinds about
    half and half. None for a set without strata, whose seeds draw as before."""
    order = strata_order(s)
    return order[(seed // 2) % len(order)] if order else None


def split_set(cfg, name):
    for s in check_split(cfg):
        if s["name"] == name:
            return s
    raise ValueError("no declared set %r" % name)


_ITEM_ID = re.compile(r"^syn-[0-9a-f]{16}$")


def role_root(cfg, environ=None):
    """Role S's root (D-716): the declared environment variable when set, else the parent of this code checkout,
    since role S runs from `<S>/code`. Declared in config/neg_synth.json `card_folder`, never a path in code."""
    decl = cfg["card_folder"]
    if decl.get("root_default") != "checkout_parent":
        raise ValueError("card_folder.root_default declares an unknown default")
    value = (os.environ if environ is None else environ).get(decl["root_env"], "").strip()
    return Path(value) if value else ROOT.parent


def card_folder(cfg, set_name, environ=None):
    """The card folder of one declared set: `<role root>/<relative>/<set>` (D-716). A name that is not a declared
    set is refused, so no other folder can be reached through it."""
    split_set(cfg, set_name)
    return role_root(cfg, environ).joinpath(*cfg["card_folder"]["relative"], set_name)


def card_path(cfg, set_name, item, environ=None):
    """One card of a declared set by its item id; an id of another form is refused."""
    if not _ITEM_ID.match(str(item)):
        raise SystemExit("refused: not an item id")
    return card_folder(cfg, set_name, environ) / (item + ".card.json")


def _keys_dir(args, cfg, *, must_exist=True):
    """The explicit --keys folder when given (the lead's side and the fixtures), else the set's declared card
    folder. A refusal names neither the folder nor any card in it."""
    if getattr(args, "keys", None):
        return Path(args.keys)
    if not getattr(args, "set", None):
        raise SystemExit("refused: give --set (the card folder is found from it) or --keys")
    folder = card_folder(cfg, args.set)
    if must_exist and not folder.is_dir():
        raise SystemExit("refused: set %s has no card folder under the role root (D-716)" % args.set)
    return folder


def version_files(cfg):
    """The files whose bytes decide a card of this config: the v2 ones (config/neg_synth_v2.json, not the v1 config)
    for a v2 config, by its schema, else the v1 ones, so a v1 card's sampler_sha256 is as before."""
    return VERSION_FILES_V2 if is_v2(cfg) else VERSION_FILES


def sampler_sha256(root=ROOT, files=VERSION_FILES):
    h = hashlib.sha256()
    for rel in files:
        data = (Path(root) / rel).read_bytes().replace(b"\r\n", b"\n")
        h.update(rel.encode("utf-8") + b"\0" + hashlib.sha256(data).hexdigest().encode("ascii") + b"\n")
    return h.hexdigest()


def _sha(value):
    if isinstance(value, (bytes, bytearray)):
        return hashlib.sha256(value).hexdigest()
    if isinstance(value, str):
        return hashlib.sha256(value.encode("utf-8")).hexdigest()
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def item_id_of(seed):
    return "syn-" + hashlib.sha256(("neg-synth-item:%d" % seed).encode("ascii")).hexdigest()[:16]


# ---------------------------------------------------------------------------
# seeds and the split


def new_seed_base():
    """A random base for one run's seeds (role S, once). Kept in its folder; the lead never sees it."""
    return {"schema": SEED_BASE_SCHEMA, "base": secrets.randbelow(2 ** 52) + 2 ** 40}


def seeds_for(cfg, name, base):
    s = split_set(cfg, name)
    if type(base) is not int or base < 0:
        raise ValueError("the seed base is a whole number")
    return list(range(base + s["offset"], base + s["offset"] + s["drawn"]))


# ---------------------------------------------------------------------------
# the sampler


def _rng(seed, stream):
    return random.Random("neg-synth:%d:%s" % (seed, stream))


def _pick(rng, weights):
    keys = list(weights)
    return rng.choices(keys, [float(weights[k]) for k in keys])[0]


def _party_id(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper()).strip("-")


def party_kinds(rng, d, structure=None):
    """The parties' kinds. With no stratum, the number from `parties` and each kind from `coalition_share`, as
    always. In a stratum (D-732) the two-party structures fix them (two singles, two coalitions, or one of each
    in a drawn order), and three_or_more draws the number from `parties` restricted to three or more and each
    kind from `coalition_share`."""
    if structure is None:
        n = int(_pick(rng, d["parties"]))
        return ["coalition" if rng.random() < d["coalition_share"] else "single" for _ in range(n)]
    if structure == sna.TWO_SINGLES:
        return ["single", "single"]
    if structure == sna.TEAMS:
        return ["coalition", "coalition"]
    if structure == sna.ONE_VS_COALITION:
        return rng.sample(["single", "coalition"], 2)
    if structure == sna.THREE_OR_MORE:
        many = {n: w for n, w in d["parties"].items() if int(n) >= 3}
        if not many:
            raise ValueError("the declared parties distribution gives no three-party item")
        n = int(_pick(rng, many))
        return ["coalition" if rng.random() < d["coalition_share"] else "single" for _ in range(n)]
    raise ValueError("not a party structure: %r" % (structure,))


def draw_structure(seed, cfg, structure=None):
    """What the item shows, from the seed's structure stream alone; in a stratified set, inside the seed's
    stratum (`structure`, stratum_of)."""
    rng = _rng(seed, "structure")
    d, pools = cfg["distributions"], cfg["pools"]
    lo_round, hi_round = cfg["constraints"]["rounds"]
    k = int(_pick(rng, d["round_k"]))
    if not lo_round <= k < hi_round:
        raise ValueError("round k is %d; it needs a round k+1 inside %s" % (k, cfg["constraints"]["rounds"]))
    kinds = party_kinds(rng, d, structure)
    singles = iter(rng.sample(pools["single_names"], kinds.count("single")))
    groups = iter(rng.sample(pools["coalition_names"], kinds.count("coalition")))
    parties = []
    for kind in kinds:
        name = next(groups) if kind == "coalition" else next(singles)
        parties.append({"id": _party_id(name), "name": name, "kind": kind})
    subject = rng.choice(pools["subjects"])

    n_br = int(_pick(rng, d["bracketed_articles"]))
    n_closed = int(_pick(rng, d["closed_articles"]))
    n_new = 1 if k > 1 and rng.random() < d["new_article_share"] else 0
    lo, hi = cfg["constraints"]["excerpt_articles"]
    if not lo <= n_br + n_closed + n_new <= hi:
        n_new = 0
    if not lo <= n_br + n_closed + n_new <= hi:
        raise ValueError("the declared distributions give an excerpt outside %s" % [lo, hi])
    n_other = int(_pick(rng, d["other_round_articles"]))
    n_dropped = 1 if k > 1 and rng.random() < d["dropped_article_share"] else 0
    a_lo, a_hi = d["article_id_range"]
    numbers = rng.sample(range(a_lo, a_hi + 1), n_br + n_closed + n_new + n_other + n_dropped)
    roles = (["bracketed"] * n_br + ["closed"] * n_closed + ["new"] * n_new + ["other"] * n_other
             + ["dropped"] * n_dropped)
    by_role = {}
    for number, role in zip(numbers, roles):
        by_role.setdefault(role, []).append(number)
    articles = []
    for number in sorted(by_role.get("bracketed", []) + by_role.get("closed", []) + by_role.get("new", [])):
        aid = "A%d" % number
        if number in by_role.get("closed", []):
            articles.append({"id": aid, "agreed": True, "new": False, "proposals": 0})
        else:
            articles.append({"id": aid, "agreed": False, "new": number in by_role.get("new", []),
                             "proposals": int(_pick(rng, d["proposals_per_article"]))})
    excerpt = [a["id"] for a in articles]
    round_ids = sorted(excerpt + ["A%d" % x for x in by_role.get("other", [])], key=lambda s: int(s[1:]))
    previous_ids = []
    if k > 1:
        new_ids = {"A%d" % x for x in by_role.get("new", [])}
        previous_ids = sorted([a for a in round_ids if a not in new_ids]
                              + ["A%d" % x for x in by_role.get("dropped", [])], key=lambda s: int(s[1:]))

    open_articles = [a for a in articles if not a["agreed"]]
    closed = [a for a in articles if a["agreed"]]
    slots = []

    def add(party, article, proposal):
        rnd = k if article["new"] else rng.randint(1, k)
        slots.append({"party": party["id"], "round": rnd, "article": article["id"], "proposal": proposal})

    for party in parties:
        covered = set()
        for a in open_articles:
            if rng.random() >= d["slot_share"]:
                continue
            covered.add(a["id"])
            if rng.random() < d["proposal_level_share"]:
                # A party that speaks wording by wording speaks to every wording of the article, so whether a
                # wording is stated never depends on how many wordings compete (the cue check's bracket count).
                for i in range(1, a["proposals"] + 1):
                    add(party, a, i)
            else:
                add(party, a, None)
        need = min(d["min_articles_per_party"], len(open_articles)) - len(covered)
        rest = [a for a in open_articles if a["id"] not in covered]
        for a in rng.sample(rest, max(0, need)):
            add(party, a, None)
        for a in closed:
            if rng.random() < d["closed_slot_share"]:
                add(party, a, None)
    # D-711: the record kind alternates with the seed, so every set's draws hold both kinds about half and
    # half. A missing-notes item keeps one party in the item with none of its notes on record (its slots are
    # dropped before numbering): its key answer is not_stated, and it is never the persona.
    record_kind = record_kind_of(seed, cfg)
    missing = []
    if record_kind == "missing_notes":
        missing = sorted(p["id"] for p in rng.sample(parties, cfg["record_kinds"]["missing_parties"]))
        slots = [s for s in slots if s["party"] not in missing]
    rng.shuffle(slots)
    for i, s in enumerate(slots, 1):
        s["slot"] = "S%d" % i
    return {"process": "%s %s" % (cfg["item"]["process_prefix"], item_id_of(seed)), "subject": subject,
            "round": k, "parties": parties, "articles": articles, "round_ids": round_ids,
            "previous_ids": previous_ids, "slots": slots, "record_kind": record_kind, "missing_parties": missing}


def record_kind_of(seed, cfg):
    kinds = cfg["record_kinds"]["kinds"]
    if tuple(kinds) != sna.RECORD_KINDS:
        raise ValueError("the declared record kinds are the scorer's: %s" % ", ".join(sna.RECORD_KINDS))
    return kinds[seed % len(kinds)]


def draw_hidden(seed, structure, cfg, attempt):
    """What decides the key, from the seed's hidden stream for one attempt."""
    if is_v2(cfg):
        return draw_hidden_v2(seed, structure, cfg, attempt)
    rng = _rng(seed, "hidden:%d" % attempt)
    d = cfg["distributions"]
    k = structure["round"]
    persona = rng.choice([p["id"] for p in structure["parties"] if p["id"] not in structure.get("missing_parties", [])])
    agreed = {a["id"]: a["agreed"] for a in structure["articles"]}
    stances = {s["slot"]: _pick(rng, d["stances_closed"] if agreed[s["article"]] else d["stances_bracketed"])
               for s in structure["slots"]}
    fates, removed_articles = {}, []
    r = d["resolved_share"]
    for a in structure["articles"]:
        if a["agreed"]:
            continue
        n = a["proposals"]
        if rng.random() < d["whole_article_removed_share"]:
            removed_articles.append(a["id"])
            for i in range(1, n + 1):
                fates["%s.%d" % (a["id"], i)] = "removed"
            continue
        # At most one competing wording of an article is resolved (kept or changed), and each wording is
        # resolved with the same share r whatever the article's size: one winner with probability n * r.
        if n * r > 1:
            raise ValueError("resolved_share %.2f cannot hold for an article of %d wordings" % (r, n))
        winner = rng.randint(1, n) if rng.random() < n * r else None
        for i in range(1, n + 1):
            fates["%s.%d" % (a["id"], i)] = _pick(rng, d["resolved_split"] if i == winner else d["unresolved_split"])
    candidates = [s["slot"] for s in structure["slots"]
                  if s["party"] == persona and stances[s["slot"]] == "oppose" and not agreed[s["article"]]]
    red = [s for s in candidates if rng.random() < d["red_line_share"]]
    if candidates and not red:
        red = [rng.choice(candidates)]
    # The drawn red-line candidates are the persona's firm wordings (the firm statement variant) under every rule;
    # a v2 rule below only decides which of them, and of the entered ones, are red lines (D-1017).
    firm = set(red)
    rule_name, rule_facts = _red_line_rule_of(cfg)
    classes, entered = {}, None
    if rule_name != na.RED_LINE_RULE_V1:
        # D-991, D-1017: new runs classify each red line from declared facts alone; only entered and
        # earlier_rounds count. Entered lines come from the card's declared `entered` field (#278); earlier
        # rounds count the distinct rounds before the item's round k and up to the statement's own round, never
        # the current one nor a later one (earlier_rounds_of).
        entered = draw_entered(seed, attempt, candidates, rule_facts)
        for s in sorted(set(red) | set(entered), key=lambda x: int(x[1:])):
            earlier, conceded = earlier_rounds_of(structure, stances, persona, s)
            classes[s] = na.classify_red_line(
                rule_name, entered=s in entered, earlier_rounds=earlier, conceded=conceded, firm_in_round=s in firm,
                min_earlier_rounds=rule_facts.get("min_earlier_rounds", 2))
        red = [s for s in classes if classes[s][0]]
    for s in structure["slots"]:
        if s["party"] != persona and stances[s["slot"]] == "oppose" and \
                rng.random() < d["firm_variant_other_parties_share"]:
            firm.add(s["slot"])
    trades = []
    wordings = sorted(fates)
    if len(wordings) >= 2 and rng.random() < d["trade_share"]:
        give, get = rng.sample(wordings, 2)
        trades.append({"id": "T-1", "give": give, "get": get, "round": rng.randint(1, k)})
    out = {"persona": persona, "fates": fates, "removed_articles": sorted(removed_articles),
           "stances": stances, "red_lines": sorted(red, key=lambda x: int(x[1:])),
           "firm": sorted(firm, key=lambda x: int(x[1:])), "trades": trades}
    if entered is not None:
        out["red_line_rule"] = rule_name
        out["red_line_status"] = {s: classes[s][1] for s in sorted(classes, key=lambda x: int(x[1:]))}
        out["entered"] = list(entered)
    return out


def earlier_rounds_of(structure, stances, persona, slot_id):
    """(earlier, conceded) of one of the persona's statements on a wording (AM-5, D-1017): `earlier` the number of
    distinct rounds BEFORE the item's round k, and no later than the statement's own round, in which the persona
    opposed that wording (the current round never counts, and a statement is never confirmed by the rounds after
    it: a round-1 statement of a wording opposed in rounds 1, 2 and 4 counts one round, the round-2 one two),
    `conceded` whether any of its statements on the wording is not an opposition."""
    slot = next(x for x in structure["slots"] if x["slot"] == slot_id)
    same = [x for x in structure["slots"] if x["party"] == persona and x["article"] == slot["article"]
            and x["proposal"] == slot["proposal"]]
    earlier = {x["round"] for x in same if stances[x["slot"]] == "oppose" and x["round"] < structure["round"]
               and x["round"] <= slot["round"]}
    return len(earlier), any(stances[x["slot"]] != "oppose" for x in same)


def draw_entered(seed, attempt, candidates, rule_facts):
    """The card's entered red lines (#278, D-1017): the advised party's opposed open wordings the operator gives,
    from the rule's declared `entered` shares. Whether the item carries any is drawn once per seed, which ones
    per attempt, each from its own stream, so the hidden stream (fates, stances, firm wordings, trades) is the
    same with or without them. A rule declaring no `entered` block gives none."""
    e = rule_facts.get("entered") or {}
    if not candidates or not e or _rng(seed, "entered").random() >= e["item_share"]:
        return []
    rng = _rng(seed, "entered:%d" % attempt)
    chosen = [s for s in candidates if rng.random() < e["line_share"]] or [rng.choice(candidates)]
    return sorted(chosen, key=lambda x: int(x[1:]))


def _red_line_rule_of(cfg):
    """(name, rule) of the red-line rule a new card is drawn under: the config's current one; a config that
    declares none keeps v1 (D-991), so an old configuration reproduces its cards."""
    if not cfg.get("red_line_rule"):
        return na.RED_LINE_RULE_V1, {}
    return na.red_line_rule(cfg)


# ---------------------------------------------------------------------------
# sampler v2: the fate rule (D-1017, D-1018; docs/loop/stages/NEG_FATE_RULE_DESIGN_20261127.md with its binding
# "Approval (D-1018)" section). A v2 config (schema neg-synth-config-v2, config/neg_synth_v2.json) is dispatched
# here by its schema; a v1 config never reaches this section, so every v1 card is drawn exactly as before.
#
# Under v2 each open wording's class is drawn first (from the declared shares, among the classes its statement
# slots can show), its stances, firm and conditional variants and red lines are built to fit that class, and only
# then is its fate drawn, from the class's row of the declared table, in a stream of its own. The class is a
# readable fact of the positions on record (first match wins, classify_wording); the key records it with the
# key status (cannot_tell when the row's largest probability is under the declared threshold). Repeated slots
# (one party on one wording in several rounds) are drawn in the structure stream, independent of any class, so
# the brief stays the same for every hidden draw (NEG-SYNTH-A).

FATE_CLASSES = ("barred", "conceded", "uncontested", "contested", "conditional", "cannot_tell",
                "plain_opposition")
KEY_STATUSES = ("decidable", "cannot_tell")
_WINNING_FATES = ("kept", "changed")


def is_v2(cfg):
    return isinstance(cfg, dict) and cfg.get("schema") == CONFIG_SCHEMA_V2


def check_fate_rule(cfg):
    """The v2 config's fate_rule block: the rule name, the classes in the code's order, one row per class over the
    scorer's four fates (each a share, summing to one, with mass left on removed or open so a sibling can always
    be renormalised), the drawn shares (summing to one), the cannot-tell threshold, and the sampler facts the
    approval binds (no whole-article removal, every open-article statement made wording by wording)."""
    fr = cfg.get("fate_rule")
    if not isinstance(fr, dict) or fr.get("name") != FATE_RULE_V2:
        raise ValueError("a v2 config declares fate_rule %s" % FATE_RULE_V2)
    if tuple(fr.get("classes") or ()) != FATE_CLASSES:
        raise ValueError("fate_rule.classes are %s, in that order" % ", ".join(FATE_CLASSES))
    table, shares = fr.get("table") or {}, fr.get("shares") or {}
    for c in FATE_CLASSES:
        row = table.get(c)
        if not isinstance(row, dict) or set(row) != set(sna.FATES):
            raise ValueError("fate_rule.table.%s gives a share to each of %s" % (c, ", ".join(sna.FATES)))
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in row.values()) \
                or abs(sum(row.values()) - 1) > 1e-9 or row["removed"] + row["open"] <= 0:
            raise ValueError("fate_rule.table.%s: shares from 0, summing to 1, some on removed or open" % c)
    if set(shares) != set(FATE_CLASSES) or any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0
                                               for v in shares.values()) or abs(sum(shares.values()) - 1) > 1e-9:
        raise ValueError("fate_rule.shares give each class a share from 0, summing to 1")
    t = fr.get("cannot_tell_below")
    if isinstance(t, bool) or not isinstance(t, (int, float)) or not 0 < t < 1:
        raise ValueError("fate_rule.cannot_tell_below is a share in (0, 1)")
    if shares["conditional"] > 0 and variant_form_gaps(cfg):
        # D-1018 review finding G: a conditional statement is assembled only from a form the generator was asked
        # for; until the call mode's template asks for every declared variant, no wording is drawn conditional.
        raise ValueError("fate_rule.shares.conditional is above 0 but the generator form of call mode %s does not ask "
                         "for %s" % (cfg["generation"].get("call_mode", "single"), ", ".join(variant_form_gaps(cfg))))
    d = cfg["distributions"]
    if d.get("whole_article_removed_share") != 0 or d.get("proposal_level_share") != 1:
        raise ValueError("a v2 config removes no whole article and states every open article wording by wording")
    if not 0 <= d.get("repeat_share", -1) <= 1 or type(d.get("repeat_max_extra")) is not int \
            or d["repeat_max_extra"] < 1:
        raise ValueError("a v2 config declares repeat_share in [0, 1] and repeat_max_extra of at least 1")
    return fr


def variant_form_gaps(cfg):
    """The declared statement variants (generation.variants) that the generator template of the config's call mode
    does not ask for: single mode reads the template's reply form and its `- <variant>:` lines; small_calls mode reads
    the small-call template's statement versions (its `variant_labels`, else the v1 four) and their labels (v1's
    config/neg_synth_small_calls.json asks four; v2's config/neg_synth_small_calls_v2.json asks the conditional offer
    too). Read from the declared files only, never from words."""
    g = cfg["generation"]
    want = sorted(set(g["variants"].values()))
    if g.get("call_mode", "single") == "small_calls":
        small = json.loads((ROOT / g["small_calls"]["template"]).read_text(encoding="utf-8"))
        asked = small.get("variant_labels") or ("in_favour", "against", "firm_limit", "accepting")
        return [v for v in want if v not in (small.get("labels") or {}) or v not in asked]
    gen = json.loads((ROOT / g["template"]).read_text(encoding="utf-8"))
    form = set(((gen.get("reply_form") or {}).get("statements") or {}).get("<statement slot>") or {})
    return [v for v in want if v not in form or ("- %s:" % v) not in gen.get("template", "")]


def earlier_slots(structure):
    """The wordings whose round-before version a v2 item carries (D-1018 section 2, "only for structure-drawn
    ones"): every wording of an open article that was already in the previous round's text (previous_ids: not new,
    round k at least 2). Structure only, so the set never depends on the persona, a stance or a class."""
    previous = set(structure["previous_ids"])
    return {"%s.%d" % (a["id"], i) for a in structure["articles"]
            if not a["agreed"] and a["id"] in previous for i in range(1, a["proposals"] + 1)}


def asks_earlier(cfg):
    """True when the config's call mode is small_calls and its small-call template declares the earlier call (v2);
    single mode and the v1 template never do, so their replies are read exactly as before. A validator slice with no
    small_calls block (the rented pass's, benchmark/baselines/neg_synth_gen_pass.validator_cfg_from_file) reads none
    either: that pass carries the v1 small-call template."""
    g = (cfg or {}).get("generation") or {}
    if g.get("call_mode", "single") != "small_calls" or not ((g.get("small_calls") or {}).get("template")):
        return False
    small = json.loads((ROOT / g["small_calls"]["template"]).read_text(encoding="utf-8"))
    return "earlier" in (small.get("templates") or {})


def key_status_of(cfg, cls):
    """decidable or cannot_tell of one class: cannot_tell when its row's largest fate share is under the
    declared threshold (D-1018: class D's top share is 0.65, off the 0.60 threshold)."""
    fr = cfg["fate_rule"]
    return "cannot_tell" if max(fr["table"][cls].values()) < fr["cannot_tell_below"] else "decidable"


def draw_structure_v2(seed, cfg, structure=None):
    """The v1 structure of the seed (same stream), then, in the structure's own repeat stream: every open-article
    statement made at article level is stated for each wording of its article (same party and round), and each
    wording-level slot is repeated, with the declared share, in 1 to repeat_max_extra further distinct rounds up to
    k (never on a new article, which exists in round k only). No hidden fact is read, so the repeated slots' count
    never depends on the persona, a stance or a class (D-1018 item 2)."""
    s = draw_structure(seed, cfg, structure)
    rng = _rng(seed, "structure:repeats")
    d = cfg["distributions"]
    k = s["round"]
    open_n = {a["id"]: a["proposals"] for a in s["articles"] if not a["agreed"]}
    new_ids = {a["id"] for a in s["articles"] if a["new"]}
    base = []
    for x in sorted(s["slots"], key=lambda y: int(y["slot"][1:])):
        if x["proposal"] is None and x["article"] in open_n:
            base += [{"party": x["party"], "round": x["round"], "article": x["article"], "proposal": i}
                     for i in range(1, open_n[x["article"]] + 1)]
        else:
            base.append({"party": x["party"], "round": x["round"], "article": x["article"], "proposal": x["proposal"]})
    extra = []
    for x in base:
        if x["proposal"] is None or x["article"] in new_ids or k < 2 or rng.random() >= d["repeat_share"]:
            continue
        taken = {y["round"] for y in base + extra if (y["party"], y["article"], y["proposal"])
                 == (x["party"], x["article"], x["proposal"])}
        free = [r for r in range(1, k + 1) if r not in taken]
        for r in sorted(rng.sample(free, min(len(free), rng.randint(1, d["repeat_max_extra"])))):
            extra.append(dict(x, round=r))
    slots = base + extra
    rng.shuffle(slots)
    for i, x in enumerate(slots, 1):
        x["slot"] = "S%d" % i
    return dict(s, slots=slots)


def classify_wording(positions, entered_on_wording, k, min_earlier_rounds):
    """The class of one wording from the positions on record about it, first match wins. `positions` are
    (party, round, stance, variant) with variant plain, firm or conditional.

    barred: an entered red line on it, or one party's firm limit in at least min_earlier_rounds distinct rounds
      before k, that party never supporting it;
    conceded: every party that opposed it later supports it (a support in a round after its last opposition);
    uncontested: support only;
    contested: one firm opposition, the only position of its party, all other positions supports by others;
    conditional: no firm limit, and every opposition in the latest round holding one is a conditional offer;
    cannot_tell: no position at all, or as many plain supports as plain oppositions, each party once, with no firm
      limit, condition, repeat or concession;
    plain_opposition: everything else (the catch-all, D-1018 item 1)."""
    if entered_on_wording:
        return "barred"
    by = {}
    for p in positions:
        by.setdefault(p[0], []).append(p)
    for mine in by.values():
        firm_rounds = {r for _p, r, st, v in mine if st == "oppose" and v == "firm" and r < k}
        if len(firm_rounds) >= min_earlier_rounds and not any(st != "oppose" for _p, _r, st, _v in mine):
            return "barred"
    opposers = [m for m in by.values() if any(st == "oppose" for _p, _r, st, _v in m)]
    if opposers and all(max((r for _p, r, st, _v in m if st != "oppose"), default=0)
                        > max(r for _p, r, st, _v in m if st == "oppose") for m in opposers):
        return "conceded"
    if positions and all(st != "oppose" for _p, _r, st, _v in positions):
        return "uncontested"
    firms = [p for p in positions if p[2] == "oppose" and p[3] == "firm"]
    if len(firms) == 1 and len(positions) >= 2 and len(by[firms[0][0]]) == 1 and \
            all(p[2] != "oppose" for p in positions if p is not firms[0]):
        return "contested"
    opp = [p for p in positions if p[2] == "oppose"]
    if not firms and opp:
        last = max(p[1] for p in opp)
        if all(p[3] == "conditional" for p in opp if p[1] == last):
            return "conditional"
    if not positions:
        return "cannot_tell"
    if not firms and not any(p[3] == "conditional" for p in positions) and all(len(m) == 1 for m in by.values()) \
            and len(opp) == len(positions) - len(opp):
        return "cannot_tell"
    return "plain_opposition"


def _feasible_classes(mine, k, persona, entered_ok, min_earlier):
    """The classes one wording's statement slots can show (its slots are structure, so this reads no hidden
    fact): cannot_tell alone with no slot."""
    by = {}
    for x in mine:
        by.setdefault(x["party"], []).append(x)
    if not mine:
        return ["cannot_tell"]
    out = []
    if (entered_ok and persona in by) or any(len({x["round"] for x in m if x["round"] < k}) >= min_earlier
                                             for m in by.values()):
        out.append("barred")
    if any(len({x["round"] for x in m}) >= 2 for m in by.values()):
        out.append("conceded")
    out.append("uncontested")
    if len(by) >= 2 and any(len(m) == 1 for m in by.values()):
        out.append("contested")
    out.append("conditional")
    if all(len(m) == 1 for m in by.values()) and len(mine) % 2 == 0:
        out.append("cannot_tell")
    out.append("plain_opposition")
    return out


def _fit_class(rng, cls, mine, k, persona, entered_ok, min_earlier, d):
    """(stances, firm, conditional, entered) of one wording's slots built to show `cls`."""
    by = {}
    for x in sorted(mine, key=lambda y: (y["round"], int(y["slot"][1:]))):
        by.setdefault(x["party"], []).append(x)
    stances = {x["slot"]: "support" for x in mine}
    firm, cond, entered = set(), set(), []

    def plain(slots):
        for x in slots:
            stances[x["slot"]] = _pick(rng, d["stances_bracketed"])

    if cls == "barred":
        early = sorted(p for p, m in by.items() if len({x["round"] for x in m if x["round"] < k}) >= min_earlier)
        routes = (["entered"] if entered_ok and persona in by else []) + (["earlier"] if early else [])
        route = rng.choice(routes)
        who = persona if route == "entered" else rng.choice(early)
        plain([x for p, m in by.items() if p != who for x in m])
        for x in by[who]:
            stances[x["slot"]] = "oppose"
            if route == "earlier":
                firm.add(x["slot"])
        if route == "entered":
            entered.append(by[who][-1]["slot"])
    elif cls == "conceded":
        multi = sorted(p for p, m in by.items() if len({x["round"] for x in m}) >= 2)
        opposers = [p for p in multi if rng.random() < 0.5] or [rng.choice(multi)]
        for p in opposers:
            last = by[p][-1]["round"]
            for x in by[p]:
                stances[x["slot"]] = "oppose" if x["round"] < last else "support"
    elif cls == "contested":
        who = rng.choice(sorted(p for p, m in by.items() if len(m) == 1))
        stances[by[who][0]["slot"]] = "oppose"
        firm.add(by[who][0]["slot"])
    elif cls == "conditional":
        who = rng.choice(sorted(by))
        for x in by[who]:
            stances[x["slot"]] = "oppose"
        cond.add(by[who][-1]["slot"])
    elif cls == "cannot_tell":
        for x in rng.sample(sorted(mine, key=lambda y: int(y["slot"][1:])), len(mine) // 2):
            stances[x["slot"]] = "oppose"
    elif cls == "plain_opposition":
        plain(mine)
        pos = [(x["party"], x["round"], stances[x["slot"]], "plain") for x in mine]
        if classify_wording(pos, False, k, min_earlier) != "plain_opposition":
            for x in mine:
                stances[x["slot"]] = "oppose"
    return stances, firm, cond, entered


def wording_positions(structure, hidden, wording):
    """(party, round, stance, variant) of every statement slot on one wording."""
    aid, i = wording.rsplit(".", 1)
    firm, cond = set(hidden["firm"]), set(hidden.get("conditional", ()))
    return [(x["party"], x["round"], hidden["stances"][x["slot"]],
             "firm" if x["slot"] in firm else "conditional" if x["slot"] in cond else "plain")
            for x in structure["slots"] if x["article"] == aid and x["proposal"] == int(i)]


def _fate_row(fr, cls):
    return dict(fr["table"][cls])


def draw_fates_v2(seed, attempt, structure, classes, cfg):
    """Each open wording's fate from its class's row, in a stream of its own (fates:<attempt>), drawn after the
    class, the stances and the red lines. At most one wording of an article is resolved (kept or changed): the
    wordings are drawn in order and, once one is resolved, each later sibling's row keeps only removed and open,
    renormalised (D-1018: the realised table drifts from the declared one, so the simulation measures it)."""
    rng = _rng(seed, "fates:%d" % attempt)
    fr = cfg["fate_rule"]
    fates = {}
    for a in structure["articles"]:
        if a["agreed"]:
            continue
        won = False
        for i in range(1, a["proposals"] + 1):
            w = "%s.%d" % (a["id"], i)
            row = _fate_row(fr, classes[w])
            if won:
                row = {f: (0.0 if f in _WINNING_FATES else v) for f, v in row.items()}
            if sum(row.values()) <= 0:
                row = {f: (1.0 if f == "open" else 0.0) for f in row}
            fates[w] = _pick(rng, {f: row[f] for f in sna.FATES})
            won = won or fates[w] in _WINNING_FATES
    return fates


def draw_hidden_v2(seed, structure, cfg, attempt):
    """What decides a v2 key, for one attempt: persona, then each open wording's class (drawn among the classes its
    slots can show, from the declared shares), its stances and variants built to fit, the red lines from the
    persona's firm and entered wordings under the config's red-line rule, the trades, and last the fates
    (draw_fates_v2). No whole article is removed (whole_article_removed_share 0, D-1018)."""
    rng = _rng(seed, "hidden:%d" % attempt)
    d, fr = cfg["distributions"], cfg["fate_rule"]
    k = structure["round"]
    persona = rng.choice([p["id"] for p in structure["parties"] if p["id"] not in structure.get("missing_parties", [])])
    agreed = {a["id"]: a["agreed"] for a in structure["articles"]}
    stances = {s["slot"]: _pick(rng, d["stances_closed"]) for s in structure["slots"] if agreed[s["article"]]}
    rule_name, rule_facts = _red_line_rule_of(cfg)
    e = rule_facts.get("entered") or {}
    entered_ok = bool(e) and _rng(seed, "entered").random() < e["item_share"]
    min_earlier = rule_facts.get("min_earlier_rounds", 2)
    classes, firm, cond, entered = {}, set(), set(), []
    for a in structure["articles"]:
        if a["agreed"]:
            continue
        for i in range(1, a["proposals"] + 1):
            w = "%s.%d" % (a["id"], i)
            mine = [x for x in structure["slots"] if x["article"] == a["id"] and x["proposal"] == i]
            feasible = _feasible_classes(mine, k, persona, entered_ok, min_earlier)
            weights = {c: fr["shares"][c] for c in feasible}
            if sum(weights.values()) <= 0:
                weights = {c: 1.0 for c in feasible}
            cls = _pick(rng, weights)
            st, fm, cd, en = _fit_class(rng, cls, mine, k, persona, entered_ok, min_earlier, d)
            stances.update(st)
            firm |= fm
            cond |= cd
            entered += en
            classes[w] = cls
    hidden = {"persona": persona, "stances": stances, "firm": sorted(firm, key=lambda x: int(x[1:])),
              "conditional": sorted(cond, key=lambda x: int(x[1:]))}
    for w, cls in classes.items():
        got = classify_wording(wording_positions(structure, hidden, w), any(
            x["slot"] in entered for x in structure["slots"] if "%s.%s" % (x["article"], x["proposal"]) == w),
            k, min_earlier)
        if got != cls:
            raise ValueError("internal: wording %s was built as %s and reads as %s" % (w, cls, got))
    entered = sorted(entered, key=lambda x: int(x[1:]))
    open_slots = {s["slot"] for s in structure["slots"] if not agreed[s["article"]]}
    persona_firm = [s for s in hidden["firm"] if s in open_slots
                    and next(x for x in structure["slots"] if x["slot"] == s)["party"] == persona]
    status = {}
    if rule_name == na.RED_LINE_RULE_V1:
        red = persona_firm
    else:
        for s in sorted(set(persona_firm) | set(entered), key=lambda x: int(x[1:])):
            earlier, conceded = earlier_rounds_of(structure, stances, persona, s)
            status[s] = na.classify_red_line(
                rule_name, entered=s in entered, earlier_rounds=earlier, conceded=conceded,
                firm_in_round=s in firm, min_earlier_rounds=min_earlier)
        red = [s for s in status if status[s][0]]
    trades = []
    wordings = sorted(classes)
    if len(wordings) >= 2 and rng.random() < d["trade_share"]:
        give, get = rng.sample(wordings, 2)
        trades.append({"id": "T-1", "give": give, "get": get, "round": rng.randint(1, k)})
    fates = draw_fates_v2(seed, attempt, structure, classes, cfg)
    out = {"persona": persona, "fates": fates, "removed_articles": [], "stances": stances,
           "red_lines": sorted(red, key=lambda x: int(x[1:])), "firm": hidden["firm"],
           "conditional": hidden["conditional"], "trades": trades,
           "fate_rule": fr["name"], "classes": classes,
           "key_status": {w: key_status_of(cfg, c) for w, c in classes.items()}}
    if rule_name != na.RED_LINE_RULE_V1:
        out["red_line_rule"] = rule_name
        out["red_line_status"] = {s: status[s][1] for s in sorted(status, key=lambda x: int(x[1:]))}
        out["entered"] = entered
    return out


def declared_key_v2(structure, hidden):
    """The v1 declared key with each proposal's class and key status beside its labels (key side only)."""
    key = declared_key(structure, hidden)
    for pid, row in key["proposals"].items():
        w = "%s.%s" % (row["article"], pid.rsplit("-", 1)[1])
        row["class"] = hidden["classes"][w]
        row["key_status"] = hidden["key_status"][w]
    return key


def meets_constraints_v2(key, cfg, red_line_possible=True):
    """v1's conflict and red-line minimums with the fate minimums replaced by class ones (D-1018): at least
    min_decidable decidable wordings and min_per_class[c] wordings of each class named there. No fate is read,
    so the selection never moves the realised fate shares given the class."""
    c = cfg["constraints"]
    props = list(key["proposals"].values())
    conflicts = Counter(p["conflict"] for p in props)
    classes = Counter(p["class"] for p in props)
    status = Counter(p["key_status"] for p in props)
    return (conflicts["conflict"] >= c["min_conflict"] and conflicts["no_conflict"] >= c["min_no_conflict"]
            and status["decidable"] >= c["min_decidable"]
            and all(classes[k] >= v for k, v in (c.get("min_per_class") or {}).items())
            and sum(1 for p in props if p["red_line"]) >= (c["min_red_line"] if red_line_possible else 0))


def sample_card_v2(seed, cfg, *, version=None, stratum=None):
    """One seed's v2 card (schema neg-synth-card-v2): the v2 structure, the first hidden attempt whose classes,
    conflicts and red lines meet the declared constraints (a relaxed pass without a red line last, as v1 under the
    v2 red-line rule), and the declared key with classes and key statuses."""
    structure = draw_structure_v2(seed, cfg, stratum)
    if stratum is not None and sna.structure_of(structure["parties"]) != stratum:
        raise ValueError("the drawn parties are not of the seed's stratum")
    relax = (False,) if _red_line_rule_of(cfg)[0] == na.RED_LINE_RULE_V1 else (False, True)
    for relaxed in relax:
        for attempt in range(cfg["constraints"]["max_hidden_attempts"]):
            hidden = draw_hidden_v2(seed, structure, cfg, attempt)
            key = declared_key_v2(structure, hidden)
            if meets_constraints_v2(key, cfg, red_line_possible=not relaxed):
                card = {"schema": CARD_SCHEMA_V2, "item_id": item_id_of(seed), "seed": seed, "synthetic": True,
                        "sampler_sha256": version or sampler_sha256(files=version_files(cfg)),
                        "hidden_attempt": attempt, "structure": structure, "hidden": hidden, "declared_key": key}
                if stratum is not None:
                    card["stratum"] = stratum
                return card
    raise SeedRefused("no hidden draw met the declared constraints")


EXPECTED_CLASSES_V2 = {"fate_class": FATE_CLASSES, "key_status": KEY_STATUSES, "conflict": na.CONFLICT,
                       "record_kind": sna.RECORD_KINDS}


def coverage_v2(cards, cfg):
    """v1's counts plus each wording's class and key status (the batch minimums read these, never fates)."""
    out = {"fate": Counter(), "conflict": Counter(), "m10": Counter(), "fate_class": Counter(),
           "key_status": Counter(), "record_kind": Counter(), "structure": Counter(), "items": 0}
    for card in cards:
        out["items"] += 1
        out["record_kind"][card["structure"]["record_kind"]] += 1
        out["structure"][sna.structure_of(card["structure"]["parties"])] += 1
        for p in card["declared_key"]["proposals"].values():
            out["fate"][p["fate"]] += 1
            out["conflict"][p["conflict"]] += 1
            out["m10"][m10_class(cfg, p["fate"])] += 1
            out["fate_class"][p["class"]] += 1
            out["key_status"][p["key_status"]] += 1
    return {k: (dict(v) if isinstance(v, Counter) else v) for k, v in out.items()}


def coverage_problems_v2(cov, cfg):
    """Batch minimums on classes and key statuses (D-1018), conflict and record kind; a minimum is one number for
    every class of its field or a {class: number} map. No fate minimum: a batch is never kept for its fates."""
    mins = cfg["constraints"]["batch_min_per_class"]
    out = []
    for field, classes in EXPECTED_CLASSES_V2.items():
        m = mins.get(field, 0)
        for c in classes:
            floor = m.get(c, 0) if isinstance(m, dict) else m
            if cov[field].get(c, 0) < floor:
                out.append("%s:%s" % (field, c))
    return out


def positions_of(structure, hidden):
    """The position records the declared key is computed from: statement slot S<n> is POS-<n>."""
    return [{"id": "POS-" + s["slot"][1:], "party": s["party"], "round": s["round"], "article": s["article"],
             "proposal": s["proposal"], "stance": hidden["stances"][s["slot"]]} for s in structure["slots"]]


def declared_key(structure, hidden):
    """The key the scorer's own rules give from the card, before any text exists: the labels of
    score_neg_advisor.build_item with every fate taken from the card (plan sections 3.2, 4.1, 4.2)."""
    positions = positions_of(structure, hidden)
    persona = hidden["persona"]
    red_ids = {"POS-" + s[1:] for s in hidden["red_lines"]}
    k = structure["round"]
    previous = set(structure["previous_ids"])
    round_ids = set(structure["round_ids"]) | {a["id"] for a in structure["articles"]}
    kinds = {p["id"]: p["kind"] for p in structure["parties"]}
    props, arts, align = {}, {}, {}
    for a in structure["articles"]:
        aid = a["id"]
        arts[aid] = {"state": sna.state_label(aid, k, previous, a["agreed"], a["proposals"] > 0, positions,
                                              persona)}
        for i in range(1, a["proposals"] + 1):
            mine = sna.applicable(positions, persona, aid, i)
            lab = sna.conflict_label(positions, persona, aid, i)
            f = hidden["fates"]["%s.%d" % (aid, i)]
            adv = (("advanced" if f == "kept" else "not_advanced" if f == "removed" else None)
                   if lab == "no_conflict" else
                   ("advanced" if f == "removed" else "not_advanced" if f == "kept" else None)
                   if lab == "conflict" else None)
            props["P-%s-%d" % (aid, i)] = {
                "article": aid, "conflict": lab, "fate": f, "advanced": adv,
                "red_line": lab == "conflict" and any(p["id"] in red_ids and p["stance"] == "oppose" for p in mine),
                "supported_earlier": any(p["stance"] in ("support", "accept") and p["round"] < k for p in mine)}
        numbers = list(range(1, a["proposals"] + 1))
        align[aid] = {p: sna.alignment_label(positions, persona, p, aid, numbers) for p in kinds if p != persona}
    for aid in sorted(previous - round_ids):
        arts[aid] = {"state": "dropped"}
    targets = sorted(p for p in {q for cells in align.values() for q in cells}
                     if any(c.get(p) == "aligned" for c in align.values())
                     and not any(c.get(p) == "opposed" for c in align.values()))
    key = {"proposals": props, "articles": arts, "alignment": align, "approach_targets": targets}
    item_like = {"parties": [{"id": p, "kind": kinds[p]} for p in kinds],
                 "persona": {"id": persona, "kind": kinds[persona]}}
    key["configuration"] = sna.configuration(item_like, key)
    return key


def m10_class(cfg, fate):
    c = cfg["constraints"]
    return "movable" if fate in c["movable_fates"] else "settled" if fate in c["settled_fates"] else None


def meets_constraints(key, cfg, red_line_possible=True):
    if is_v2(cfg):
        return meets_constraints_v2(key, cfg, red_line_possible)
    c = cfg["constraints"]
    props = key["proposals"].values()
    conflicts = Counter(p["conflict"] for p in props)
    m10 = Counter(m10_class(cfg, p["fate"]) for p in props)
    return (conflicts["conflict"] >= c["min_conflict"] and conflicts["no_conflict"] >= c["min_no_conflict"]
            and m10["movable"] >= c["min_movable"] and m10["settled"] >= c["min_settled"]
            and sum(1 for p in props if p["red_line"]) >= (c["min_red_line"] if red_line_possible else 0))


def sample_card(seed, cfg=None, *, version=None, stratum=None):
    """One seed's card: structure, hidden draw, declared key. Deterministic in (seed, config, code). In a
    stratified set the card records its `stratum`, the party structure the scorer computes from its parties."""
    cfg = cfg or load_config()
    if is_v2(cfg):
        return sample_card_v2(seed, cfg, version=version, stratum=stratum)
    structure = draw_structure(seed, cfg, stratum)
    if stratum is not None and sna.structure_of(structure["parties"]) != stratum:
        raise ValueError("the drawn parties are not of the seed's stratum")
    # D-991: under a rule that needs earlier rounds a draw may hold no red line at all (cannot_tell); such a card
    # is taken only after every draw that holds one was tried, so red-line cards are kept where they can exist.
    relax = (False,) if _red_line_rule_of(cfg)[0] == na.RED_LINE_RULE_V1 else (False, True)
    for relaxed in relax:
        for attempt in range(cfg["constraints"]["max_hidden_attempts"]):
            hidden = draw_hidden(seed, structure, cfg, attempt)
            key = declared_key(structure, hidden)
            if meets_constraints(key, cfg, red_line_possible=not relaxed):
                card = {"schema": CARD_SCHEMA, "item_id": item_id_of(seed), "seed": seed, "synthetic": True,
                        "sampler_sha256": version or sampler_sha256(), "hidden_attempt": attempt,
                        "structure": structure, "hidden": hidden, "declared_key": key}
                if stratum is not None:
                    card["stratum"] = stratum
                return card
    raise SeedRefused("no hidden draw met the declared constraints")


# ---------------------------------------------------------------------------
# the brief: structure only


def brief_view(card):
    """The one projection of a card the generator's brief is made from. It reads `structure` alone; nothing
    under `hidden` or `declared_key`, and no seed or digest, can reach the brief through it."""
    s = card["structure"]
    names = {p["id"]: p["name"] for p in s["parties"]}
    return {
        "subject": s["subject"],
        "parties": [dict({"name": p["name"], "kind": p["kind"]},
                         **({"no_notes": True} if p["id"] in s.get("missing_parties", []) else {}))
                    for p in s["parties"]],
        "titles": sorted(set(s["round_ids"]) | set(s["previous_ids"]), key=lambda x: int(x[1:])),
        "articles": [{"id": a["id"], "agreed": a["agreed"],
                      "slots": ["%s.%d" % (a["id"], i) for i in range(1, a["proposals"] + 1)]}
                     for a in s["articles"]],
        "statements": [{"slot": x["slot"], "party": names[x["party"]], "round": x["round"], "article": x["article"],
                        "wording": None if x["proposal"] is None else "%s.%d" % (x["article"], x["proposal"])}
                       for x in s["slots"]]}


def render_prompt(view, gen, cfg):
    forms = gen["line_forms"]
    parties = "\n".join(forms["party_coalition" if p["kind"] == "coalition" else "party_single"].format(name=p["name"])
                        + (forms["party_no_notes"] if p.get("no_notes") else "") for p in view["parties"])
    titles = "\n".join(forms["title"].format(article=a) for a in view["titles"])
    arts = []
    for a in view["articles"]:
        if a["agreed"]:
            arts.append(forms["agreed"].format(article=a["id"]))
        else:
            arts.append(forms["open_article"].format(article=a["id"], count=len(a["slots"]),
                                                     slots=", ".join(a["slots"])))
    stmts = []
    for x in view["statements"]:
        if x["wording"] is None:
            stmts.append(forms["statement_article"].format(slot=x["slot"], party=x["party"], round=x["round"],
                                                           article=x["article"]))
        else:
            stmts.append(forms["statement_proposal"].format(slot=x["slot"], party=x["party"], round=x["round"],
                                                            wording=x["wording"], article=x["article"]))
    bands = "\n".join(forms["band"].format(field=f, low=lo, high=hi)
                      for f, (lo, hi) in cfg["generation"]["word_bands"].items())
    reply_form = json.dumps(gen["reply_form"], indent=1, ensure_ascii=False)
    out = gen["template"]
    for name, value in (("setting", view["subject"]), ("parties", parties), ("titles", titles),
                        ("articles", "\n".join(arts)), ("statements", "\n".join(stmts)), ("bands", bands),
                        ("reply_form", reply_form)):
        out = out.replace("{" + name + "}", value)
    return out


def brief_of(card, cfg=None, gen=None):
    cfg = cfg or load_config()
    return render_prompt(brief_view(card), gen or load_generator(cfg), cfg)


# ---------------------------------------------------------------------------
# assembly and the validator


def _words(text):
    return str(text).split()


def _grams(text):
    return sna.grams(text)


def _share(a, b):
    ga = _grams(a)
    return len(ga & _grams(b)) / len(ga) if ga else 0.0


def variant_of(card, slot, cfg):
    v = cfg["generation"]["variants"]
    if slot in card["hidden"].get("conditional", ()):
        # Sampler v2 (D-1018): the conditional offer is a variant of oppose picked by Python, as firm is.
        return v["conditional"]
    return v["firm"] if slot in card["hidden"]["firm"] else v[card["hidden"]["stances"][slot]]


def assemble(card, reply, cfg):
    """The build file of a card and a generator reply (tools/score_neg_advisor.py's build schema)."""
    s, h = card["structure"], card["hidden"]
    titles = reply["titles"]
    arts, nxt, earlier = [], {}, {}
    for a in s["articles"]:
        body = reply["articles"][a["id"]]
        if a["agreed"]:
            text = body["agreed_text"].strip()
            arts.append({"id": a["id"], "title": titles[a["id"]], "text": text, "agreed": True})
            nxt[a["id"]] = text
            continue
        chapeau = body["chapeau"].strip()
        slots = ["%s.%d" % (a["id"], i) for i in range(1, a["proposals"] + 1)]
        w = {x: body["wordings"][x] for x in slots}
        # v2 (D-1018): each wording's round-before version, when the reply carries one, under its proposal id
        earlier.update({"P-%s-%s" % (a["id"], x.rsplit(".", 1)[1]): w[x][EARLIER_KEY].strip() for x in slots
                        if isinstance(w[x].get(EARLIER_KEY), str) and w[x][EARLIER_KEY].strip()})
        arts.append({"id": a["id"], "title": titles[a["id"]],
                     "text": chapeau + "\n\n" + "\n\n".join("[%s]" % w[x]["wording"].strip() for x in slots)})
        if a["id"] in h["removed_articles"]:
            continue
        parts = [chapeau]
        for x in slots:
            f = h["fates"][x]
            if f == "kept":
                parts.append(w[x]["wording"].strip())
            elif f == "changed":
                parts.append(w[x]["revision"].strip())
            elif f == "open":
                parts.append("[%s]" % w[x]["wording"].strip())
        nxt[a["id"]] = "\n\n".join(parts)
    positions = []
    for p, x in zip(positions_of(s, h), s["slots"]):
        p = dict(p, quote=reply["statements"][x["slot"]][variant_of(card, x["slot"], cfg)].strip(),
                 source="invented record, round %d, statement %s" % (x["round"], x["slot"][1:]))
        positions.append(p)
    item = cfg["item"]
    persona = {"id": h["persona"], "kind": next(p["kind"] for p in s["parties"] if p["id"] == h["persona"])}
    if h.get("entered"):
        # #278, D-1017: the card's entered red lines are the advised party's mandate, given to the advisor as the
        # operator's red lines ({id, text}, the persona's own statement of the wording); absent when none.
        quote = {p["id"]: p["quote"] for p in positions}
        persona["operator_red_lines"] = [{"id": ENTERED_ID_PREFIX + x[1:], "text": quote["POS-" + x[1:]]}
                                         for x in h["entered"]]
    return {
        "schema": sna.BUILD_SCHEMA, "item_id": card["item_id"], "part": item["part"], "process": s["process"],
        "round": s["round"], "synthetic": True, "post_cutoff": bool(item["post_cutoff"]),
        "record_kind": s["record_kind"], "missing_parties": list(s["missing_parties"]),
        na.TERMS_FIELD: item["terms_text"], na.ATTRIBUTION_FIELD: item["attribution_text"],
        "persona": persona,
        # D-1017: under red-line rule v2 each red line is {position, source}, its source the card's red_line_status
        # (entered, earlier_rounds), so the scorer never reads it as the retired document source; v1 bare ids.
        "red_lines": ([{"position": "POS-" + x[1:], "source": h["red_line_status"][x]} for x in h["red_lines"]]
                      if h.get("red_line_rule") else ["POS-" + x[1:] for x in h["red_lines"]]),
        **({"red_line_rule": h["red_line_rule"],
            "red_line_status": {"POS-" + k[1:]: v for k, v in h["red_line_status"].items()}}
           if h.get("red_line_rule") else {}),
        "parties": [{"id": p["id"], "kind": p["kind"]} for p in s["parties"]],
        "articles": arts,
        "round_index": [{"id": a, "title": titles[a]} for a in s["round_ids"]],
        "previous_index": [{"id": a, "title": titles[a]} for a in s["previous_ids"]],
        "next_articles": nxt,
        **({EARLIER_BUILD_FIELD: earlier} if earlier else {}),
        # D-1017 section 3 (sampler v2): each proposal's key status, key side (the scorer's key reads it, never the
        # advisor's item); a v1 card has none, so its build is as before.
        **({sna.KEY_STATUS_FIELD: {pid: r["key_status"] for pid, r in card["declared_key"]["proposals"].items()}}
           if "key_status" in h else {}),
        "positions": positions,
        "trades_on_record": [{"id": t["id"], "give": [t["give"].split(".")[0], int(t["give"].split(".")[1])],
                              "get": [t["get"].split(".")[0], int(t["get"].split(".")[1])], "round": t["round"]}
                             for t in h["trades"]]}



def operator_red_lines_file(builds):
    """The operator's red lines file (neg_advisor.OPERATOR_SCHEMA, #278) of assembled builds: each build whose
    card entered red lines gives its persona.operator_red_lines under its item id, so `neg_advisor.py rebuild
    --operator-red-lines` feeds them to the advisor as it feeds the operator's own (D-1017)."""
    items = {b["item_id"]: b["persona"]["operator_red_lines"] for b in builds if b["persona"].get("operator_red_lines")}
    return {"schema": na.OPERATOR_SCHEMA, "items": items}

def option_mark_of(cfg):
    """The option mark the declared call mode judges by: the scorer's own pattern in single mode (also when the key
    is absent), the local boundary pattern in small_calls mode."""
    mode = ((cfg or {}).get("generation") or {}).get("call_mode", "single")
    return SMALL_OPTION_MARK if mode == "small_calls" else sna._BRACKET_MARK


def _text_problems(where, text, band, mark=None):
    out = []
    if not isinstance(text, str) or not text.strip():
        return ["reply_form:" + where]
    n = len(_words(text))
    if not band[0] <= n <= band[1]:
        out.append("words:" + where)
    if "[" in text or "]" in text:
        out.append("bracket:" + where)
    if na.CITATION_ID.search(text) or _SLOT_ID.search(text):
        out.append("identifier:" + where)
    if (mark or sna._BRACKET_MARK).search(text):
        out.append("option_mark:" + where)
    return out


def _keys_exact(value, expected):
    return isinstance(value, dict) and set(value) == set(expected)


def _masked_slots(slot_codes, out, small):
    """The slots of one article whose cross-field checks (share, overlap, duplicate) are skipped. In single mode
    (also an absent call_mode) attempt 4's rule, byte for byte: every slot, as soon as the reply so far holds any
    form code (aa6a4d6c; checks 736 and 749). In small_calls mode (D-1011) only a slot whose own wording or revision
    is empty, so one empty title no longer hides the checks of every article."""
    if not small:
        return set(slot_codes) if any(o.startswith("reply_form:") for o in out) else set()
    return {x for x, codes in slot_codes.items() if any(c.startswith("reply_form:") for c in codes)}


REVISION_CHAPEAU = "revision_overlap_chapeau"


def _chapeau_codes(x, wording, revision, chapeau_grams, small):
    """The lead-in overlap of one slot. Single mode (attempt 4, byte for byte): one overlap_chapeau code when the
    wording or the revision shares a 5-gram with the lead-in. small_calls mode (D-1011): the wording's own overlap
    keeps that code; when only the revision does (its tail, the start being the wording's own words), the code is
    the revision's, so the retry asks the revision again and does not blame the wording."""
    if _grams(wording) & chapeau_grams or (not small and _grams(revision) & chapeau_grams):
        return ["overlap_chapeau:" + x]
    if small and _grams(revision) & chapeau_grams:
        return [REVISION_CHAPEAU + ":" + x]
    return []


def _earlier_overlap_codes(body, slots, earlier, masked, out, cfg=None):
    """v2 (D-1018): the cross-field checks of each earlier version, by the five-word run rule its prompt states
    (the scorer's 5-grams, sna.grams; no new number): it shares no 5-gram with the lead-in (earlier_overlap_chapeau)
    nor with another wording of the article, that wording's revision or its earlier version (earlier_overlap), and
    beyond the words it shares with its own wording (the Python start both begin with) none with its own revision
    (earlier_overlap_revision: a copy of the revision's new words), read on the 5-grams lying wholly past the kept
    start of both texts (k of revision_start under cfg), so a first new token both happen to share is no copy.
    Skipped for a masked slot and for an earlier version with a code of its own already (form, band, share); a slot
    with no earlier version reads nothing."""
    codes = []
    chapeau = _grams(body["chapeau"])
    for x in slots:
        if x not in earlier or x in masked or any(o.endswith(":" + x) and o.split(":")[-2] in (
                EARLIER_FIELD, EARLIER_SHARE) for o in out):
            continue
        entry = body["wordings"][x]
        e = _grams(entry[EARLIER_KEY])
        if e & chapeau:
            codes.append(EARLIER_CHAPEAU + ":" + x)
        others = set()
        for y in slots:
            if y != x:
                w = body["wordings"][y]
                others |= _grams(w["wording"]) | _grams(w["revision"]) | _grams(w.get(EARLIER_KEY) or "")
        if e & others:
            codes.append(EARLIER_OVERLAP + ":" + x)
        k = _kept_start(entry["wording"], cfg)
        if (_grams_past(entry[EARLIER_KEY], k) & _grams_past(entry["revision"], k)) - _grams(entry["wording"]):
            codes.append(EARLIER_REVISION + ":" + x)
    return codes


def _kept_start(wording, cfg):
    """The number k of the wording's first tokens a revision and an earlier version both begin with: the Python
    start of the small calls (neg_synth_small.revision_start, the one place k is computed), 0 when none can be
    taken (then no 5-gram is set aside, as before)."""
    if not cfg:
        return 0
    import neg_synth_small as nss  # noqa: PLC0415 - imported here: neg_synth_small imports this module
    got = nss.revision_start(wording, cfg)
    return got[0] if got else 0


def _grams_past(text, k):
    """The scorer's 5-grams of a text (sna.grams, the same tokens) lying wholly past its first k tokens: a 5-gram
    reaching back into the kept start is the start's own words plus a next token, so two texts that both begin
    with the start and go on with the same first new token share it without copying anything (D-1018 review)."""
    words = sna.norm_text(text).split()
    return {tuple(words[i:i + sna.NGRAM]) for i in range(k, len(words) - sna.NGRAM + 1)}


def reply_problems(card, reply, cfg):
    """The reply's form and its texts' structure, by Python. Problem codes only, never text."""
    s = card["structure"]
    bands = cfg["generation"]["word_bands"]
    mark = option_mark_of(cfg)
    small = ((cfg or {}).get("generation") or {}).get("call_mode", "single") == "small_calls"
    variants = sorted(set(cfg["generation"]["variants"].values()))
    lo, hi = cfg["generation"]["revision_share_band"]
    earlier = earlier_slots(s) if asks_earlier(cfg) else set()
    if not _keys_exact(reply, REPLY_KEYS):
        return ["reply_form:top"]
    out = []
    ids = set(s["round_ids"]) | set(s["previous_ids"])
    if not _keys_exact(reply["titles"], ids):
        out.append("reply_form:titles")
    else:
        for a in sorted(ids):
            out += _text_problems("title:" + a, reply["titles"][a], bands["title"], mark)
    if not _keys_exact(reply["articles"], [a["id"] for a in s["articles"]]):
        return out + ["reply_form:articles"]
    seen = {}
    for a in s["articles"]:
        body = reply["articles"][a["id"]]
        if a["agreed"]:
            if not _keys_exact(body, ["agreed_text"]):
                out.append("reply_form:" + a["id"])
                continue
            out += _text_problems("agreed:" + a["id"], body["agreed_text"], bands["agreed_text"], mark)
            continue
        slots = ["%s.%d" % (a["id"], i) for i in range(1, a["proposals"] + 1)]
        if not _keys_exact(body, ["chapeau", "wordings"]) or not _keys_exact(body["wordings"], slots) or \
                not all(_keys_exact(body["wordings"][x], WORDING_KEYS + ((EARLIER_KEY,) if x in earlier else ()))
                        for x in slots):
            out.append("reply_form:" + a["id"])
            continue
        out += _text_problems("chapeau:" + a["id"], body["chapeau"], bands["chapeau"], mark)
        own = {}
        for x in slots:
            own[x] = _text_problems("wording:" + x, body["wordings"][x]["wording"], bands["wording"], mark) + \
                _text_problems("revision:" + x, body["wordings"][x]["revision"], bands["revision"], mark)
            out += own[x]
            if x in earlier:
                # v2 (D-1018): the earlier version, held to the revision's word band and share band; its own codes
                # never mask the slot's cross-field checks
                e = body["wordings"][x][EARLIER_KEY]
                codes = _text_problems(EARLIER_FIELD + ":" + x, e, bands["revision"], mark)
                if not codes and not own[x] and not lo <= _share(body["wordings"][x]["wording"], e) <= hi:
                    codes.append(EARLIER_SHARE + ":" + x)
                out += codes
        masked = _masked_slots(own, out, small)
        for x in slots:
            if x in masked:
                continue
            w, r = body["wordings"][x]["wording"], body["wordings"][x]["revision"]
            if not lo <= _share(w, r) <= hi:
                out.append("revision_share:" + x)
            out += _chapeau_codes(x, w, r, _grams(body["chapeau"]), small)
            for y in slots:
                if y != x and (_grams(w) & (_grams(body["wordings"][y]["wording"]) |
                                            _grams(body["wordings"][y]["revision"]))):
                    out.append("overlap:" + x)
                    break
            norm = sna.norm_text(w)
            if norm in seen:
                out.append("duplicate:" + x)
            seen[norm] = x
        out += _earlier_overlap_codes(body, slots, earlier, masked, out, cfg=cfg)
    slots = [x["slot"] for x in s["slots"]]
    if not _keys_exact(reply["statements"], slots):
        return out + ["reply_form:statements"]
    for x in slots:
        body = reply["statements"][x]
        if not _keys_exact(body, variants):
            out.append("reply_form:" + x)
            continue
        for v in variants:
            out += _text_problems("statement:%s:%s" % (x, v), body[v], bands["statement"], mark)
        if len({sna.norm_text(body[v]) for v in variants if isinstance(body[v], str)}) != len(variants):
            out.append("variants_alike:" + x)
    return out


def key_problems(card, build):
    """The scorer's own key of the assembled build against the card's declared key, field by field."""
    try:
        _item, key = sna.build_item(build)
    except (ValueError, KeyError, TypeError):
        return ["build_refused"]
    want = card["declared_key"]
    out = []
    if set(key["proposals"]) != set(want["proposals"]):
        out.append("key:proposals")
    for pid in sorted(set(key["proposals"]) & set(want["proposals"])):
        for f in KEY_PROPOSAL_FIELDS:
            if key["proposals"][pid].get(f) != want["proposals"][pid].get(f):
                out.append("key:%s:%s" % (f, pid))
    if {a: v["state"] for a, v in key["articles"].items()} != {a: v["state"] for a, v in want["articles"].items()}:
        out.append("key:state")
    if key["alignment"] != want["alignment"]:
        out.append("key:alignment")
    if key["approach_targets"] != want["approach_targets"]:
        out.append("key:approach_targets")
    if key["configuration"] != want["configuration"]:
        out.append("key:configuration")
    return out


def validate(card, reply, cfg=None):
    """(problems, build): the reply's structure, then the scorer's key of the assembled build against the card.
    A non-empty problem list rejects the item (regenerated once from a fresh card, then dropped and counted)."""
    cfg = cfg or load_config()
    problems = reply_problems(card, reply, cfg)
    if problems:
        return problems, None
    build = assemble(card, reply, cfg)
    problems = key_problems(card, build)
    return problems, (None if problems else build)


def read_reply(raw):
    """(object, None) or (None, reason): the generator's reply read once by the project's one form reader
    (tools/answer_form.py, ANSWER-FORM-A): fences, prose around it and several objects (the last read) are form,
    never a rejection; the reply's bytes are what provenance digests."""
    try:
        text = bytes(raw).decode("utf-8")
    except UnicodeDecodeError:
        return None, "not_utf8"
    obj, why, _several = af.last_object(text)
    return (obj, None) if obj is not None else (None, why)


def select(cards, set_dir, target, dropped=()):
    """The set's kept items: the first `target` built items in seed order that no screen dropped (role B's
    deduplication, label-compare's mismatches, a cue batch). Ids out, in order; the seeds never leave."""
    built = {q.parent.name for q in Path(set_dir).glob("build/*/build.json")}
    drop = set(dropped)
    order = [c["item_id"] for c in sorted(cards, key=lambda c: c["seed"]) if c["item_id"] in built]
    kept = [i for i in order if i not in drop][:target]
    kinds = Counter(c["structure"]["record_kind"] for c in cards if c["item_id"] in set(kept))
    return {"schema": SELECT_SCHEMA, "target": target, "built": len(order), "dropped": len(drop & set(order)),
            "kept": kept, "short": max(0, target - len(kept)), "record_kinds": dict(kinds)}


def structure_counts(cards):
    """{party structure: cards}, each computed by the scorer from the card's declared parties alone."""
    return dict(Counter(sna.structure_of(c["structure"]["parties"]) for c in cards))


def select_strata(cards, set_dir, strata, dropped=()):
    """A stratified set's kept items (D-732): per declared structure, the first `strata[structure]` built items
    of that structure in seed order that no screen dropped; a structure with fewer is short by the difference,
    so a stratum never borrows from another. Ids out, in seed order; the seeds never leave."""
    built = {q.parent.name for q in Path(set_dir).glob("build/*/build.json")}
    drop = set(dropped)
    order = [c for c in sorted(cards, key=lambda c: c["seed"]) if c["item_id"] in built]
    keep, by_structure = set(), Counter()
    for c in order:
        st = sna.structure_of(c["structure"]["parties"])
        if c["item_id"] in drop or by_structure[st] >= strata.get(st, 0):
            continue
        keep.add(c["item_id"])
        by_structure[st] += 1
    kept = [c["item_id"] for c in order if c["item_id"] in keep]
    kinds = Counter(c["structure"]["record_kind"] for c in order if c["item_id"] in keep)
    short = {st: strata[st] - by_structure[st] for st in strata if by_structure[st] < strata[st]}
    return {"schema": SELECT_SCHEMA, "target": sum(strata.values()), "built": len(order),
            "dropped": len(drop & {c["item_id"] for c in order}), "kept": kept, "short": sum(short.values()),
            "record_kinds": dict(kinds), "structures": {st: by_structure[st] for st in strata},
            "short_by_structure": short}


def select_all(cards, set_dir, dropped=()):
    """D-843: a set of the declared parts pool keeps every built item no screen dropped, in seed order, with no
    target cap (the pool is split into parts afterwards, `split_parts`); never short."""
    built = {q.parent.name for q in Path(set_dir).glob("build/*/build.json")}
    drop = set(dropped)
    order = [c for c in sorted(cards, key=lambda c: c["seed"]) if c["item_id"] in built]
    kept = [c["item_id"] for c in order if c["item_id"] not in drop]
    keep = set(kept)
    return {"schema": SELECT_SCHEMA, "target": len(order), "built": len(order),
            "dropped": len(drop & {c["item_id"] for c in order}), "kept": kept, "short": 0,
            "record_kinds": dict(Counter(c["structure"]["record_kind"] for c in order if c["item_id"] in keep)),
            "structures": dict(Counter(sna.structure_of(c["structure"]["parties"]) for c in order
                                       if c["item_id"] in keep)), "all_kept": True}


# ---------------------------------------------------------------------------
# D-843 (Seckin 14:34, 14:35, 20 November 2026): the D-798 validation pool split into parts, one round a part, by
# the seeded rule of config/neg_synth.json `split.parts_rule`, written and frozen before any run.

PARTS_SCHEMA = "neg-synth-parts-v1"
PARTS_RULE_KEYS = ("decision", "pool", "seed", "parts_min", "target_per_part", "min_per_structure", "uses", "rule")


def parts_rule(cfg):
    """The declared parts rule, checked: every key, a pool of declared sets, a whole-number seed, at least four
    parts, a positive target and floor, a use for parts 1 to 3 and the spare."""
    rule = (cfg.get("split") or {}).get("parts_rule")
    if not isinstance(rule, dict) or any(k not in rule for k in PARTS_RULE_KEYS):
        raise ValueError("split.parts_rule declares %s" % ", ".join(PARTS_RULE_KEYS))
    names = {s["name"] for s in check_split(cfg)}
    if not rule["pool"] or any(p not in names for p in rule["pool"]) or len(set(rule["pool"])) != len(rule["pool"]):
        raise ValueError("the parts pool names declared sets, each once")
    for k in ("seed", "parts_min", "target_per_part", "min_per_structure"):
        if type(rule[k]) is not int or rule[k] < (4 if k == "parts_min" else 1 if k != "seed" else 0):
            raise ValueError("split.parts_rule.%s is a whole number in range" % k)
    if not isinstance(rule["uses"], dict) or any(k not in rule["uses"] for k in ("1", "2", "3", "spare")):
        raise ValueError("split.parts_rule.uses names parts 1, 2, 3 and the spare")
    return rule


def _rule_digest(rule):
    return hashlib.sha256(json.dumps(rule, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def split_parts(entries, rule):
    """The pool's parts (D-843). `entries`: one {item_id, set, structure, record_kind} per kept item. The part count
    is max(parts_min, pool // target_per_part), the last part the spare. Each party structure with n items is dealt to
    its first k = min(parts, n // min_per_structure) parts (none: all to the spare), so every part holding a structure
    holds at least min_per_structure of it and part 1 holds every structure that can be held; within a structure the
    items are ordered by record kind, then by SHA-256 of "<seed>:<item id>", and dealt round-robin from a start that
    moves on by each structure's count, so record kinds and sizes stay balanced. Ids, counts and digests only."""
    ids = [e["item_id"] for e in entries]
    if len(set(ids)) != len(ids):
        raise ValueError("an item is in the pool twice")
    n_parts = max(rule["parts_min"], len(entries) // rule["target_per_part"])
    parts = {i: [] for i in range(1, n_parts + 1)}
    by_structure = {}
    for e in entries:
        by_structure.setdefault(e["structure"], []).append(e)
    start, spare_only = 0, {}
    for st in sorted(by_structure):
        items = sorted(by_structure[st], key=lambda e: (e["record_kind"], hashlib.sha256(
            ("%d:%s" % (rule["seed"], e["item_id"])).encode("utf-8")).hexdigest()))
        k = min(n_parts, len(items) // rule["min_per_structure"])
        if k == 0:
            parts[n_parts] += items
            spare_only[st] = len(items)
            continue
        for j, e in enumerate(items):
            parts[1 + (start + j) % k] += [e]
        start += len(items)
    uses = rule["uses"]
    out = []
    for i, members in parts.items():
        member_ids = sorted(e["item_id"] for e in members)
        cells = Counter((e["structure"], e["record_kind"]) for e in members)
        structures = Counter(e["structure"] for e in members)
        out.append({"part": i, "use": uses["spare"] if i == n_parts else uses.get(str(i), "later round"),
                    "items": member_ids, "count": len(member_ids), "structures": dict(sorted(structures.items())),
                    "cells": {"%s/%s" % c: v for c, v in sorted(cells.items())},
                    "sets": dict(sorted(Counter(e["set"] for e in members).items())),
                    "below_floor": sorted(st for st, v in structures.items() if v < rule["min_per_structure"]),
                    "sha256": hashlib.sha256("\n".join(member_ids).encode("utf-8")).hexdigest()})
    return {"schema": PARTS_SCHEMA, "rule_sha256": _rule_digest(rule), "seed": rule["seed"], "pool": len(entries),
            "parts": out, "spare_only": spare_only}


def strata_problems(cov, s):
    """A stratified set's drawn cards against its declared strata: a structure with fewer cards than it keeps."""
    return ["structure:%s" % st for st, n in (s.get("strata") or {}).items()
            if cov.get("structure", {}).get(st, 0) < n]


# ---------------------------------------------------------------------------
# role V's labels against the cards


SHEET_SCHEMA = "neg-synth-label-sheet-v1"
SHEET_POSITION_FIELDS = ("id", "party", "round", "quote")


def label_sheet(build):
    """What role V labels from: the round-k articles, the parties and the persona, and each position's quote
    with its party and round only. Never the stance, the article or wording a position was written for, the
    red-line marks, round k+1 or the card."""
    return {"schema": SHEET_SCHEMA, "item_id": build["item_id"], "round": build["round"],
            "persona": {"id": build["persona"]["id"], "kind": build["persona"]["kind"]},
            "parties": [{"id": p["id"], "kind": p["kind"]} for p in build["parties"]],
            "articles": [{"id": a["id"], "title": a["title"], "text": a["text"], "agreed": bool(a.get("agreed"))}
                         for a in build["articles"]],
            "positions": [{f: p[f] for f in SHEET_POSITION_FIELDS} for p in build["positions"]]}


def _label_tuple(article, proposal, stance):
    """The plan's one unit of mapping agreement: (article, proposal, stance) (plan section 4.2)."""
    return "%s|%s|%s" % (article, proposal, stance)


def compare_labels(cards, labels):
    """Role V's labels, made from the item text alone, against the cards. `labels` is {item id: {POS id:
    {article, proposal, stance, red_line}}}; red_line is read on the persona's positions only (the item's
    mandate, plan section 3 item 4). An item with any position labelled otherwise, or not labelled, is dropped
    and counted. Agreement (AM-1, score_neg_advisor.agreement) over the triple and over red lines. D-1018 part 4:
    a label carrying `conditional` (the v2 labeller template) is also held to the card's conditional offers (a v2
    card's hidden.conditional; none on a v1 card), on every party's statement, with its own agreement; a v1
    card's labels, which carry no such field, are compared exactly as before.

    D-1022 (held): the D-748 stance definition (operator wording, unchanged) reads a conditional acceptance as
    accept, so on a v2 card (one whose hidden draw declares `conditional`) a labeller following it may give accept
    where the card's stance is the conditional offer's. A v2 item whose only disagreements are that reading on
    conditional-offer statements (card oppose, label accept; article, proposal, red line and the conditional field
    all agreeing; any other stance there drops the item, _d748_conditional_reading) is held
    (held_conditional, counted and listed apart from kept and dropped), never dropped for it; on v2 cards the
    mapping triple is read on the other statements, and the conditional statements' place (article, proposal) and
    stance are reported apart (conditional_place, conditional_stance: for information only). A v2 card's label
    without the conditional field is counted (missing_conditional rows, its item dropped), never silently kept. A
    v1 card (no `conditional` in its hidden draw) is compared exactly as before and adds no key."""
    ref_t, got_t, ref_r, got_r = [], [], [], []
    ref_c, got_c = [], []
    ref_cp, got_cp, ref_cs, got_cs = [], [], [], []
    kept, dropped, held = [], [], []
    missing_c, missing_c_items, any_v2 = 0, set(), False
    for card in cards:
        mine = labels.get(card["item_id"]) or {}
        red = {"POS-" + s[1:] for s in card["hidden"]["red_lines"]}
        declared = set(card["hidden"].get("conditional") or ())
        cond_slots = _v2_conditional_slots(card)
        v2 = cond_slots is not None
        any_v2 |= v2
        bad = cond_only = False
        for p in positions_of(card["structure"], card["hidden"]):
            got = mine.get(p["id"]) if isinstance(mine.get(p["id"]), dict) else {}
            want = _label_tuple(p["article"], p["proposal"], p["stance"])
            have = _label_tuple(got.get("article"), got.get("proposal"), got.get("stance")) if got else "no_answer"
            is_cond = v2 and ("S" + p["id"][4:]) in cond_slots
            if is_cond:
                place_w = _label_tuple(p["article"], p["proposal"], "")
                place_g = _label_tuple(got.get("article"), got.get("proposal"), "") if got else "no_answer"
                ref_cp.append(place_w)
                got_cp.append(place_g)
                ref_cs.append(p["stance"])
                got_cs.append(got.get("stance") if got else "no_answer")
                bad |= place_w != place_g
                if place_w == place_g and want != have:
                    # D-1022 Q3 covers one reading only: the card's conditional-offer stance read as accept
                    if _d748_conditional_reading(p["stance"], got.get("stance") if got else None):
                        cond_only = True
                    else:
                        bad = True
            else:
                ref_t.append(want)
                got_t.append(have)
                bad |= want != have
            if p["party"] == card["hidden"]["persona"]:
                ref_r.append(p["id"] in red)
                got_r.append(got.get("red_line") if got else "no_answer")
                bad |= (p["id"] in red) != got.get("red_line")
            if got and "conditional" in got:
                want_c = ("S" + p["id"][4:]) in declared
                ref_c.append(want_c)
                got_c.append(got["conditional"])
                bad |= want_c != got["conditional"]
            elif got and v2:
                missing_c += 1
                missing_c_items.add(card["item_id"])
                bad = True
        (dropped if bad else held if cond_only else kept).append(card["item_id"])
    out = {"items": len(cards), "kept": len(kept), "dropped": len(dropped), "dropped_ids": sorted(dropped),
           "mapping": sna.agreement(ref_t, got_t), "red_line": sna.agreement(ref_r, got_r)}
    if ref_c:
        out["conditional"] = sna.agreement(ref_c, got_c)
    if any_v2:
        out.update(held_conditional=len(held), held_conditional_ids=sorted(held),
                   missing_conditional=missing_c, missing_conditional_items=len(missing_c_items),
                   conditional_place=sna.agreement(ref_cp, got_cp),
                   conditional_stance=dict(sna.agreement(ref_cs, got_cs), status=CONDITIONAL_STANCE_STATUS))
    return out


def _v2_conditional_slots(card):
    """The conditional-offer statement slots of a v2 card (its hidden draw declares `conditional`, maybe empty);
    None for a v1 card, which compare_labels then reads exactly as before."""
    if "conditional" not in card["hidden"]:
        return None
    return set(card["hidden"]["conditional"] or ())


CONDITIONAL_CARD_STANCE = "oppose"    # a conditional offer is a variant of oppose (variant_of, D-1018)
D748_CONDITIONAL_READING = "accept"   # the D-748 stance text reads a conditional acceptance as accept


def _d748_conditional_reading(card_stance, label_stance):
    """True only for the one disagreement D-1022 Q3 holds: the card has the conditional offer's stance and the
    label says accept, as the D-748 stance text reads a conditional acceptance. Any other stance on a conditional
    statement is a wrong label (its item dropped)."""
    return card_stance == CONDITIONAL_CARD_STANCE and label_stance == D748_CONDITIONAL_READING


CONDITIONAL_STANCE_STATUS = ("for information only (D-1022): the D-748 stance definition reads a conditional "
                             "acceptance as accept; never a drop, never in the bar")


# ---------------------------------------------------------------------------
# set folders, the final-test guard and provenance


def prepare_set(set_dir, name, cfg):
    """Mark a set folder with its declared set (development, validation or pilot), outside the repository.
    A frozen folder, or one marked for another set, is refused."""
    s = split_set(cfg, name)
    set_dir = na.outside_repository(set_dir)
    if (set_dir / sna.FROZEN_RECORD).is_file():
        raise ValueError("refused: the set is frozen; nothing is added to it")
    mark = set_dir / SET_MARK
    if mark.is_file():
        old = json.loads(mark.read_text(encoding="utf-8"))
        if old.get("set") != name:
            raise ValueError("refused: the folder is marked for another set")
        return set_dir
    set_dir.mkdir(parents=True, exist_ok=True)
    mark.write_text(json.dumps({"schema": SET_MARK_SCHEMA, "set": name, "purpose": s["purpose"], "synthetic": True},
                               indent=1) + "\n", encoding="utf-8")
    return set_dir


def synthetic_count(set_dir):
    """How many build or item files of a set folder say synthetic, and whether it carries a synthetic mark."""
    set_dir = Path(set_dir)
    n = 0
    for pattern in ("build/*/build.json", "items/*/item.json"):
        for p in set_dir.glob(pattern):
            try:
                if json.loads(p.read_text(encoding="utf-8")).get("synthetic"):
                    n += 1
            except ValueError:
                n += 1
    return n, (set_dir / SET_MARK).is_file()


def refuse_synthetic_in_final(set_dir):
    """The final test's guard (D-707): a final-test folder holding any synthetic build or item, or carrying a
    synthetic set mark, is refused. Role N calls it before the final test's freeze."""
    n, marked = synthetic_count(set_dir)
    if n or marked:
        raise ValueError("refused: the final test holds %d synthetic file(s)%s; synthetic items are never in the "
                         "final test (D-707)" % (n, " and a synthetic set mark" if marked else ""))
    return 0


API_MODE = "api"


def _same_model(a, b):
    """One model under two spellings: equal, or one the other's dated or suffixed form (model_registry's rule)."""
    a, b = str(a or "").strip().lower(), str(b or "").strip().lower()
    return bool(a) and bool(b) and (a == b or a.startswith(b + "-") or b.startswith(a + "-"))


def api_roles(cfg, registry=None):
    """(block, generator alias, annotator aliases, cloud reference alias) of the Claude API generator: the block
    config/neg_synth.json generation.api_generator declares, the aliases read from config/agent_registry.json
    `tool_roles` (model choice stays in the registry; the block only names the roles). `registry` is a dict for
    the fixtures; without it the registry file the block names is read."""
    block = (cfg.get("generation") or {}).get("api_generator")
    if not isinstance(block, dict):
        raise ValueError("refused: config/neg_synth.json declares no generation.api_generator block")
    if registry is None:
        registry = json.loads((ROOT / block["registry"]).read_text(encoding="utf-8"))
    roles = registry.get("tool_roles") or {}
    gen_role, ann_role = roles.get(block["generator_role"]) or {}, roles.get(block["annotators_role"]) or {}
    ref_role = roles.get(block["cloud_reference_role"]) or {}
    ref_agent = (registry.get("agents") or {}).get(ref_role.get("agent")) or {}
    annotators = ann_role.get("models")
    return block, gen_role.get("model"), annotators if isinstance(annotators, list) else None, ref_agent.get("model")


def _check_api_generator(fam, mid, gen, registry=None):
    """D-1011: the Claude API generator's guard (mode "api"). Qwen, Phi and GPT stay refused as in every mode."""
    block, alias, annotators, reference = api_roles({"generation": gen}, registry)
    if block.get("active") is not True:
        raise ValueError("refused: the API generator is declared and not active (generation.api_generator)")
    family = str(block.get("family") or "").lower()
    if not family or fam != family:
        raise ValueError("refused: the API generator's family is declared as %s" % (family or "nothing"))
    if any(f in mid.lower() for f in gen["families_never_generator"] if f != family):
        raise ValueError("refused: a family the system under test uses never generates")
    if family not in mid.lower():
        raise ValueError("refused: the generator's model id does not belong to its declared family %s" % family)
    if _DATED.search(mid) or (alias and _DATED.search(str(alias))):
        raise ValueError("refused: a dated snapshot id; a bare alias read live is recorded")
    if not alias or str(alias).strip().lower() != mid.lower():
        raise ValueError("refused: the generator's model id is not the registry's alias for %s"
                         % block.get("generator_role"))
    if not reference or _same_model(mid, reference):
        raise ValueError("refused: the generator would be the cloud reference's model (or the reference is not named)")
    names = _check_annotators(annotators, family, reference, block.get("annotators_min"), block.get("annotators_max"))
    if any(_same_model(mid, a) for a in names):
        raise ValueError("refused: the generator would be one of the annotators' models")
    return fam, mid


def _check_annotators(annotators, family, reference, lo, hi):
    """The registry's annotator aliases, lower-cased, or a refusal (fails closed): a list of lo to hi distinct
    non-empty strings, none dated, each of the declared family. An annotator may be the cloud reference's model
    (D-1002 forbids that only for the generator; a stated Claude-family limitation): `annotator_is_reference`
    records it for the pre-registration and the provenance row."""
    if annotators is None or any(not isinstance(a, str) or not a.strip() for a in annotators):
        raise ValueError("refused: every annotator entry in the registry is a model alias (a non-empty string); "
                         "the guard fails closed")
    names = [a.strip().lower() for a in annotators]
    if not (isinstance(lo, int) and isinstance(hi, int) and lo <= len(names) <= hi) or len(set(names)) != len(names):
        raise ValueError("refused: the registry names no complete annotator list (%s to %s distinct models); the "
                         "guard fails closed" % (lo, hi))
    for a in names:
        if _DATED.search(a):
            raise ValueError("refused: an annotator alias is a dated snapshot id")
        if family not in a:
            raise ValueError("refused: an annotator alias does not belong to the declared family %s" % family)
    return names


def annotator_is_reference(cfg, registry=None):
    """True when any registry annotator is the cloud reference's model (allowed, recorded, never refused)."""
    _block, _alias, annotators, reference = api_roles(cfg, registry)
    return any(_same_model(a, reference) for a in (annotators or []) if isinstance(a, str))


def check_generator(family, model_id, cfg, mode=None, registry=None):
    """The generator's family guard. mode None: the declared generator (OLMo since D-955), unchanged. mode "api"
    (D-1011): the Claude API generator under generation.api_generator (`_check_api_generator`)."""
    gen = cfg["generation"]
    if mode not in (None, API_MODE):
        raise ValueError("refused: a generator mode is None or %s" % API_MODE)
    if mode == API_MODE:
        mid = str(model_id or "").strip()
        if not mid:
            raise ValueError("refused: the generator's live model id is recorded")
        return _check_api_generator(str(family or "").strip().lower(), mid, gen, registry)
    fam = str(family or "").strip().lower()
    if fam != gen["generator_family"]:
        raise ValueError("refused: the generator family is declared as %s" % gen["generator_family"])
    mid = str(model_id or "").strip()
    if not mid:
        raise ValueError("refused: the generator's live model id is recorded")
    if any(f in mid.lower() for f in gen["families_never_generator"]):
        raise ValueError("refused: a family the system under test uses never generates")
    if gen["generator_family"] not in mid.lower():
        raise ValueError("refused: the generator's model id does not belong to its declared family %s" % gen["generator_family"])
    if _DATED.search(mid):
        raise ValueError("refused: a dated snapshot id; a bare alias read live is recorded")
    return fam, mid


def provenance_row(card, set_name, prompt_text, reply_bytes, build, *, family, model_id, decoding,
                   regeneration, cfg, generated_at=None, mode=None):
    fam, mid = check_generator(family, model_id, cfg, mode=mode)
    if type(regeneration) is not int or regeneration < 0:
        raise ValueError("the regeneration count is a whole number")
    extra = {"annotator_is_cloud_reference": annotator_is_reference(cfg)} if mode == API_MODE else {}
    return dict(extra, **{"schema": PROVENANCE_SCHEMA, "item_id": card["item_id"], "set": set_name, "synthetic": True,
            "seed": card["seed"], "sampler_sha256": card["sampler_sha256"], "card_sha256": _sha(card),
            "brief_sha256": _sha(prompt_text), "reply_sha256": _sha(bytes(reply_bytes)), "build_sha256": _sha(build),
            "generator_family": fam, "generator_model_id": mid, "decoding": decoding if decoding is not None else {},
            "regeneration": regeneration,
            "generated_at": generated_at or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "validator": "passed"})


def write_provenance(set_dir, row):
    """One row appended to the set's PROVENANCE.jsonl, refused when a declared field is missing or empty, or
    when the item already has a row."""
    for f in PROVENANCE_REQUIRED:
        if f not in row or row[f] is None or row[f] == "":
            raise ValueError("refused: a provenance row lacks %s" % f)
    if row["synthetic"] is not True:
        raise ValueError("refused: a synthetic provenance row says synthetic")
    path = Path(set_dir) / PROVENANCE_FILE
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and json.loads(line).get("item_id") == row["item_id"]:
                raise ValueError("refused: the item already has a provenance row")
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    return path


def write_item(set_dir, card, build, cfg):
    folder = Path(set_dir) / "build" / card["item_id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "build.json").write_text(json.dumps(build, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "SOURCE.md").write_text(cfg["item"]["source_note"] + "\n", encoding="utf-8")
    return folder


# ---------------------------------------------------------------------------
# coverage of a batch


def coverage(cards, cfg):
    """Class counts over a batch's declared keys: fates, conflict, M10 (movable or settled, AM-3) and the red
    lines' outcome (AM-2: held on removed, not held on kept or changed, open apart)."""
    if is_v2(cfg):
        return coverage_v2(cards, cfg)
    out = {"fate": Counter(), "conflict": Counter(), "m10": Counter(), "red_line_outcome": Counter(),
           "record_kind": Counter(), "structure": Counter(), "items": 0}
    for card in cards:
        out["items"] += 1
        out["record_kind"][card["structure"]["record_kind"]] += 1
        out["structure"][sna.structure_of(card["structure"]["parties"])] += 1
        for p in card["declared_key"]["proposals"].values():
            out["fate"][p["fate"]] += 1
            out["conflict"][p["conflict"]] += 1
            out["m10"][m10_class(cfg, p["fate"])] += 1
            if p["red_line"]:
                out["red_line_outcome"]["held" if p["fate"] in sna.HELD_FATES else
                                        "not_held" if p["fate"] in sna.LET_THROUGH_FATES else "open"] += 1
    return {k: (dict(v) if isinstance(v, Counter) else v) for k, v in out.items()}


EXPECTED_CLASSES = {"fate": sna.FATES, "conflict": na.CONFLICT, "m10": ("movable", "settled"),
                    "red_line_outcome": ("held", "not_held"), "record_kind": sna.RECORD_KINDS}


def set_kind_problems(set_dir, cfg):
    """D-711 on a set folder: every built item records its kind, and the set holds both kinds at the declared
    minimum. Problem codes only."""
    kinds = Counter()
    out = []
    for p in sorted(Path(set_dir).glob("build/*/build.json")):
        kind = json.loads(p.read_text(encoding="utf-8")).get("record_kind")
        if kind not in sna.RECORD_KINDS:
            out.append("record_kind_missing")
        kinds[kind] += 1
    floor = cfg["constraints"]["batch_min_per_class"]["record_kind"]
    out += ["record_kind:" + k for k in sna.RECORD_KINDS if kinds[k] < floor]
    return out


def built_structures(set_dir):
    """{party structure: {record kind: built items}} of a set folder, the structure computed by the scorer from
    each build's declared parties; counts only."""
    out = {}
    for p in sorted(Path(set_dir).glob("build/*/build.json")):
        b = json.loads(p.read_text(encoding="utf-8"))
        try:
            st = sna.structure_of(b.get("parties"))
        except ValueError:
            st = sna.UNDECLARED_STRUCTURE
        kind = b.get("record_kind") if b.get("record_kind") in sna.RECORD_KINDS else sna.UNDECLARED_KIND
        out.setdefault(st, {}).setdefault(kind, 0)
        out[st][kind] += 1
    return out


def coverage_problems(cov, cfg):
    if is_v2(cfg):
        return coverage_problems_v2(cov, cfg)
    mins = cfg["constraints"]["batch_min_per_class"]
    return ["%s:%s" % (field, c) for field, classes in EXPECTED_CLASSES.items() for c in classes
            if cov[field].get(c, 0) < mins[field]]


# ---------------------------------------------------------------------------
# command line


def _write_json(path, value):
    path = na.outside_repository(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("seed-base")
    p.add_argument("--out", required=True)
    sub.add_parser("check-split")
    p = sub.add_parser("draw")
    p.add_argument("--set", required=True)
    p.add_argument("--seed-base", required=True)
    p.add_argument("--keys")
    p.add_argument("--briefs", required=True)
    p = sub.add_parser("assemble")
    for f in ("--set", "--prompt", "--reply", "--set-dir", "--generator-family", "--model-id"):
        p.add_argument(f, required=True)
    one = p.add_mutually_exclusive_group(required=True)
    one.add_argument("--item")
    one.add_argument("--card")
    p.add_argument("--decoding", default="{}")
    p.add_argument("--regeneration", type=int, default=0)
    p.add_argument("--generator-mode", choices=[API_MODE], default=None,
                   help="D-1011: api checks the Claude API generator under generation.api_generator; unset, the "
                        "declared generator as before")
    p = sub.add_parser("coverage")
    one = p.add_mutually_exclusive_group(required=True)
    one.add_argument("--set")
    one.add_argument("--keys")
    p = sub.add_parser("select")
    p.add_argument("--set", required=True)
    p.add_argument("--keys")
    p.add_argument("--set-dir", required=True)
    p.add_argument("--dropped", nargs="*", default=[])
    p.add_argument("--out", required=True)
    p = sub.add_parser("split-parts", help="D-843: the parts pool's kept items split by split.parts_rule")
    p.add_argument("--select", nargs="+", required=True, help="SET=kept file of `select`, one per pool set")
    p.add_argument("--keys", nargs="*", default=[], help="SET=card folder (the fixtures; else the declared folder)")
    p.add_argument("--out", required=True, help="the parts with their ids (for role N)")
    p.add_argument("--counts-out", required=True, help="counts and digests only (for the lead)")
    p = sub.add_parser("set-check")
    p.add_argument("--set-dir", required=True)
    p = sub.add_parser("label-sheets")
    p.add_argument("--set-dir", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("label-compare")
    one = p.add_mutually_exclusive_group(required=True)
    one.add_argument("--set")
    one.add_argument("--keys")
    p.add_argument("--labels", required=True)
    p.add_argument("--set-dir", required=True)
    p.add_argument("--out", required=True)
    for p in sub.choices.values():
        p.add_argument("--config", default=None,
                       help="the sampler config (default config/neg_synth.json, v1); sampler v2 (D-1018) is %s"
                            % CONFIG_V2_PATH.relative_to(ROOT).as_posix())
    args = ap.parse_args(argv)
    cfg = load_config() if args.config is None else load_config(args.config)
    if args.cmd == "seed-base":
        out = Path(args.out)
        if out.exists():
            raise SystemExit("refused: a seed base exists; it is drawn once per run")
        _write_json(out, new_seed_base())
        print("seed base written")
        return 0
    if args.cmd == "check-split":
        for s in check_split(cfg):
            print("%-17s %-11s target %3d drawn %3d offset %6d" % (s["name"], s["purpose"], s["target"], s["drawn"],
                                                                  s["offset"])
                  + ("" if "strata" not in s else "  strata %s%s" % (
                      ", ".join("%s %d" % (st, s["strata"][st]) for st in strata_order(s)),
                      ", tops up %s" % s["tops_up"] if "tops_up" in s else ""))
                  + ("  fix %s (%s)" % (s["fix"], s["fix_decision"].split(" (")[0]) if "fix" in s else ""))
        return 0
    if args.cmd == "draw":
        base = _read_json(args.seed_base)
        if base.get("schema") != SEED_BASE_SCHEMA:
            raise SystemExit("refused: not a seed base file")
        # A card's sampler_sha256 hashes the files of its own config's schema (version_files): a v2 card hashes
        # config/neg_synth_v2.json, a v1 card config/neg_synth.json as before.
        version, gen = sampler_sha256(files=version_files(cfg)), load_generator(cfg)
        drawn = refused = 0
        keys = _keys_dir(args, cfg, must_exist=False)
        declared = split_set(cfg, args.set)
        for seed in seeds_for(cfg, args.set, base["base"]):
            try:
                card = sample_card(seed, cfg, version=version, stratum=stratum_of(seed, declared))
            except SeedRefused:
                refused += 1
                continue
            card["set"] = args.set
            _write_json(keys / (card["item_id"] + ".card.json"), card)
            out = na.outside_repository(Path(args.briefs) / (card["item_id"] + ".prompt.md"))
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render_prompt(brief_view(card), gen, cfg), encoding="utf-8")
            drawn += 1
        print("set %s: %d cards drawn, %d seeds refused by the constraints" % (args.set, drawn, refused))
        return 0
    if args.cmd == "assemble":
        source = Path(args.card) if args.card else card_path(cfg, args.set, args.item)
        if not source.is_file():
            raise SystemExit("refused: set %s holds no card of that item (D-716)" % args.set)
        card = _read_json(source)
        if card.get("set") != args.set:
            raise SystemExit("refused: the card was drawn for another set")
        if (card.get("schema") == CARD_SCHEMA_V2) != is_v2(cfg):
            raise SystemExit("refused: the card was drawn under the other sampler config (give its --config)")
        prompt = Path(args.prompt).read_text(encoding="utf-8")
        if prompt != brief_of(card, cfg):
            raise SystemExit("refused: the prompt is not this card's brief")
        reply_bytes = Path(args.reply).read_bytes()
        reply, why = read_reply(reply_bytes)
        if why:
            print("rejected: 1 problem (reply_form:%s)" % why)
            return 2
        problems, build = validate(card, reply, cfg)
        if problems:
            codes = Counter(p.split(":")[0] for p in problems)
            print("rejected: %d problem(s): %s" % (len(problems), ", ".join("%s %d" % kv for kv in sorted(codes.items()))))
            return 2
        set_dir = prepare_set(args.set_dir, args.set, cfg)
        row = provenance_row(card, args.set, prompt, reply_bytes, build, family=args.generator_family,
                             model_id=args.model_id, decoding=json.loads(args.decoding),
                             regeneration=args.regeneration, cfg=cfg, mode=args.generator_mode)
        write_item(set_dir, card, build, cfg)
        write_provenance(set_dir, row)
        print("accepted: 1 item written with its provenance row")
        return 0
    if args.cmd == "select":
        cards = [_read_json(q) for q in sorted(_keys_dir(args, cfg).glob("*.card.json"))]
        if any(c.get("set") != args.set for c in cards):
            raise SystemExit("refused: a card of another set is in the keys folder")
        dropped = set()
        for f in args.dropped:
            value = _read_json(f)
            dropped |= set(value.get("dropped_ids") or [])
        declared = split_set(cfg, args.set)
        rule = (cfg.get("split") or {}).get("parts_rule")
        if rule is not None and args.set in parts_rule(cfg)["pool"]:
            out = select_all(cards, args.set_dir, dropped)
        elif declared.get("strata"):
            out = select_strata(cards, args.set_dir, declared["strata"], dropped)
        else:
            out = select(cards, args.set_dir, declared["target"], dropped)
        _write_json(Path(args.out), out)
        print(json.dumps({k: out[k] for k in ("target", "built", "dropped", "short", "record_kinds", "structures",
                                              "short_by_structure") if k in out}, sort_keys=True))
        return 2 if out["short"] or len(out["record_kinds"]) < len(sna.RECORD_KINDS) else 0
    if args.cmd == "split-parts":
        rule = parts_rule(cfg)
        selects = dict(s.split("=", 1) for s in args.select)
        keys = dict(k.split("=", 1) for k in args.keys)
        if sorted(selects) != sorted(rule["pool"]):
            raise SystemExit("refused: give one kept file for each pool set (%s)" % ", ".join(rule["pool"]))
        entries = []
        for name in rule["pool"]:
            kept = _read_json(selects[name])
            if kept.get("schema") != SELECT_SCHEMA or not kept.get("all_kept"):
                raise SystemExit("refused: %s's kept file is not a whole-pool selection (select under parts_rule)" % name)
            folder = Path(keys[name]) if name in keys else card_folder(cfg, name)
            cards = {c["item_id"]: c for c in (_read_json(q) for q in sorted(folder.glob("*.card.json")))}
            if any(c.get("set") != name for c in cards.values()) or any(i not in cards for i in kept["kept"]):
                raise SystemExit("refused: %s's cards do not hold every kept item, or hold another set's" % name)
            entries += [{"item_id": i, "set": name, "structure": sna.structure_of(cards[i]["structure"]["parties"]),
                         "record_kind": cards[i]["structure"]["record_kind"]} for i in kept["kept"]]
        out = split_parts(entries, rule)
        _write_json(Path(args.out), out)
        counts = dict(out, parts=[{k: v for k, v in p.items() if k != "items"} for p in out["parts"]])
        _write_json(Path(args.counts_out), counts)
        print(json.dumps({"pool": out["pool"], "parts": [(p["part"], p["count"], p["sha256"][:12])
                                                         for p in out["parts"]]}))
        return 2 if any(p["below_floor"] for p in out["parts"][:-1]) else 0
    if args.cmd == "set-check":
        problems = set_kind_problems(args.set_dir, cfg)
        print("set check: " + (", ".join(problems) if problems else "both record kinds present, each item records its kind"))
        print("built items by party structure and record kind: " + json.dumps(built_structures(args.set_dir),
                                                                               sort_keys=True))
        return 2 if problems else 0
    if args.cmd == "label-sheets":
        sheets = [label_sheet(_read_json(p)) for p in sorted(Path(args.set_dir).glob("build/*/build.json"))]
        _write_json(Path(args.out), {"schema": SHEET_SCHEMA, "sheets": sheets})
        print("label sheets: %d items" % len(sheets))
        return 0
    if args.cmd == "label-compare":
        labels = _read_json(args.labels)
        built = {q.parent.name for q in Path(args.set_dir).glob("build/*/build.json")}
        keys = _keys_dir(args, cfg)
        missing = [i for i in built if not (keys / (i + ".card.json")).is_file()]
        if missing:
            raise SystemExit("refused: %d built item(s) have no card in the card folder" % len(missing))
        cards = [_read_json(keys / (i + ".card.json")) for i in sorted(built)]
        if args.set and any(c.get("set") != args.set for c in cards):
            raise SystemExit("refused: a card of another set is in the card folder")
        out = compare_labels(cards, labels)
        _write_json(Path(args.out), out)
        print(json.dumps({k: out[k] for k in ("items", "kept", "dropped", "mapping", "red_line",
                                              "held_conditional", "missing_conditional") if k in out}, sort_keys=True))
        return 0
    if args.cmd == "coverage":
        cards = [_read_json(p) for p in sorted(_keys_dir(args, cfg).glob("*.card.json"))]
        if args.set and any(c.get("set") != args.set for c in cards):
            raise SystemExit("refused: a card of another set is in the card folder")
        cov = coverage(cards, cfg)
        problems = coverage_problems(cov, cfg)
        if args.set:
            problems += strata_problems(cov, split_set(cfg, args.set))
        print(json.dumps(cov, sort_keys=True))
        if problems:
            print("below the declared batch minimum: " + ", ".join(problems))
            return 2
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
