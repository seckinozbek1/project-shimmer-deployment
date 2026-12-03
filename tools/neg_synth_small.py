#!/usr/bin/env python3
"""The generator's small-call mode (D-999 steps 2 and 4; NEG-SYNTH-A). Off unless config/neg_synth.json
`generation.call_mode` is "small_calls"; "single" (also an absent key) is the one-call form of attempt 4, unchanged.

In small_calls mode one item is written by many small calls, each answered in plain labelled lines (never JSON):

    1 call   titles of every article, one TITLE: line each;
    1 call   per agreed article (TEXT:), or per open article (LEAD-IN:, then one WORDING: line per slot);
    1 call   per open slot, its revision (REVISION:), D-1011: Python takes the first k words of the wording
             (k = 4 + round(mid x (N - 4)), N its words as the scorer's 5-grams count them, mid the middle of
             generation.revision_share_band) and the model writes a revision that starts with exactly them and
             then goes on differently; Python checks the start (the same tokens as the scorer's grams, and word
             k+1 differs) and a miss is a failed field;
    1 call   per statement slot (IN FAVOUR:, AGAINST:, FIRM LIMIT:, ACCEPTING:).

Sampler v2 (D-1018, config/neg_synth_small_calls_v2.json, schema neg-synth-small-calls-v2): the statement call asks
the versions the template's `variant_labels` declare (a fifth, CONDITIONAL, the conditional offer) and carries the
rule not to refer to what the party said in other rounds; a template declaring an `earlier` call also asks, per
wording whose article was already in the previous round's text (neg_synth.earlier_slots, structure only), its
round-before version (EARLIER:), begun with the same Python start as the revision and checked the same way.

Python maps every answer back to its id by order, so no call asks the model to copy an identifier, and each call
carries the text it refers to (a statement carries the wording it is about, an article call its title). Python
then assembles the same reply object `neg_synth.reply_problems` reads, so the validator is unchanged. Each field
that fails a form check is retried, at most `generation.small_calls.retries_per_field` times, by a small call that
asks for that field alone; the count of retries per kind is recorded beside the reader repair. The model is a
callable `generate(prompt) -> text`; nothing here loads a model. With an `engine` (the rented pass, which holds the
real tokenizer) each call is also counted in tokens before it is made and refused when the prompt plus the call's
allowance would pass the declared limit; the call gets a declared allowance of new tokens, its answer is seeded
with the first expected label and cut after the expected number of labelled lines; a reply at the allowance, a
refused call, and a field sharing a run of five or more words with the call type's worked example, each fail that
field, which the retry then asks again. GEN_API4 (D-1080): a template declaring `statement_retry` "failing_fields"
asks a statement retry only for the versions a problem code names (of equal versions, all but the first of each group),
shows the versions already written as kept, shows only the asked versions' lines of the worked example, and checks the
retry against the full statement example; a template without it asks all versions as before, byte for byte. The
revision and earlier prompts carry `next_word`, the wording's own word after the kept start, defined also when none follows. The per-call log (kind, tokens, allowance, retry flag) is in the record.
GEN_API4 remedies (D-1082): a template declaring `retry_detail` "own_field" (config/neg_synth_small_calls_v2.json
only, never read by the validator) asks every retry in more detail: the reason names the measured word count, the
direction and the field's limit per asked field, a retry shows only its own field's band line, a title, agreed,
chapeau or slot retry shows the asked label's line of its own call type's example and is checked against that
example and the old WORDING retry example together, a statement refreshed after a retry gets one retry of its own
in an explicit pass (its problems recomputed from the current body, the refresh marked in the call log), and the
earlier call, its retry and the slot's earlier call are shown the slot's current revision (the revision's retry
the kept earlier version), the revisions being asked before the earliers. Round 1 of the extra review (check 807,
same key): a start miss keeps its own retry reason, a revision and an earlier version written after a slot retry are
first writings with one retry in an explicit pass, the D-999 rule holds (a reply at the allowance fails its last field, a later label
line or none), the earlier prompts list the siblings' revisions and earlier versions. Absent the key, every prompt and field is
byte for byte as before. Prompts come from config/neg_synth_small_calls.json
(the worked examples live there, not here). Problem codes and counts are the only things reported.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_synth as ns  # noqa: E402

SMALL_SCHEMA = "neg-synth-small-calls-v1"
SMALL_SCHEMA_V2 = "neg-synth-small-calls-v2"
SMALL_SCHEMAS = (SMALL_SCHEMA, SMALL_SCHEMA_V2)
MODES = ("single", "small_calls")
VARIANT_LABELS = ("in_favour", "against", "firm_limit", "accepting")
FAILING_FIELDS = "failing_fields"
OWN_FIELD = "own_field"
_FIELD_HEADS = ("words", "bracket", "identifier", "option_mark")


# D-1082 R2a: the retry kinds whose example is their own call type's (example name, label key)
_OWN_EXAMPLE = {"retry_title": ("titles", "title"), "retry_agreed": ("agreed", "text"),
                "retry_chapeau": ("article", "chapeau"), "retry_slot": ("article", "wording")}
_OWN_RETRY_KINDS = tuple(_OWN_EXAMPLE)
# D-1082 R1: per retry unit kind, (label key of the asked field, its band name)
_FIELD_OF_KIND = {"title": ("title", "title"), "agreed": ("text", "agreed_text"), "chapeau": ("chapeau", "chapeau"),
                  "slot": ("wording", "wording"), "revision": ("revision", "revision"),
                  "earlier": ("earlier_text", "revision")}


def call_mode(cfg):
    """The declared call mode; an absent key is "single". Any other value refuses."""
    mode = (cfg.get("generation") or {}).get("call_mode", "single")
    if mode not in MODES:
        raise ValueError("generation.call_mode is one of %s" % ", ".join(MODES))
    return mode


def load_small(cfg):
    sc = (cfg.get("generation") or {}).get("small_calls")
    if not isinstance(sc, dict) or type(sc.get("retries_per_field")) is not int or sc["retries_per_field"] < 0:
        raise ValueError("generation.small_calls declares retries_per_field as a whole number")
    small = json.loads((ROOT / sc["template"]).read_text(encoding="utf-8"))
    if small.get("schema") not in SMALL_SCHEMAS:
        raise ValueError("the small-call template's schema is not one of %s" % ", ".join(SMALL_SCHEMAS))
    labels = variant_labels(small)
    if any(v not in (small.get("labels") or {}) for v in labels):
        raise ValueError("every declared statement version has a label in the small-call template")
    small["retries_per_field"] = sc["retries_per_field"]
    small["limits"] = check_limits(small.get("limits"))
    return small


def variant_labels(small):
    """The statement versions a statement call asks, in order: the template's `variant_labels` (v2: five, with the
    conditional offer), else the v1 four (VARIANT_LABELS)."""
    return tuple(small.get("variant_labels") or VARIANT_LABELS)


def failing_fields(small):
    """True when the small-call template declares `statement_retry` "failing_fields" (D-1080, GEN_API4): a statement
    retry asks only the versions that failed. Absent (the v1 file), the retry asks every version, as before."""
    return (small or {}).get("statement_retry") == FAILING_FIELDS


def own_field(small):
    """True when the small-call template declares `retry_detail` "own_field" (D-1082, GEN_API4 remedies R1 to R3).
    Absent (the v1 file), every retry and every earlier prompt is as before, byte for byte."""
    return (small or {}).get("retry_detail") == OWN_FIELD


def asks_earlier(small):
    """True when the small-call template declares the earlier call (v2, D-1018 section 2)."""
    return "earlier" in (small.get("templates") or {})


LIMIT_KEYS = ("context_limit_tokens", "tokens_per_word", "tokens_per_label", "margin_tokens", "band_of_label",
              "paragraphs", "example_run_words", "required_max_position_embeddings")


def check_limits(limits):
    """The declared token limits of the small calls (config/neg_synth_small_calls.json `limits`); anything else
    than the declared keys, a non-positive number or an unknown label refuses."""
    if not isinstance(limits, dict) or set(limits) != set(LIMIT_KEYS):
        raise ValueError("the small-call template's limits declare exactly %s" % ", ".join(LIMIT_KEYS))
    for k in ("context_limit_tokens", "margin_tokens", "tokens_per_label", "example_run_words",
              "required_max_position_embeddings"):
        if type(limits[k]) is not int or limits[k] <= 0:
            raise ValueError("limits.%s is a positive whole number" % k)
    if not isinstance(limits["tokens_per_word"], (int, float)) or limits["tokens_per_word"] <= 0:
        raise ValueError("limits.tokens_per_word is a positive number")
    if not isinstance(limits["band_of_label"], dict) or not isinstance(limits["paragraphs"], dict):
        raise ValueError("limits.band_of_label and limits.paragraphs are tables")
    return limits


def allowance_of(expect, small, cfg):
    """max_new_tokens of one call: the upper word limit of every field it asks (config generation.word_bands)
    times the declared tokens per word, plus the declared tokens per labelled line and the declared margin."""
    lim, bands = small["limits"], cfg["generation"]["word_bands"]
    words = sum(bands[lim["band_of_label"][k]][1] for k in expect)
    return int(math.ceil(words * lim["tokens_per_word"])) + len(expect) * lim["tokens_per_label"] + lim["margin_tokens"]


def over_budget(prompt_tokens, allowance, limits):
    """True when a call's prompt tokens plus its allowance pass the declared limit: the call is then refused."""
    return prompt_tokens + allowance > limits["context_limit_tokens"]


