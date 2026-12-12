#!/usr/bin/env python3
"""Guideline learning for the Tier 0 writer (D-1497, amended by D-1533). One round, no search. No step here starts a pod
or reads a held-out page's key; `collect` and `prune` read the development key and so run on the laptop only.

    py -3.12 -X utf8 tools/tier0_guidelines.py collect --dev DEV.json --replies form3_replies.jsonl [--training ROWS.json] --out IN.json
    py -3.12 -X utf8 tools/tier0_guidelines.py prompt  --kind rules --input IN.json --out PROMPTS.json [--from WORK]
    py -3.12 -X utf8 tools/tier0_guidelines.py accept  --input IN.json --prompts PROMPTS.json --replies RULE_REPLIES.jsonl --dev DEV.json --out ACCEPTED.json
    py -3.12 -X utf8 tools/tier0_guidelines.py prompt  --kind prune --rules ACCEPTED.json --dev DEV.json --out PRUNE_PROMPTS.json [--from WORK]
    py -3.12 -X utf8 tools/tier0_guidelines.py prune   --rules ACCEPTED.json --dev DEV.json --replies PRUNE_REPLIES.jsonl --out PRUNED.json
    py -3.12 -X utf8 tools/tier0_guidelines.py freeze  --rules PRUNED.json --out RULES.json
    py -3.12 -X utf8 tools/tier0_guidelines.py operator --rules config/tier0_operator_rules.json --dev DEV.json --out RULES.json
    py -3.12 -X utf8 tools/tier0_guidelines.py prompt  --kind form5 --rules RULES.json --dev DEV.json --halves choose report [--sha SHA] --out F5_PROMPTS.json [--from WORK]

Which RunPod job runs what (the lead launches; nothing here does):
  1. rule writer: the reason job (tools/runpod_jobs/rp_reason.py pack and pick, pod_reason.py on the pod: Mistral-Small-24B
     pinned by config/output_quality_ogl.json reason, greedy, 96 new tokens). Make its work folder with
     `prompt --kind rules --from WORK --out T`; its replies.jsonl goes to `accept`. One prompt per category, one rule each.
  2. pruning: the writer job (tools/runpod_jobs/rp_tier0.py pack and pick, base Qwen writer, no adapter): `prompt --kind prune
     --from WORK --out T` holds every choose-half document with all rules and with each rule left out; its replies go to `prune`.
  3. form 5 measurement: the same writer job on `prompt --kind form5 --halves choose report` from the frozen file; form 3's
     replies already exist (tier0-dev-v2-form4-1, its @form3 rows), scored as score_v2_form4.py scores them.
Each run costs money and waits for the operator's yes (D-1442).

`operator` (D-1535) freezes a plain JSON list of rules the operator wrote, [{"category": ..., "text": ...}], each naming one
category of the config, the way `freeze` does and with the same hash file: the same overlap, number and name refusals
against every development, version 1 and held-out page, the same word limit, at most operator_max_rules (10) rules, no
support count (they are not learned), each rule marked provenance "operator". Any refused rule refuses the whole file.
An optional prompt line (the config's form5.candidate_lines, switch form5_full_sentence_line in
config/output_quality_form.json, off as shipped) stands apart from every rules file and its hash. A second one (D-1537), "change nothing unless it is clearly wrong", is the first
line of the block, switch form5_change_nothing_line, off as shipped, apart from every rules file and its hash as well.

Form 3 is the base and stays frozen; form 5 is form 3 with the frozen rules written ahead of the document, the rules
file's SHA-256 on its own line. Every word that names a kind of mistake is config/tier0_guidelines.json's. The judges
and the checker are never shown the rules (refuse_rules), and the writer's template is switched on only by
config/output_quality_form.json (off as shipped).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "runpod_jobs")]
import output_quality_set as oqs  # noqa: E402
import tier0_dev_set as dev_set  # noqa: E402

CONFIG = ROOT / "config" / "tier0_guidelines.json"
FORM_CONFIG = ROOT / "config" / "output_quality_form.json"
OPERATOR_FILE = ROOT / "config" / "tier0_operator_rules.json"
INPUT_SCHEMA = "tier0-guidelines-input-v1"
ACCEPTED_SCHEMA = "tier0-guidelines-accepted-v1"
PRUNED_SCHEMA = "tier0-guidelines-pruned-v1"
RULES_SCHEMA = "tier0-guidelines-rules-v1"
PROMPTS_SCHEMA = "output-quality-prompts-v1"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def config(path=None):
    return json.loads(Path(path or CONFIG).read_text(encoding="utf-8"))


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_text(text):
    return sha_bytes(text.encode("utf-8"))


def dump(value):
    return json.dumps(value, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def write_new(path, text):
    path = Path(path)
    need(not path.exists(), "the output file exists: %s" % path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def with_sha(value):
    """The value with its own `sha256`: the hash of its canonical text taken without that key."""
    body = {k: v for k, v in value.items() if k != "sha256"}
    return dict(body, sha256=sha_text(dump(body)))


def category_of(cfg, kind):
    for c in cfg["categories"]:
        if kind in c["kinds"]:
            return c["id"]
    raise Refused("a fault kind no category of the config names: %r" % (kind,))


def words_of(text):
    return re.findall(r"\w+", text.casefold())


# ---- collect -------------------------------------------------------------------------------------------------

def refuse_initial(cfg, ident):
    need(str(ident).strip() != "", "refused: an empty id (no row of the training side may go without its id)")
    need(str(ident)[:1].casefold() not in {x.casefold() for x in cfg["refused_id_initials"]},
         "refused: %r begins with a letter that marks a test page (never read as a training row)" % (ident,))


def read_rows(path):
    text = Path(path).read_text(encoding="utf-8")
    try:
        value = json.loads(text)
        return value if isinstance(value, list) else value["rows"]
    except json.JSONDecodeError:
        return [json.loads(x) for x in text.splitlines() if x.strip()]


def read_replies(path):
    rows = {}
    for r in read_rows(path):
        need(r["id"] not in rows, "reply id twice: %s" % r["id"])
        rows[r["id"]] = r
    return rows


def clip(text, n):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n].rstrip() + " ..."


def excerpt_of(cfg, doc, faults):
    n, shown = cfg["excerpt_chars"], doc["text"]
    if not faults:
        return clip(shown, n)
    s, e = faults[0]["start"], faults[0]["end"]
    return clip(shown[max(0, s - n // 2):e + n // 2], n)


def collect(dev, replies, training=(), cfg=None, half="choose", form="form3"):
    """The rule writer's input: form 3's wrong replies on the choose half, plus the allowed training rows."""
    cfg = cfg or config()
    for r in training:
        refuse_initial(cfg, r.get("id", ""))
    items, counts, n = [], {"documents": 0, "wrong": 0, "no_reply_row": 0}, 0
    for d in dev["documents"]:
        if d["part"] != half:
            continue
        counts["documents"] += 1
        row = replies.get("%s@%s" % (d["id"], form))
        need(row is not None, "no %s reply for %s" % (form, d["id"]))
        ok = bool(row.get("ok")) and isinstance(row.get("text"), str)
        if not ok:
            counts["no_reply_row"] += 1
            continue
        doc, faults = dev_set.key_of(d)
        if oqs.score_reply(doc, row["text"], faults)[0]["right"]:
            continue
        n += 1
        kind = d["fault"]["kind"] if d["fault"] else "clean"
        items.append({"label": "%s%d" % (cfg["labels"]["wrong"], n), "id": d["id"], "source": "development", "kind": kind,
                      "category": category_of(cfg, kind), "excerpt": excerpt_of(cfg, doc, faults),
                      "old": d["fault"]["old"] if d["fault"] else None, "new": d["fault"]["new"] if d["fault"] else None,
                      "reply": clip(row["text"], cfg["reply_chars"])})
        counts["wrong"] += 1
    for m, r in enumerate(training, 1):
        items.append({"label": "%s%d" % (cfg["labels"]["example"], m), "id": r["id"], "source": "training", "kind": r["kind"],
                      "category": category_of(cfg, r["kind"]), "excerpt": clip(r["shown"], cfg["excerpt_chars"]),
                      "old": r.get("old"), "new": r.get("new"), "reply": None})
    counts["training_rows"] = len(training)
    return with_sha({"schema": INPUT_SCHEMA, "decision": "D-1533", "base_form": cfg["base_form"],
                     "dev_sha256": dev.get("sha256"), "half": half, "counts": counts, "items": items})


# ---- the rule writer's prompts -------------------------------------------------------------------------------

def case_text(cfg, it):
    kind = "case_example" if it["source"] == "training" else ("case_fault" if it["old"] is not None else "case_clean")
    return cfg[kind].format(label=it["label"], excerpt=it["excerpt"], old=it["old"], new=it["new"], reply=it["reply"])


def rule_prompts(inp, cfg=None):
    """({prompt id: prompt row}, [categories left out, with the reason]). One prompt per category with enough wrong replies."""
    cfg, rows, left = cfg or config(), [], []
    for c in cfg["categories"]:
        wrong = [i for i in inp["items"] if i["category"] == c["id"] and i["source"] == "development"][:cfg["cases_per_prompt_most"]]
        if len(wrong) < cfg["min_support"]:
            left.append({"category": c["id"], "why": "%d wrong replies, fewer than %d" % (len(wrong), cfg["min_support"])})
            continue
        shown = [i for i in inp["items"] if i["category"] == c["id"] and i["source"] == "training"][:cfg["examples_per_prompt_most"]]
        user = cfg["writer_prompt"].format(label=c["label"], category=c["id"], max_words=cfg["max_words"], min_support=cfg["min_support"],
                                           cases="\n".join(case_text(cfg, i) for i in [*wrong, *shown]))
        rows.append({"id": "rule-" + c["id"], "split": "development", "user": user, "user_sha256": sha_text(user),
                     "max_new_tokens": None})
    return rows, left


def rules_prompts_value(inp, cfg=None, ogl_cfg=None):
    import output_quality_ogl as ogl
    cfg, ogl_cfg = cfg or config(), ogl_cfg or ogl.config()
    rows, left = rule_prompts(inp, cfg)
    for r in rows:
        r["max_new_tokens"] = ogl_cfg["reason"]["decoding"]["max_new_tokens"]
    model = ogl.reason_model(ogl_cfg)
    return {"schema": ogl.PROMPTS_SCHEMA, "batch_sha256": inp["sha256"], "model": {k: model[k] for k in ("model_id", "revision", "license")},
            "decoding": ogl_cfg["reason"]["decoding"], "prompts": rows, "asked_by": 1, "left_out": left}


# ---- accept ---------------------------------------------------------------------------------------------------

def field(pattern, text):
    m = re.search(pattern, text, re.M | re.I)
    return m.group(1).strip().strip('"\'`*“”') if m else None


def page_index(texts, run):
    """(the set of `run`-word runs, the set of words, the set of names) over every page text. A name is a word the
    pages write only ever with a capital, a sentence start included, and never in lower case."""
    runs, vocab, upper, lower = set(), set(), set(), set()
    for t in texts:
        w = words_of(t)
        vocab.update(w)
        runs.update(tuple(w[i:i + run]) for i in range(len(w) - run + 1))
        for x in re.findall(r"\w+", t):
            if len(x) >= 2 and x[0].isupper():
                upper.add(x.casefold())
            elif x[0].islower():
                lower.add(x.casefold())
    return runs, vocab, upper - lower


def problems_of(cfg, text, index):
    """Why a rule text is refused, as a list (empty: it stands)."""
    runs, vocab, names = index
    why, w = [], words_of(text)
    if not text.strip():
        return ["no rule text"]
    if len(text.split()) > cfg["max_words"]:
        why.append("over %d words (%d)" % (cfg["max_words"], len(text.split())))
    if re.search(r"[{}]", text):
        why.append("a brace in the rule")
    if any(tuple(w[i:i + cfg["overlap_run"]]) in runs for i in range(len(w) - cfg["overlap_run"] + 1)):
        why.append("shares %d or more consecutive words with a page" % cfg["overlap_run"])
    if [x for x in w if any(c.isdigit() for c in x) and x in vocab]:
        why.append("carries a number from a page")
    allowed = {x.casefold() for x in cfg["name_allowlist"]}
    if (set(w) & names) - allowed:
        why.append("carries a name from a page")
    return why


def v1_documents(cfg, path=None):
    """The documents of development set v1, whole: the repository's output folder, else the main checkout's."""
    from loop import shared_paths
    where = [Path(path)] if path else [ROOT / cfg["dev_v1"]]
    if not path:
        try:
            where.append(Path(shared_paths.main_checkout()) / cfg["dev_v1"])
        except Exception:  # noqa: BLE001 - no main checkout found: only the first place is tried
            pass
    for w in where:
        if w.is_file():
            value = json.loads(w.read_text(encoding="utf-8"))
            docs = value["documents"] if isinstance(value, dict) else value
            need(docs, "development set v1 holds no documents")
            return docs
    raise Refused("development set v1 cannot be read (%s), so no rule can be checked against it" % cfg["dev_v1"])


def page_texts(dev, inp, held_out=None, v1=None, cfg=None):
    """Every page a rule may not copy: development set v2 and v1 whole (as shown and as written), the held-out pages
    (both batches), and the excerpts of the input. Held-out or v1 pages that cannot be read stop the run: no rule is
    accepted unchecked."""
    cfg = cfg or config()
    if held_out is None:
        try:
            held_out = [d["text"] for d in oqs.documents("held_out")]
        except Exception as exc:  # noqa: BLE001
            raise Refused("the held-out pages cannot be read, so no rule can be checked against them: %s" % exc)
    need(held_out, "no held-out pages to check against")
    v1 = v1_documents(cfg) if v1 is None else (v1["documents"] if isinstance(v1, dict) else v1)
    texts = [x for d in (*dev["documents"], *v1) for x in (d["text"], d.get("shown", d["text"]))]
    return texts + list(held_out) + [i["excerpt"] for i in inp["items"]]


def read_reply(r):
    """(text, category, rule, support) of one reply, read as `accept` reads it before any refusal: the three labelled
    lines by `field`; a line not there is None (support: ""). No policy: overlap, names, support and the category's
    place on the config list are `accept`'s."""
    text = r.get("text") if isinstance(r.get("text"), str) else ""
    return (text, field(r"^\s*CATEGORY\s*:\s*(.+?)\s*$", text), field(r"^\s*RULE\s*:\s*(.+?)\s*$", text),
            field(r"^\s*SUPPORT\s*:\s*(.+?)\s*$", text) or "")