def run_words(text, n):
    """The set of runs of n consecutive words of a text, case-folded."""
    w = re.findall(r"\w+", str(text).casefold())
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def structure_view(card):
    """A card reduced to the structure fields the brief and the form validator read, nothing else: the card view
    the rented pass carries (never a stance, fate, key, persona or seed)."""
    s = card["structure"]
    return {"structure": {
        "subject": s["subject"], "round_ids": list(s["round_ids"]), "previous_ids": list(s["previous_ids"]),
        "missing_parties": list(s.get("missing_parties", [])),
        "parties": [{"id": p["id"], "name": p["name"], "kind": p["kind"]} for p in s["parties"]],
        "articles": [{"id": a["id"], "agreed": a["agreed"], "proposals": a["proposals"]} for a in s["articles"]],
        "slots": [{k: x[k] for k in ("party", "round", "article", "proposal", "slot")} for x in s["slots"]]}}


# ---------------------------------------------------------------------------
# prompts


def _fill(text, values):
    for k, v in values.items():
        text = text.replace("{" + k + "}", str(v))
    return text


def _bands(small, cfg, kind):
    bands = cfg["generation"]["word_bands"]
    return "\n".join(small["band_line"].format(field=f, low=bands[f][0], high=bands[f][1])
                     for f in small["band_fields"][kind])


def _band_line(small, cfg, field):
    """The band line of one field (D-1082 R1: a retry shows only its own field's)."""
    low, high = cfg["generation"]["word_bands"][field]
    return small["band_line"].format(field=field, low=low, high=high)


def _labels(small):
    return {"label_" + k: v for k, v in small["labels"].items()}


def prompt_of(kind, small, cfg, **values):
    """One call's prompt. `values` are the call's own placeholders (setting, title, count, ...)."""
    base = {"preamble": small["preamble"], "rules": small["rules"], "bands": _bands(small, cfg, kind),
            "example": small["examples"][kind]}
    base.update(_labels(small))
    base.update(values)
    template = small["templates"][kind]
    if own_field(small):
        template = small["own_field"]["templates"].get(kind, template)
    return _fill(template, base)


def _plain(text):
    """A text line without its markdown emphasis: every asterisk, and the underscores around it."""
    return re.sub(r"^[\s_]+|[\s_]+$", "", text.replace("*", ""))


def parse_lines(text, labels, expect=None, paragraphs=None, loss=None):
    """[(label key, value)] in order: a line starting with a declared label and a colon opens an answer, the lines
    after it (a blank line kept) belong to it until the next label. Prose before the first label is ignored.

    With `expect` (the label keys the call asked for, in order) the reply is cut after that many labelled lines
    and a field keeps only the paragraphs declared for its label in `paragraphs` (default one: the labelled line
    alone), so a closing remark never joins the last field. Only an expected label counts and uses a place: a
    declared label the call did not ask for, or one asked for fewer times (a second LEAD-IN, a TEXT:), is a stray,
    skipped with the lines after it, never using a place; each stray is appended to `loss` (a list) as a parse
    loss. A bare label (nothing after the colon but emphasis marks) takes the first text line after it, markdown
    emphasis stripped, whatever its paragraph allowance."""
    by_name = {v.upper(): k for k, v in labels.items()}
    head = re.compile(r"^[\s*#>\-]*(%s)\s*\**\s*:\s*\**\s*(.*)$" % "|".join(
        re.escape(n) for n in sorted(by_name, key=len, reverse=True)), re.I)
    out = []
    if expect is None:
        for line in str(text).splitlines():
            m = head.match(line)
            if m:
                out.append([by_name[m.group(1).upper()], m.group(2).strip()])
            elif out:
                out[-1][1] += "\n" + line.rstrip()
        return [(k, v.strip()) for k, v in out]
    paragraphs = paragraphs or {}
    para, pending_blank, closed = 1, False, False
    taken = Counter()
    for line in str(text).splitlines():
        m = head.match(line)
        if m:
            key = by_name[m.group(1).upper()]
            if len(out) >= len(expect):
                break
            if taken[key] >= list(expect).count(key):
                if loss is not None:
                    loss.append("stray_label")
                closed = True
                continue
            taken[key] += 1
            out.append([key, m.group(2).strip()])
            para, pending_blank, closed = 1, False, False
            continue
        if not out or closed:
            continue
        if not line.strip():
            pending_blank = True
            continue
        if not out[-1][1]:
            if pending_blank:   # a blank line after a bare label: what follows is a closing remark, not its value
                closed = True
                continue
            out[-1][1] = _plain(line)
            para = 1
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


def _take(parsed, key):
    return [v for k, v in parsed if k == key]


# ---------------------------------------------------------------------------
# the item


class Run:
    """One item's calls: the model callable, the counts, the largest prompt, the per-call log. With an `engine`
    (`engine.count(prompt, seed) -> tokens`) the calls are token-counted, seeded and given an allowance."""

    def __init__(self, generate, small=None, cfg=None, engine=None):
        self.generate, self.small, self.cfg, self.engine = generate, small, cfg, engine
        self.calls = Counter()
        self.retries = Counter()
        self.failures = Counter()
        self.losses = 0   # parse losses (stray labels), counted on their own, never as a failed field
        self.log = []
        self.largest = 0
        self.refreshes = 0
        self._example_runs = {}
        self.retried = Counter()    # (unit, label) -> retry calls this round (own_field only): never above one
        self.start_missed = set()   # (kind, slot) whose text the start check blanked last (own_field, finding 1)

    def _example(self, kind):
        ex = "revision" if kind in ("revision", "retry_revision") else "earlier" if kind in (
            "earlier", "retry_earlier") else "retry" if kind.startswith("retry") else kind
        if kind == "retry_statement" and failing_fields(self.small):
            ex = "statement"   # D-1080 K3: the retry is checked against the full statement example it was shown
        if own_field(self.small) and kind in _OWN_RETRY_KINDS:
            # D-1082 R2a: the example shown (its call type's, whole) and the old WORDING retry example together
            ex = (_OWN_EXAMPLE[kind][0], "retry")
        if ex not in self._example_runs:
            n = self.small["limits"]["example_run_words"]
            runs = set()
            for name in ((ex,) if isinstance(ex, str) else ex):
                for _k, v in parse_lines(self.small["examples"][name], self.small["labels"]):
                    runs |= run_words(v, n)
            self._example_runs[ex] = runs
        return self._example_runs[ex]

    def ask(self, kind, prompt, expect, retry=False, refresh=False, first_writing=False, unit=None):
        """[(label key, value)] of one call. A failed field is returned empty (the validator reports its form and
        the retry asks it again): a call refused for its size, the last field of a reply at the allowance, a field
        sharing a run of five or more words with the call type's worked example. `refresh` (D-1082 R2b, only under
        retry_detail own_field) marks a statement asked again from the text a retry replaced, apart in the log;
        `first_writing` marks a revision or earlier version written after its slot's wording was written again. Both
        are first writings of their field, never retries: the log flags them apart and `retry` stays false (D-1082
        round 2)."""
        if refresh or first_writing:
            retry = False
        self.calls[kind] += 1
        if retry:
            self.retries[kind] += 1
            if unit is not None and own_field(self.small):
                for label in expect:   # one field is asked in at most one retry-flagged call per round
                    self.retried[(unit, label)] += 1
                    if self.retried[(unit, label)] > 1:
                        raise AssertionError("a field is asked in a second retry call of one round")
        self.largest = max(self.largest, len(prompt))
        entry = {"kind": kind, "prompt_tokens": None, "new_tokens": None, "at_allowance": False, "retry": bool(retry),
                 "example_copy": 0}
        if refresh:
            entry["refresh"] = True
            self.refreshes += 1
        if first_writing:
            entry["first_writing"] = True
        self.log.append(entry)
        lab, lim = self.small["labels"], self.small["limits"]
        seed = allow = None
        if self.engine is not None:
            seed, allow = lab[expect[0]] + ":", allowance_of(expect, self.small, self.cfg)
            entry["prompt_tokens"], entry["allowance"] = self.engine.count(prompt, seed), allow
            if over_budget(entry["prompt_tokens"], allow, lim):
                entry["refused"] = True
                self.failures["budget_refused"] += 1
                return []
            got = self.generate(prompt, seed=seed, max_new_tokens=allow)
        else:
            got = self.generate(prompt)
        text = got["reply"] if isinstance(got, dict) else got
        if isinstance(got, dict) and got.get("new_tokens") is not None:
            entry["new_tokens"] = got["new_tokens"]
            entry["at_allowance"] = allow is not None and got["new_tokens"] >= allow
        lost = []
        parsed = parse_lines(text, lab, expect, lim["paragraphs"], lost)
        if lost:
            self.losses += len(lost)
            entry["parse_loss"] = len(lost)
        if entry["at_allowance"] and parsed:
            parsed[-1] = (parsed[-1][0], "")
            self.failures["at_allowance"] += 1
        runs, n = self._example(kind), lim["example_run_words"]
        for i, (k, v) in enumerate(parsed):
            if v and run_words(v, n) & runs:
                parsed[i] = (k, "")
                self.failures["example_copy"] += 1
                entry["example_copy"] += 1
        return parsed


def _wording_list(body, slots, skip=None):
    return "\n".join(body["wordings"][x]["wording"] for x in slots if x != skip)