def readable(r):
    """True when the reply has text and both its CATEGORY and its RULE line (what the smoke gate's rules form counts)."""
    text, cat, rule, _said = read_reply(r)
    return bool(text.strip()) and cat is not None and rule is not None


def accept(inp, prompts, replies, texts, cfg=None):
    """The accepted rules and every refusal with its reasons."""
    cfg = cfg or config()
    index, order = page_index(texts, cfg["overlap_run"]), [c["id"] for c in cfg["categories"]]
    asked = {p["id"]: p for p in prompts["prompts"]}
    wrong = {i["label"]: i for i in inp["items"] if i["source"] == "development"}
    good, refused = [], []
    for pid, r in replies.items():
        p = asked.get(pid)
        if p is None:
            refused.append({"prompt": pid, "category": None, "text": None, "reasons": ["a reply to no prompt of this run"]})
            continue
        want = pid[len("rule-"):]
        (text, cat, rule, said), why = read_reply(r), []
        if not r.get("ok") or not text.strip():
            why.append("no reply text")
        if r.get("user_sha256") != p["user_sha256"]:
            why.append("the reply is not to this prompt")
        if r.get("length_reached_allowance"):
            why.append("the reply was cut at its allowance")
        if cat not in order:
            why.append("the category %r is not on the config list" % cat)
        elif cat != want:
            why.append("the category %r is not the one asked (%s)" % (cat, want))
        if rule is None:
            why.append("no RULE line")
        support = sorted({x.upper() for x in re.findall(r"\b[A-Za-z]\d+\b", said)} & {l for l, i in wrong.items() if i["category"] == want},
                         key=lambda x: int(x[1:]))
        if len(support) < cfg["min_support"]:
            why.append("supported by %d wrong replies, fewer than %d" % (len(support), cfg["min_support"]))
        if rule is not None:
            why += problems_of(cfg, rule, index)
        if why:
            refused.append({"prompt": pid, "category": cat, "text": rule, "reasons": why})
        else:
            good.append({"category": cat, "text": rule, "support": support, "support_ids": [wrong[x]["id"] for x in support]})
    good.sort(key=lambda g: (-len(g["support"]), order.index(g["category"])))
    for g in good[cfg["max_rules"]:]:
        refused.append({"prompt": "rule-" + g["category"], "category": g["category"], "text": g["text"],
                        "reasons": ["over the limit of %d rules" % cfg["max_rules"]]})
    good = good[:cfg["max_rules"]]
    rules = [dict(g, id="R%d" % n) for n, g in enumerate(good, 1)]
    return with_sha({"schema": ACCEPTED_SCHEMA, "decision": "D-1533", "input_sha256": inp["sha256"], "rules": rules, "refused": refused,
                     "enough": len(rules) >= cfg["min_rules_to_freeze"]})