def _reference(view, reply, x):
    """The text a statement slot refers to, carried in its call: the wording, or the article as a whole."""
    if x["wording"] is not None:
        return reply["articles"][x["article"]]["wordings"][x["wording"]]["wording"]
    body = reply["articles"][x["article"]]
    if "agreed_text" in body:
        return body["agreed_text"]
    return "\n\n".join([body["chapeau"]] + [w["wording"] for w in body["wordings"].values()])


def _subject_of(x):
    return "one wording of an article" if x["wording"] is not None else "an article as a whole"


def _article_parts(parsed, count):
    """(chapeau, [(wording, revision)] per slot) read in order: each WORDING opens a slot, a REVISION that follows it
    closes it, a REVISION with no WORDING before it is a slot of its own with the wording missing. A slot whose
    member is missing keeps it empty (a failed field) and no later slot shifts. When the lines make a number of slots
    other than the declared count (a whole pair, or a REVISION and the next WORDING, are missing, or a pair came in
    swapped order) no line can be placed with certainty: every slot is a failed field, asked again one by one."""
    items = list(parsed)
    chap = ""
    if items and items[0][0] == "chapeau":
        chap = items.pop(0)[1]
    slots = []   # [wording, revision], None for a member not seen
    for key, value in items:
        if key == "wording":
            slots.append([value, None])
        elif key == "revision":
            if slots and slots[-1][0] is not None and slots[-1][1] is None:
                slots[-1][1] = value
            else:
                slots.append([None, value])
    if len(slots) != count:
        return chap, [("", "")] * count
    return chap, [(w or "", r or "") for w, r in slots]


def initial_reply(view, small, cfg, run, earlier=()):
    """Stage by stage: the titles, then each article, then each statement. Returns the reply object. A field the
    answer did not hold is left an empty string, which the validator reports as its form problem. `earlier`: the
    wordings whose round-before version is asked (v2; empty otherwise), after the article's revisions."""
    lab = small["labels"]
    setting = view["subject"]
    ids = list(view["titles"])
    reply = {"titles": {}, "articles": {}, "statements": {}}
    got = _take(run.ask("titles", prompt_of("titles", small, cfg, setting=setting, count=len(ids)),
                        ["title"] * len(ids)), "title")
    for i, a in enumerate(ids):
        reply["titles"][a] = got[i] if i < len(got) else ""
    for a in view["articles"]:
        title = reply["titles"][a["id"]]
        if a["agreed"]:
            parsed = run.ask("agreed", prompt_of("agreed", small, cfg, setting=setting, title=title), ["text"])
            text = _take(parsed, "text")
            reply["articles"][a["id"]] = {"agreed_text": text[0] if text else ""}
            continue
        parsed = run.ask("article", prompt_of("article", small, cfg, setting=setting, title=title,
                                              count=len(a["slots"])),
                         ["chapeau"] + ["wording"] * len(a["slots"]))
        chap, pairs = _article_parts(parsed, len(a["slots"]))
        reply["articles"][a["id"]] = {"chapeau": chap, "wordings": {
            x: {"wording": pairs[i][0], "revision": ""} for i, x in enumerate(a["slots"])}}
        for x in a["slots"]:
            ask_revision(run, small, cfg, view, reply, x)
        for x in a["slots"]:
            if x in earlier:
                ask_earlier(run, small, cfg, view, reply, x)
    names = {}
    labels = variant_labels(small)
    for x in view["statements"]:
        names[x["slot"]] = x
        parsed = run.ask("statement", _statement_prompt(small, cfg, view, reply, x), list(labels))
        reply["statements"][x["slot"]] = {v: (_take(parsed, v) or [""])[0] for v in labels}
    return reply


def _statement_prompt(small, cfg, view, reply, x):
    return prompt_of("statement", small, cfg, setting=view["subject"], party=x["party"], round=x["round"],
                     subject=_subject_of(x), reference=_reference(view, reply, x))


# ---------------------------------------------------------------------------
# the revision of a wording (D-1011, plan section 1.2): Python fixes the kept stretch, the model writes the rest


def _tokens(text):
    """The words of a text exactly as the scorer's 5-grams count them (score_neg_advisor.grams over norm_text:
    case folded, brackets and option marks removed, punctuation kept, so "sends," is not "sends")."""
    return ns.sna.norm_text(text).split()


def revision_start(wording, cfg):
    """(k, start text) a revision of this wording must begin with, or None when none can be asked (a wording too
    short for one 5-gram beyond the stretch, or one whose own words the scorer reads differently: it fails its own
    form check and is asked again first). k = (n - 1) + round(mid x (N - (n - 1))), N the wording's tokens, n the
    scorer's gram length and mid the middle of generation.revision_share_band; the shared share of 5-grams is then
    (k - 4) / (N - 4), about mid. The start is the wording's first k words as written."""
    lo, hi = cfg["generation"]["revision_share_band"]
    words, tokens = str(wording or "").split(), _tokens(wording)
    gram = ns.sna.NGRAM - 1
    if len(tokens) <= ns.sna.NGRAM or len(words) != len(tokens):
        return None
    k = gram + int(round((lo + hi) / 2.0 * (len(tokens) - gram)))
    start = " ".join(words[:k])
    if _tokens(start) != tokens[:k] or k >= len(tokens):
        return None
    return k, start


def start_kept(wording, revision, k):
    """True when the revision keeps the wording's first k tokens exactly and its word k+1 differs (the scorer's
    tokens: punctuation kept). A revision no longer than the stretch does not go on, so it fails too."""
    w, r = _tokens(wording), _tokens(revision)
    return len(r) > k and r[:k] == w[:k] and (len(w) <= k or r[k] != w[k])


def _revision_values(view, reply, slot, cfg):
    a = _article_of(view, slot)
    body = reply["articles"][a["id"]]
    wording = body["wordings"][slot]["wording"]
    got = revision_start(wording, cfg)
    if got is None:
        return None
    words = str(wording).split()
    # D-1080 K4: the wording's own word after the kept start; defined also when none follows (then the plain text)
    next_word = words[got[0]] if got[0] < len(words) else "(no further word)"
    return got[0], {"title": reply["titles"][a["id"]], "chapeau": body["chapeau"], "wording": wording,
                    "start": got[1], "others": _wording_list(body, a["slots"], skip=slot) or "(none)",
                    "next_word": next_word}


def ask_revision(run, small, cfg, view, reply, slot, retry=False, reason=None, why_text=None, first_writing=False):
    """The revision of one slot, asked from the Python start of its current wording. No call is made for a wording
    no start can be taken from (the revision stays empty, a failed field). A reply that does not keep the start, or
    goes on with the wording's own next word, is a failed field (`revision_start` in the record's failed fields).
    Under retry_detail own_field (D-1082) a retry carries `why_text` (the measured reason of its own field), shows
    only the revision's band line and the earlier version kept beside it, when one is written."""
    a = _article_of(view, slot)
    entry = reply["articles"][a["id"]]["wordings"][slot]
    entry["revision"] = ""
    made = _revision_values(view, reply, slot, cfg)
    if made is None:
        return
    k, values = made
    if retry:
        why = why_text or small["retry_reasons"].get(reason, small["retry_reasons"]["reply_form"])
        context, extra = small["retry_context"]["revision"], {}
        if own_field(small):
            context = small["own_field"]["retry_context"]["revision"]
            values = dict(values, earlier_part=_earlier_part(small, entry))
            extra = {"bands": _band_line(small, cfg, "revision")}
        prompt = prompt_of("retry", small, cfg, setting=view["subject"],
                           context=_fill(context, values), reason=why,
                           form="%s: ..." % small["labels"]["revision"], example=small["examples"]["revision"],
                           **extra)
    else:
        prompt = prompt_of("revision", small, cfg, setting=view["subject"], **values)
    parsed = run.ask("retry_revision" if retry else "revision", prompt, ["revision"], retry=retry,
                      first_writing=first_writing, unit=("revision", slot))
    text = (_take(parsed, "revision") or [""])[0]
    run.start_missed.discard(("revision", slot))
    if text and not start_kept(values["wording"], text, k):
        run.failures["revision_start"] += 1
        text = ""
        if own_field(small):
            run.start_missed.add(("revision", slot))   # its retry says why (finding 1)
    entry["revision"] = text


def ask_earlier(run, small, cfg, view, reply, slot, retry=False, reason=None, why_text=None, first_writing=False):
    """The round-before version of one wording (v2, D-1018 section 2: "written like revision from a Python-taken
    start"), asked from the same Python start as its revision (revision_start of the wording alone) and checked the
    same way (start_kept); a miss is a failed field (`earlier_start`). No call is made for a wording no start can be
    taken from. The prompt carries the title, the lead-in and the wordings only: never a statement, stance or round.
    D-1082 (R3, amending D-1018 for a template declaring retry_detail own_field): the prompt, its retry (also the
    one after a slot's wording was written again) is also shown the slot's current revision, with the instruction
    to share no run of five or more words with it after the opening words; still the wordings only, never a
    statement, a stance, a party or a round. `why_text` is the measured reason of a retry (R1)."""
    a = _article_of(view, slot)
    entry = reply["articles"][a["id"]]["wordings"][slot]
    entry["earlier_text"] = ""
    made = _revision_values(view, reply, slot, cfg)
    if made is None:
        return
    k, values = made
    extra = {}
    if own_field(small):
        values = dict(values, revision=(entry["revision"] if str(entry.get("revision") or "").strip() else "(none)"),
                      siblings=_sibling_versions(view, reply, slot))
    if retry:
        why = why_text or small["retry_reasons"].get(reason, small["retry_reasons"]["reply_form"])
        context = small["retry_context"]["earlier"]
        if own_field(small):
            context = small["own_field"]["retry_context"]["earlier"]
            extra = {"bands": _band_line(small, cfg, "revision")}
        prompt = prompt_of("retry", small, cfg, setting=view["subject"],
                           context=_fill(context, values), reason=why,
                           form="%s: ..." % small["labels"]["earlier_text"], example=small["examples"]["earlier"],
                           **extra)
    else:
        prompt = prompt_of("earlier", small, cfg, setting=view["subject"], **values)
    parsed = run.ask("retry_earlier" if retry else "earlier", prompt, ["earlier_text"], retry=retry,
                      first_writing=first_writing, unit=("earlier", slot))
    text = (_take(parsed, "earlier_text") or [""])[0]
    run.start_missed.discard(("earlier", slot))
    if text and not start_kept(values["wording"], text, k):
        run.failures["earlier_start"] += 1
        text = ""
        if own_field(small):
            run.start_missed.add(("earlier", slot))   # its retry says why (finding 1)
    entry["earlier_text"] = text


def _sibling_versions(view, reply, slot):
    """The written revisions and earlier versions of the article's other wordings, one per line, or "(none)" (round 1
    finding 8: the earlier overlap code also fires on them, so the earlier prompts show them)."""
    body = _article_body(view, reply, slot)
    lines = []
    for x in _article_of(view, slot)["slots"]:
        if x == slot:
            continue
        for key in ("revision", "earlier_text"):
            text = body["wordings"][x].get(key)
            if isinstance(text, str) and text.strip():
                lines.append(_plain_line(text))
    return "\n".join(lines) or "(none)"


def _earlier_part(small, entry):
    """The kept earlier version beside a revision's retry (D-1082 R3), or nothing when none is written."""
    text = entry.get("earlier_text")
    if not isinstance(text, str) or not text.strip():
        return ""
    return _fill(small["own_field"]["earlier_part"], {"earlier": _plain_line(text)})


# ---------------------------------------------------------------------------
# a retry per field