# ---- operator rules (D-1535) -----------------------------------------------------------------------------------

def read_operator_rules(path=None):
    """The operator's own rules as written, [{"category", "text"}]: config/tier0_operator_rules.json unless a path is given."""
    return json.loads(Path(path or OPERATOR_FILE).read_text(encoding="utf-8"))


def operator(items, texts, cfg=None):
    """The operator's own rules as a rules document ready for `freeze`: [{"category", "text"}] in his order, none learned.
    Refused as a whole when there are none or more than operator_max_rules, when a rule is not an object of exactly those two
    keys, names a category the config lacks, or fails problems_of (word limit, a page's words, number or name). No support
    count is asked for."""
    cfg = cfg or config()
    need(isinstance(items, list) and items, "the operator's rules are a JSON list with at least one rule")
    need(len(items) <= cfg["operator_max_rules"], "%d rules, more than the %d allowed" % (len(items), cfg["operator_max_rules"]))
    index, ids, refused = page_index(texts, cfg["overlap_run"]), {c["id"] for c in cfg["categories"]}, []
    for n, it in enumerate(items, 1):
        if not (isinstance(it, dict) and set(it) == {"category", "text"} and isinstance(it["text"], str)):
            refused.append("rule %d: not an object with a category and a text" % n)
        elif it["category"] not in ids:
            refused.append("rule %d: the category %r is not on the config list" % (n, it["category"]))
        else:
            refused += ["rule %d: %s" % (n, why) for why in problems_of(cfg, it["text"], index)]
    need(not refused, "refused: " + "; ".join(refused))
    rules = [{"id": "R%d" % n, "category": it["category"], "text": it["text"], "provenance": cfg["operator_provenance"]}
             for n, it in enumerate(items, 1)]
    return {"schema": ACCEPTED_SCHEMA, "decision": "D-1535", "provenance": cfg["operator_provenance"], "rules": rules}