def unit_of(problem):
    """(kind, key, variant or None, reason) the retry for a problem code asks for, or None."""
    parts = str(problem).split(":")
    reason = parts[0]
    if reason in _FIELD_HEADS or reason == "reply_form":
        parts = parts[1:]
    head = parts[0] if parts else ""
    if head in ("revision_share", "overlap", "overlap_chapeau", "duplicate", "variants_alike", ns.REVISION_CHAPEAU,
                ns.EARLIER_SHARE, ns.EARLIER_CHAPEAU, ns.EARLIER_OVERLAP, ns.EARLIER_REVISION):
        reason = head
    if head in ("title", "agreed", "chapeau") and len(parts) == 2:
        return (head, parts[1], None, reason)
    if head in ("revision", "revision_share", ns.REVISION_CHAPEAU) and len(parts) == 2:
        # D-1011: the revision alone is asked again, from the Python start of the wording as it stands
        return ("revision", parts[1], None, reason)
    if head in (ns.EARLIER_FIELD, ns.EARLIER_SHARE, ns.EARLIER_CHAPEAU, ns.EARLIER_OVERLAP,
                ns.EARLIER_REVISION) and len(parts) == 2:
        # v2 (D-1018): the earlier version alone is asked again, from the Python start of the wording as it stands
        return ("earlier", parts[1], None, reason)
    if head in ("wording", "overlap", "overlap_chapeau", "duplicate") and len(parts) == 2:
        return ("slot", parts[1], None, reason)
    if head == "statement" and len(parts) == 3:
        return ("statement", parts[1], parts[2], reason)
    if head == "variants_alike" and len(parts) == 2:
        return ("statement", parts[1], "*", reason)
    return None


def _article_of(view, slot):
    return next(a for a in view["articles"] if slot in a["slots"])


def _retry_prompt(small, cfg, view, reply, kind, key, fields, reason, why_text=None):
    ctx, lab, setting = small["retry_context"], small["labels"], view["subject"]
    why = why_text or small["retry_reasons"].get(reason, small["retry_reasons"]["reply_form"])
    extra = {}
    if kind == "title":
        context, asked = ctx["title"], ["title"]
    elif kind == "agreed":
        context, asked = _fill(ctx["agreed"], {"title": reply["titles"][key]}), ["text"]
    elif kind == "chapeau":
        body = reply["articles"][key]
        context = _fill(small["own_field"]["retry_context"]["chapeau"] if own_field(small) else ctx["chapeau"],
                        {"title": reply["titles"][key], "wordings": _wording_list(body, list(body["wordings"]))})
        asked = ["chapeau"]
    elif kind == "slot":
        a = _article_of(view, key)
        body = reply["articles"][a["id"]]
        context = _fill(ctx["slot"], {"title": reply["titles"][a["id"]], "chapeau": body["chapeau"],
                                      "others": _wording_list(body, a["slots"], skip=key) or "(none)"})
        asked = ["wording"]   # D-1011: its revision is asked next, from the new wording's Python start
    else:
        x = next(s for s in view["statements"] if s["slot"] == key)
        values = {"party": x["party"], "round": x["round"], "subject": _subject_of(x),
                  "reference": _reference(view, reply, x)}
        asked = list(fields)
        if failing_fields(small):
            # D-1080 K2: the asked versions described, the written ones shown as kept, only the asked versions' lines
            # of the worked example, only the statement band; the form lines stay `LABEL: ...`
            body = reply["statements"][key]
            kept = ["- %s" % _plain_line(body[v]) for v in variant_labels(small)
                    if v not in asked and isinstance(body.get(v), str) and body[v].strip()]
            values["asked"] = "\n".join("- %s" % small["variant_descriptions"][v] for v in asked)
            values["kept"] = "\n".join(kept) or "(none)"
            shown = dict(parse_lines(small["examples"]["statement"], lab))
            extra = {"bands": _bands(small, cfg, "statement"),
                     "example": "\n".join("%s: %s" % (lab[v], shown[v]) for v in asked if v in shown)}
        else:
            # round 2 finding 4: a statement context carrying {asked} and {kept} is filled on every path: without
            # failing_fields all versions are asked and none is kept (extra values never touch a context without them)
            values["asked"] = "\n".join("- %s" % small.get("variant_descriptions", {}).get(v, lab[v])
                                        for v in asked)
            values["kept"] = "(none)"
        context = _fill(ctx["statement"], values)
    form = "\n".join("%s: ..." % lab[k] for k in asked)
    if own_field(small) and kind != "statement":
        # D-1082 R1 and R2a: only the asked field's band line, and the asked label's line of its own call type's example
        name, label = _OWN_EXAMPLE["retry_" + kind]
        shown = dict(parse_lines(small["examples"][name], lab))
        extra = {"bands": _band_line(small, cfg, _FIELD_OF_KIND[kind][1]),
                 "example": "%s: %s" % (lab[label], shown[label])}
    return prompt_of("retry", small, cfg, setting=setting, context=context, reason=why, form=form, **extra), asked


def _plain_line(text):
    """A written version as one plain line (its own line breaks folded to spaces)."""
    return " ".join(str(text).split())


def failing_versions(small, variants, body):
    """The statement versions a retry asks (D-1080 K1), in the declared order: the versions a problem code names, and
    for variants_alike ("*") each group of equal non-blank versions keeps its first and asks all the later ones (the
    first is listed among the kept). Never every version for the sake of one; empty when nothing is left to ask."""
    labels = variant_labels(small)
    named = {v for v in variants if v != "*"}
    if "*" in variants:
        seen = set()
        for v in labels:
            text = body.get(v)
            if not isinstance(text, str) or not text.strip():
                continue
            norm = ns.sna.norm_text(text)
            if norm in seen:
                named.add(v)
            seen.add(norm)
    return [v for v in labels if v in named]


def _apply(reply, view, kind, key, asked, parsed):
    """Write the retry's answers into the reply; an answer not given leaves the field empty (a form problem)."""
    def one(k):
        return (_take(parsed, k) or [""])[0]
    if kind == "title":
        reply["titles"][key] = one("title")
    elif kind == "agreed":
        reply["articles"][key]["agreed_text"] = one("text")
    elif kind == "chapeau":
        reply["articles"][key]["chapeau"] = one("chapeau")
    elif kind == "slot":
        a = _article_of(view, key)
        old = reply["articles"][a["id"]]["wordings"][key]
        reply["articles"][a["id"]]["wordings"][key] = dict({"wording": one("wording"), "revision": ""},
                                                           **({"earlier_text": ""} if "earlier_text" in old else {}))
    else:
        for k in asked:
            reply["statements"][key][k] = one(k)


def _retry_units(problems, reasons=None):
    """{(kind, key): (set of variant labels or '*', reason head)} for the problem codes that name a field. The reason
    head is the unit's first. With `reasons` (a dict, under retry_detail own_field, D-1082 R1) every asked field also
    keeps its own: reasons[(kind, key)][variant or ""] is the reason head of the first code that named that field
    (a statement's versions each, "*" for variants_alike), so a unit with several asked fields keeps them all."""
    units = {}
    for p in problems:
        u = unit_of(p)
        if u is None:
            continue
        kind, key, variant, reason = u
        fields, _first = units.setdefault((kind, key), (set(), reason))
        if variant:
            fields.add(variant)
        if reasons is not None:
            reasons.setdefault((kind, key), {}).setdefault(variant or "", reason)
    return units