# ---- form 5, the frozen rules and who may see them -----------------------------------------------------------

def rules_bytes(rules, cfg=None, base=None):
    """The rules file's bytes: one text for one set, so its hash names the set."""
    cfg = cfg or config()
    base = base or oqs.form(cfg["base_form"])
    value = {"schema": RULES_SCHEMA, "decision": "D-1533", "base_form": cfg["base_form"],
             "base_form_sha256": sha_text(json.dumps(base, sort_keys=True)),
             "rules": [{k: r[k] for k in ("id", "category", "text", "provenance") if k in r} for r in rules]}
    return dump(value).encode("utf-8")


def read_rules(path, expect_sha, cfg=None):
    """The rules of a file whose bytes hash to `expect_sha`; anything else is refused."""
    cfg = cfg or config()
    need(isinstance(expect_sha, str) and HEX64.match(expect_sha), "no SHA-256 for the rules file")
    data = Path(path).read_bytes()
    need(sha_bytes(data) == expect_sha, "the rules file is not the one its hash names")
    value = json.loads(data.decode("utf-8"))
    need(value.get("schema") == RULES_SCHEMA, "not a rules file")
    need(value.get("base_form_sha256") == sha_text(json.dumps(oqs.form(cfg["base_form"]), sort_keys=True)),
         "the rules were frozen against another form 3 than the current one")
    rules = value["rules"]
    by_operator = bool(rules) and all(r.get("provenance") == cfg["operator_provenance"] for r in rules)
    limit = cfg["operator_max_rules"] if by_operator else cfg["max_rules"]
    need(len(rules) <= limit, "more than %d rules" % limit)
    ids = {c["id"] for c in cfg["categories"]}
    for r in rules:
        need(r["category"] in ids and len(r["text"].split()) <= cfg["max_words"], "a rule outside the limits: %s" % r.get("id"))
    return rules