def _article_body(view, reply, slot):
    return reply["articles"][_article_of(view, slot)["id"]]


def _route_no_start(units, view, reply, cfg):
    """A revision unit whose wording gives no Python start (fewer than six scorer tokens, or words the scorer reads
    differently) cannot be asked: it goes to its slot instead (the wording is written again), reason no_start, and
    the revision's retry is not spent."""
    out = dict(units)
    for (kind, key), value in list(units.items()):
        if kind not in ("revision", "earlier"):
            continue
        if revision_start(_article_body(view, reply, key)["wordings"][key]["wording"], cfg) is None:
            del out[(kind, key)]
            out.setdefault(("slot", key), (set(), "no_start"))
    return out


def _covered_dropped(todo, tries, limit):
    """A slot asked again also asks its revision again (while that revision has a retry left), so a revision unit
    of a slot asked in the same round is dropped: a revision never gets two calls in one round."""
    return {u: v for u, v in todo.items() if not (u[0] in ("revision", "earlier") and ("slot", u[1]) in todo)}


def _retry_order(todo, explicit=False):
    """The round's units, the titles, chapeaux, slots and statements first and the revisions last, so a revision
    is never asked from a title, lead-in or wording the same round is about to replace. With `explicit` (retry_detail
    own_field, D-1082 R3) the order key is stated, not alphabetical: the other units, then the revisions, then the
    earlier versions, so an earlier version is asked from the revision of the same round, never the one it replaces."""
    if explicit:
        rank = {"revision": 1, "earlier": 2}
        return sorted(todo.items(), key=lambda item: (rank.get(item[0][0], 0), item[0]))
    return sorted(todo.items(), key=lambda item: (item[0][0] in ("revision", "earlier"), item[0]))


def _refresh_statements(run, small, cfg, view, reply, before):
    """A statement is written about the text it carries: when a retry replaced that text (`before` is each
    statement slot's reference before the retry), the statement is asked again from the new text, counted as a retry
    of kind statement, never left on the old one. A reference left empty is not asked about. Returns the slots
    asked again; under retry_detail own_field (D-1082 R2b) each such call is marked `refresh` in the call log."""
    labels = variant_labels(small)
    done = []
    for x in view["statements"]:
        now = _reference(view, reply, x)
        if now != before[x["slot"]] and now.strip():
            got = run.ask("statement", _statement_prompt(small, cfg, view, reply, x), list(labels),
                          retry=True, refresh=own_field(small))
            reply["statements"][x["slot"]] = {v: (_take(got, v) or [""])[0] for v in labels}
            done.append(x["slot"])
    return done


def _field_text(reply, view, kind, key, field):
    """The current text of the field a retry unit asks (D-1082 R1), or None."""
    if kind == "title":
        return reply["titles"].get(key)
    if kind == "statement":
        return reply["statements"].get(key, {}).get(field)
    if kind == "agreed":
        return reply["articles"].get(key, {}).get("agreed_text")
    if kind == "chapeau":
        return reply["articles"].get(key, {}).get("chapeau")
    entry = _article_body(view, reply, key)["wordings"][key]
    return entry.get({"slot": "wording", "revision": "revision", "earlier": "earlier_text"}[kind])


def _why_text(small, cfg, view, reply, kind, key, fields, reason, field_reasons, start_missed=()):
    """The reason of a retry under retry_detail own_field (D-1082 R1): per asked field its own reason, and for a
    words reason the measured word count, the direction and the field's limit, read from the text as it stands.
    One asked field gives its sentence alone; several give each, headed by its label."""
    bands, lab = cfg["generation"]["word_bands"], small["labels"]
    own, parts = field_reasons.get((kind, key)) or {}, []
    for f in (fields if kind == "statement" else [_FIELD_OF_KIND[kind][0]]):
        why = (own.get(f) or own.get("*") or reason) if kind == "statement" else (own.get("") or reason)
        if why == "reply_form" and (kind, key) in start_missed:
            why = "revision_share" if kind == "revision" else "earlier_share"   # round 1 finding 1
        text = small["retry_reasons"].get(why, small["retry_reasons"]["reply_form"])
        value = _field_text(reply, view, kind, key, f)
        if why == "words" and isinstance(value, str):
            low, high = bands["statement" if kind == "statement" else _FIELD_OF_KIND[kind][1]]
            n = len(ns._words(value))
            way = "words_below" if n < low else "words_above" if n > high else None
            if way:
                text = _fill(small["own_field"]["reasons"][way], {"label": lab[f], "count": n, "low": low, "high": high})
        parts.append(text if len(fields) < 2 or kind != "statement" else "%s: %s" % (lab[f], text))
    return " ".join(parts)


def _statement_retry(run, small, cfg, view, reply, key, variants, reason, tries, field_reasons=None):
    """One statement unit's retry: the versions the problem codes name (failing_versions under failing_fields), its
    prompt, one call, the answers written in. With `field_reasons` (own_field) the reason is each field's own."""
    labels = variant_labels(small)
    fields = [v for v in labels if "*" in variants or v in variants]
    if failing_fields(small):
        fields = failing_versions(small, variants, reply["statements"][key])
        if not fields:   # D-1080 K1: nothing left to ask, so no call; the try is spent
            tries[("statement", key)] += 1
            return
    why = None if field_reasons is None else _why_text(small, cfg, view, reply, "statement", key, fields, reason,
                                                       field_reasons)
    prompt, asked = _retry_prompt(small, cfg, view, reply, "statement", key, fields, reason, why)
    tries[("statement", key)] += 1
    parsed = run.ask("retry_statement", prompt, asked, retry=True, unit=("statement", key))
    _apply(reply, view, "statement", key, asked, parsed)