def form5(rules, rules_sha, cfg=None, base=None, role="writer", line=None, first=None):
    """Form 3 with the rules ahead of the document and the rules file's SHA-256 on its own line. `line`: the optional
    candidate prompt line (full_sentence_line), put after the hash line and outside every rules file. `first` (D-1537): the
    other candidate line (change_nothing_line), the first line of the block, ahead of the heading, outside every rules file."""
    cfg = cfg or config()
    need(role not in cfg["form5"]["roles_never"] and role == "writer", "form 5 is the writer's: the %s never sees the rules" % role)
    need(isinstance(rules_sha, str) and HEX64.match(rules_sha), "a form 5 prompt carries the rules file's SHA-256")
    need(rules, "no rules")
    base, f = base or oqs.form(cfg["base_form"]), cfg["form5"]
    need(base["template"].count(f["anchor"]) == 1, "form 3's template does not hold its document anchor once")
    block = ((first + "\n") if first else "") + "\n".join([f["heading"], *("%d. %s" % (n, r["text"]) for n, r in enumerate(rules, 1)), "%s %s" % (f["hash_label"], rules_sha)]) + ("\n" + line if line else "") + "\n\n"
    return dict(base, form=5, in_use=False, base_form=cfg["base_form"], rules_sha256=rules_sha, full_sentence_line=bool(line), change_nothing_line=bool(first),
                template=base["template"].replace(f["anchor"], block + f["anchor"]))


def refuse_rules(prompt, role, cfg=None, form_config=None):
    """The judges' and the checker's prompts never hold the rules: refused when a prompt carries form 5's rule block, its
    hash line, or the text of a rule of the frozen file the config names."""
    cfg = cfg or config()
    f, seen = cfg["form5"], []
    if f["heading"] in prompt or f["hash_label"] in prompt:
        seen.append("the rule block")
    if any(x in prompt for x in cfg["form5"]["candidate_lines"].values()):
        seen.append("the candidate line")
    pinned = switch(form_config)[1]
    if pinned and pinned in prompt:
        seen.append("the rules file's hash")
    try:
        value = form_value(form_config)
        if value and any(r["text"] in prompt for r in value[0]):
            seen.append("a frozen rule")
    except Refused:
        pass
    need(not seen, "refused: the %s's prompt carries %s" % (role, ", ".join(seen)))
    return prompt


def switch(path=None):
    """(on?, rules file, its SHA-256) from config/output_quality_form.json; off unless it says "on"."""
    v = json.loads(Path(path or FORM_CONFIG).read_text(encoding="utf-8"))
    state = v.get("form5", "off")
    need(state in ("off", "on"), "form5 is off or on, not %r" % (state,))
    return state == "on", v.get("form5_rules_sha256"), v.get("form5_rules")


def full_sentence_line(path=None, cfg=None):
    """The candidate line "always give the full corrected sentence" while config/output_quality_form.json
    `form5_full_sentence_line` says "on"; None while it says "off" (as shipped, or absent); any other value is refused."""
    cfg = cfg or config()
    state = json.loads(Path(path or FORM_CONFIG).read_text(encoding="utf-8")).get("form5_full_sentence_line", "off")
    need(state in ("off", "on"), "form5_full_sentence_line is off or on, not %r" % (state,))
    return cfg["form5"]["candidate_lines"]["full_sentence"] if state == "on" else None


def change_nothing_line(path=None, cfg=None):
    """The candidate first line "change nothing unless it is clearly wrong" (D-1537) while config/output_quality_form.json
    `form5_change_nothing_line` says "on"; None while it says "off" (as shipped, or absent); any other value is refused."""
    cfg = cfg or config()
    state = json.loads(Path(path or FORM_CONFIG).read_text(encoding="utf-8")).get("form5_change_nothing_line", "off")
    need(state in ("off", "on"), "form5_change_nothing_line is off or on, not %r" % (state,))
    return cfg["form5"]["candidate_lines"]["change_nothing"] if state == "on" else None


def form_value(path=None):
    """(rules, sha) of the configured frozen file, or None while the switch is off."""
    on, sha, rules = switch(path)
    if not on:
        return None
    need(rules, "form5 is on and names no rules file")
    return read_rules(ROOT / rules, sha), sha