def _statement_pass(run, small, cfg, view, reply, card, tries, limit):
    """D-1082 R2b: the statements' retries of one round, asked after the other retries and their refreshes, from the
    problems computed again on the reply as it stands (a refreshed statement is a new first writing; a unit queued
    before a refresh is never asked about its old versions). Each statement gets at most its remaining tries."""
    field_reasons = {}
    units = _retry_units(ns.reply_problems(card, reply, cfg), field_reasons)
    for (kind, key), (variants, reason) in sorted(units.items()):
        if kind == "statement" and tries[(kind, key)] < limit:
            _statement_retry(run, small, cfg, view, reply, key, variants, reason, tries, field_reasons)


def _rewritten_pass(run, small, cfg, view, reply, card, tries, limit, rewritten):
    """Round 1 finding 4 (own_field): the revision and the earlier version of a slot whose wording was written again
    in this round are first writings, asked from the new wording; each that still fails gets its one retry here, from
    the problems computed again on the reply as it stands, revisions before earlier versions."""
    if not rewritten:
        return
    field_reasons = {}
    units = _retry_units(ns.reply_problems(card, reply, cfg), field_reasons)
    for kind in ("revision", "earlier"):
        for key in rewritten:
            unit = (kind, key)
            if unit not in units or tries[unit] >= limit:
                continue
            if revision_start(_article_body(view, reply, key)["wordings"][key]["wording"], cfg) is None:
                continue   # no start can be taken: no call (routed to its slot, as in the round)
            tries[unit] += 1
            why = _why_text(small, cfg, view, reply, kind, key, [], units[unit][1], field_reasons, run.start_missed)
            (ask_revision if kind == "revision" else ask_earlier)(
                run, small, cfg, view, reply, key, retry=True, reason=units[unit][1], why_text=why)


def generate_item(card, cfg, generate, small=None, engine=None):
    """(reply, record) of one item in small_calls mode. The reply is the object `neg_synth.reply_problems` reads;
    the record counts calls and retries per kind, the largest prompt, the failed fields by reason and the per-call
    log, never a text. `engine` (see Run) is given by the rented pass only; `generate` is then called
    `generate(prompt, seed=..., max_new_tokens=...)` and its reply carries the seed."""
    small = small or load_small(cfg)
    view = ns.brief_view(card)
    run = Run(generate, small, cfg, engine)
    earlier = ns.earlier_slots(card["structure"]) if asks_earlier(small) else set()
    reply = initial_reply(view, small, cfg, run, earlier)
    labels = variant_labels(small)
    limit = small["retries_per_field"]
    tries = Counter()
    own = own_field(small)
    for _round in range(limit):
        field_reasons = {}
        run.retried.clear()
        problems = ns.reply_problems(card, reply, cfg)
        units = _route_no_start(_retry_units(problems, field_reasons) if own else _retry_units(problems),
                                view, reply, cfg)
        rewritten = []
        todo = _covered_dropped({u: v for u, v in units.items() if tries[u] < limit}, tries, limit)
        if not todo:
            break
        for (kind, key), (variants, reason) in (_retry_order(todo, True) if own else _retry_order(todo)):
            if own and kind == "statement":
                continue   # D-1082 R2b: asked in the explicit pass below, after every refresh of this round
            why = _why_text(small, cfg, view, reply, kind, key, [], reason, field_reasons,
                            run.start_missed) if own else None
            if kind == "revision":
                tries[(kind, key)] += 1
                ask_revision(run, small, cfg, view, reply, key, retry=True, reason=reason, why_text=why)
                continue
            if kind == "earlier":
                tries[(kind, key)] += 1
                ask_earlier(run, small, cfg, view, reply, key, retry=True, reason=reason, why_text=why)
                continue
            if kind == "statement":
                _statement_retry(run, small, cfg, view, reply, key, variants, reason, tries)
                continue
            fields = []
            prompt, asked = _retry_prompt(small, cfg, view, reply, kind, key, fields, reason, why)
            tries[(kind, key)] += 1
            before = {x["slot"]: _reference(view, reply, x) for x in view["statements"]}
            parsed = run.ask("retry_" + kind, prompt, asked, retry=True, unit=(kind, key))
            _apply(reply, view, kind, key, asked, parsed)
            if kind == "slot" and own:
                # round 1 finding 4: a revision and an earlier version written after a slot retry are first writings:
                # each is asked now and gets its one retry in the explicit pass below
                rewritten.append(key)
                tries[("revision", key)] = 0
                ask_revision(run, small, cfg, view, reply, key, retry=True, reason="wording_changed",
                             first_writing=True)
                if key in earlier:
                    tries[("earlier", key)] = 0
                    ask_earlier(run, small, cfg, view, reply, key, retry=True, reason="wording_changed",
                                first_writing=True)
            elif kind == "slot":
                # the new wording's revision is a retry of that revision: asked only while it has a retry left
                if tries[("revision", key)] < limit:
                    tries[("revision", key)] += 1
                    ask_revision(run, small, cfg, view, reply, key, retry=True, reason="wording_changed")
                else:
                    _article_body(view, reply, key)["wordings"][key]["revision"] = ""
                    run.failures["revision_no_retry_left"] += 1
                if key in earlier:
                    # v2: the earlier version is written again from the new wording's start, as the revision is
                    if tries[("earlier", key)] < limit:
                        tries[("earlier", key)] += 1
                        ask_earlier(run, small, cfg, view, reply, key, retry=True, reason="wording_changed")
                    else:
                        _article_body(view, reply, key)["wordings"][key]["earlier_text"] = ""
                        run.failures["earlier_no_retry_left"] += 1
            if kind != "statement":
                for slot in _refresh_statements(run, small, cfg, view, reply, before) or ():
                    if own:
                        tries[("statement", slot)] = 0   # a refresh is a new first writing: one retry may follow it
        if own:
            _rewritten_pass(run, small, cfg, view, reply, card, tries, limit, rewritten)
            _statement_pass(run, small, cfg, view, reply, card, tries, limit)
    record = {"mode": "small_calls", "calls": sum(run.calls.values()), "calls_by_kind": dict(sorted(run.calls.items())),
              "retries": sum(run.retries.values()), "retries_by_kind": dict(sorted(run.retries.items())),
              "retries_per_field_limit": limit, "largest_prompt_chars": run.largest,
              "largest_prompt_tokens_estimate": run.largest // 4, "failed_fields": dict(sorted(run.failures.items())),
              "parse_loss": run.losses,
              "call_log": run.log}
    if own:
        record["refresh_calls"] = run.refreshes
    return reply, record