def active(path=None):
    """Form 5 for the writer's template, or None while the config says off (as shipped)."""
    got = form_value(path)
    return None if got is None else form5(got[0], got[1], line=full_sentence_line(path), first=change_nothing_line(path))


# ---- prune ---------------------------------------------------------------------------------------------------

def writer_rows(dev, variants, halves, cfg=None, base=None, line=None, first=None):
    """Writer prompts: every document of the halves, in each variant {name: rules}; ids <doc>@<name>. `line`: the optional
    candidate line (never in the pruning prompts)."""
    cfg, rows = cfg or config(), []
    base = base or oqs.form(cfg["base_form"])
    for name, rules in variants.items():
        sha = sha_bytes(rules_bytes(rules, cfg, base))
        f = form5(rules, sha, cfg, base, line=line, first=first)
        for d in dev["documents"]:
            if d["part"] in halves:
                user = oqs.prompt_of(f, d["shown"])
                rows.append({"id": "%s@%s" % (d["id"], name), "split": "development", "user": user, "user_sha256": sha_text(user),
                             "max_new_tokens": f["max_new_tokens"], "rules_sha256": sha,
                             "full_sentence_line": bool(line), "change_nothing_line": bool(first)})
    return rows


def prune_rows(dev, rules, cfg=None):
    """The pruning prompts: the choose half only, all rules and each rule left out."""
    return writer_rows(dev, prune_variants(rules), ["choose"], cfg)


def form5_rows(rules_path, dev, halves, sha=None, cfg=None):
    """The form 5 prompts of a frozen file: its SHA-256 from `sha` or from the .sha256 file freeze wrote beside it, never
    taken from the file itself; the file must hash to it and have been frozen against the current form 3."""
    cfg, rules_path = cfg or config(), Path(rules_path)
    if sha is None:
        side = rules_path.with_name(rules_path.name + ".sha256")
        need(side.is_file(), "no SHA-256: give --sha or keep the .sha256 file freeze wrote beside the rules")
        sha = side.read_text(encoding="utf-8").split()[0]
    rules = read_rules(rules_path, sha, cfg)
    return writer_rows(dev, {"form5": rules}, halves, cfg, line=full_sentence_line(cfg=cfg), first=change_nothing_line(cfg=cfg))


def prune_variants(rules):
    return dict({"all": rules}, **{"minus_" + r["id"]: [x for x in rules if x["id"] != r["id"]] for r in rules if len(rules) > 1})


def prune(accepted, dev, replies, half="choose"):
    """One pass: a rule whose removal does not lower the choose half's right is dropped."""
    rules = accepted["rules"]
    docs = [d for d in dev["documents"] if d["part"] == half]
    keyed = {d["id"]: dev_set.key_of(d) for d in docs}

    def right(name):
        total = 0
        for d in docs:
            row = replies.get("%s@%s" % (d["id"], name))
            need(row is not None, "no reply for %s@%s" % (d["id"], name))
            ok = bool(row.get("ok")) and isinstance(row.get("text"), str)
            doc, faults = keyed[d["id"]]
            total += int(bool(oqs.score_reply(doc, row["text"] if ok else "", faults)[0]["right"]))
        return total

    base, kept, dropped = right("all"), [], []
    for r in rules:
        without = right("minus_" + r["id"]) if len(rules) > 1 else 0
        (kept if without < base else dropped).append(dict(r, right_without=without))
    return with_sha({"schema": PRUNED_SCHEMA, "decision": "D-1533", "accepted_sha256": accepted["sha256"], "half": half,
                     "right_with_all": base, "documents": len(docs), "rules": kept, "dropped": dropped})


def freeze(rules_doc, out, cfg=None):
    """Write the rules file and its SHA-256 beside it; refuse below the least number of rules."""
    cfg = cfg or config()
    rules = rules_doc["rules"]
    need(len(rules) >= cfg["min_rules_to_freeze"], "%d rules, fewer than %d: stop, not shown" % (len(rules), cfg["min_rules_to_freeze"]))
    data = rules_bytes(rules, cfg)
    out = Path(out)
    need(not out.exists(), "the output file exists: %s" % out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    sha = sha_bytes(data)
    out.with_name(out.name + ".sha256").write_text("%s  %s\n" % (sha, out.name), encoding="utf-8", newline="\n")
    return sha


# ---- the command line ----------------------------------------------------------------------------------------

def prompts_file(rows, extra):
    return dict({"schema": PROMPTS_SCHEMA, "prompts": rows}, **extra)


def emit(value, out, source):
    """To a file, or (with --from) into a work folder the way rp_tier0.prepare makes one for the pod."""
    if source:
        import rp_tier0
        return "%d prompts written to %s" % (rp_tier0.prepare(source, out, value), Path(out).as_posix())
    write_new(out, json.dumps(value, indent=1, ensure_ascii=False) + "\n")
    return "%d prompts written to %s" % (len(value["prompts"]), Path(out).as_posix())


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--dev", required=True)
    c.add_argument("--replies", required=True)
    c.add_argument("--training", action="append", default=[])
    c.add_argument("--out", required=True)
    p = sub.add_parser("prompt")
    p.add_argument("--kind", choices=("rules", "prune", "form5"), required=True)
    p.add_argument("--input")
    p.add_argument("--rules")
    p.add_argument("--dev")
    p.add_argument("--halves", nargs="+", default=["choose"])
    p.add_argument("--sha", help="the rules file's SHA-256 (form5 kind); else the .sha256 file beside it")
    p.add_argument("--from", dest="source")
    p.add_argument("--out", required=True)
    a = sub.add_parser("accept")
    for n in ("--input", "--prompts", "--replies", "--dev", "--out"):
        a.add_argument(n, required=True)
    r = sub.add_parser("prune")
    for n in ("--rules", "--dev", "--replies", "--out"):
        r.add_argument(n, required=True)
    op = sub.add_parser("operator")
    op.add_argument("--rules", default=str(OPERATOR_FILE), help="default: config/tier0_operator_rules.json")
    for n in ("--dev", "--out"):
        op.add_argument(n, required=True)
    f = sub.add_parser("freeze")
    for n in ("--rules", "--out"):
        f.add_argument(n, required=True)
    o = ap.parse_args(argv)
    try:
        if o.what == "collect":
            training = [r for path in o.training for r in read_rows(path)]
            value = collect(load(o.dev), read_replies(o.replies), training)
            write_new(o.out, dump(value))
            print("%d wrong replies on the %s half of %d documents, %d training rows; sha256 %s" % (
                value["counts"]["wrong"], value["half"], value["counts"]["documents"], value["counts"]["training_rows"], value["sha256"]))
        elif o.what == "prompt":
            if o.kind == "rules":
                print(emit(rules_prompts_value(load(o.input)), o.out, o.source))
            else:
                dev = load(o.dev)
                if o.kind == "prune":
                    rows = prune_rows(dev, load(o.rules)["rules"])
                else:
                    rows = form5_rows(o.rules, dev, o.halves, o.sha)
                print(emit(prompts_file(rows, {"decision": "D-1533", "dev_sha256": dev.get("sha256"), "kind": o.kind}), o.out, o.source))
        elif o.what == "accept":
            dev, inp = load(o.dev), load(o.input)
            value = accept(inp, load(o.prompts), read_replies(o.replies), page_texts(dev, inp))
            write_new(o.out, dump(value))
            print("%d rules accepted, %d refused (each with its reasons in %s)%s" % (
                len(value["rules"]), len(value["refused"]), Path(o.out).as_posix(), "" if value["enough"] else "; fewer than the least number of rules: stop"))
        elif o.what == "prune":
            value = prune(load(o.rules), load(o.dev), read_replies(o.replies))
            write_new(o.out, dump(value))
            print("%d rules kept, %d dropped; right with all %d of %d" % (len(value["rules"]), len(value["dropped"]), value["right_with_all"], value["documents"]))
        elif o.what == "operator":
            value = operator(read_operator_rules(o.rules), page_texts(load(o.dev), {"items": []}))
            sha = freeze(value, o.out)
            print("%d operator rules frozen: %s sha256 %s (set form5 on, form5_rules and form5_rules_sha256 in config/output_quality_form.json to use it)" % (
                len(value["rules"]), Path(o.out).as_posix(), sha))
        else:
            sha = freeze(load(o.rules), o.out)
            print("frozen: %s sha256 %s (set form5 on, form5_rules and form5_rules_sha256 in config/output_quality_form.json to use it)" % (Path(o.out).as_posix(), sha))
    except (Refused, ValueError, SystemExit) as exc:
        print("refused: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
