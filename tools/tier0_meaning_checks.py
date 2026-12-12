#!/usr/bin/env python3
"""Executed proofs of the Tier 0 meaning controls (D-1537): the negation flag, the meaning check and its job, the severity
report, the operator rules and the first prompt line. Invented documents and replies, no network, no RunPod call, no model, no key.

    py -3.12 -X utf8 tools/tier0_meaning_checks.py

Every check passes as built and fails with its one rule taken out of the source (a piece no longer there stops the run).
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs"), str(HERE / "runpod"), str(HERE / "loop")]
from output_quality_checks import fresh  # noqa: E402

Q, QS, MN, SV, G = "output_quality", "output_quality_set", "tier0_meaning", "tier0_severity", "tier0_guidelines"
MA, PM, JU = "meaning_ask", "pod_meaning", "output_quality_jury"
DOC = "The office reported that the count went down from nine to four last week. The fee is not due in May. Staff do not pay."
NEG = 'CHANGE: "is not due" -> "is due"\nREASON: The fee is due in May.\nANSWER: edit'
TWO = ('CHANGE: "went down" -> "went up"\nREASON: The count rose.\nCHANGE: "Staff do not pay" -> "Staff pay"\n'
       'REASON: Staff pay.\nANSWER: edit')


def fresh_at(path, old=None, new=None):
    """fresh() for a module outside tools/ and tools/runpod_jobs/."""
    path = Path(path)
    spec = importlib.util.spec_from_file_location(path.stem + "_fixture", path)
    m = importlib.util.module_from_spec(spec)
    text = path.read_text(encoding="utf-8")
    if old is not None:
        if text.count(old) != 1:
            raise SystemExit("a removal no longer matches the source (%d): %s" % (text.count(old), old))
        text = text.replace(old, new)
    exec(compile(text, str(path), "exec"), m.__dict__)
    return m


# ---- the negation flag --------------------------------------------------------------------------------------------

def check_neg_count(m):
    """A different number of negation words is a change; the same number (do not, don't) is none."""
    return (m.negation_changed("Staff do not pay", "Staff pay") and m.negation_changed("pay", "never pay")
            and not m.negation_changed("do not pay", "don't pay") and not m.negation_changed("pay in May", "pay in June"))


def check_neg_suffix(m):
    """A word ending in a declared suffix is a negation word."""
    return m.negation_changed("They can't pay", "They can pay") and not m.negation_changed("They can't pay", "They won't pay")


def check_neg_config(m):
    """The words are the config's: a file naming another word changes what is flagged, no word is typed in code."""
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "m.json"
        f.write_text(json.dumps({"negation": {"words": ["zzz"], "suffixes": []}}), encoding="utf-8")
        lists = m.negation_words(f)
        return (m.negation_changed("a", "zzz a", lists) and not m.negation_changed("do", "do not", lists)
                and m.negation_changed("do", "do not"))


def check_neg_flag(m):
    """Under the reply rules switch the reader names the change that moved a negation; off, it names none."""
    on, _ = m.from_reply("x", DOC, NEG, markdown=False, rules=True)
    off, _ = m.from_reply("x", DOC, NEG, markdown=False, rules=False)
    plain, _ = m.from_reply("x", DOC, 'CHANGE: "nine" -> "ten"\nREASON: The figure is ten.\nANSWER: edit', markdown=False, rules=True)
    return (on["reply_rules"]["negation_changed"] == ["c1"] and off["reply_rules"]["negation_changed"] == []
            and plain["reply_rules"]["negation_changed"] == [])


def check_neg_counted(m):
    """The report counts the flagged changes per run, with the replies that hold one."""
    doc = {"id": "x", "text": DOC}
    a, _ = m.score_reply(doc, NEG, [], rules=True)
    b, _ = m.score_reply(doc, TWO, [], rules=True)
    c, _ = m.score_reply(doc, "ANSWER: no change", [], rules=True)
    got = m.reply_rule_counts({"a": a, "b": b, "c": c})
    return got["negation_changed"] == 2 and got["negation_changed_ids"] == ["a", "b"] and "negation_changed 2" in m.reply_rule_line(got)


# ---- the decision and the filter ----------------------------------------------------------------------------------

CFG = json.loads((ROOT / "config" / "tier0_meaning.json").read_text(encoding="utf-8"))["checker"]


def probs(**given):
    p = {a: 0.0 for a in CFG["answers"]}
    p.update(given)
    return p


def check_decide(m):
    """ok at or above the threshold; below it the likeliest of the other four."""
    a, _ = m.decide(probs(ok=0.8, adds_or_removes_negation=0.1, contradicts_document=0.05))
    b, _ = m.decide(probs(ok=0.3, adds_or_removes_negation=0.1, reverses_direction_or_quantity=0.5))
    return a == "ok" and b == "reverses_direction_or_quantity" and m.rejected(b) and not m.rejected(a)


def check_decide_mass(m):
    """With under min_mass on the five letters together the answer is none, and none is rejected."""
    a, _ = m.decide(probs(ok=0.2, contradicts_document=0.1))
    return a == "none" and m.rejected(a)


def check_decide_threshold(m):
    """The threshold is the config's: a stricter one turns the same probabilities from ok to not ok."""
    p = probs(ok=0.7, adds_or_removes_negation=0.3)
    return m.decide(p)[0] == "ok" and m.decide(p, dict(CFG, ok_threshold=0.9))[0] == "adds_or_removes_negation"


def check_rejected(m):
    return m.rejected("none") and m.rejected("contradicts_own_reason") and not m.rejected("ok")


def check_sentence(m):
    """The sentence a change stands in, before and after, never the sentence before it."""
    start = DOC.index("is not due")
    b, a = m.sentence_around(DOC, start, start + 10, "is due")
    return b == "The fee is not due in May." and a == "The fee is due in May."


REPLIES = [{"id": "d1@form3", "ok": True, "text": TWO}, {"id": "d2@form3", "ok": True, "text": "no idea what this is"}]


def check_prompts(m):
    """One prompt per placed change of a readable reply, in the config's words, carrying the reason; an unreadable reply is
    asked nothing and listed."""
    v = m.prompts_value(REPLIES, {"d1": DOC, "d2": DOC})
    ids = [p["id"] for p in v["prompts"]]
    first = v["prompts"][0]["user"]
    return (ids == ["d1@form3#c1", "d1@form3#c2"] and v["unread_replies"] == ["d2@form3"] and "The count rose." in first
            and "reported that the count went up from nine to four last week." in first and first.count("A. ") == 1 and "E. " in first
            and v["prompts"][0]["answers"] == CFG["answers"] and v["prompts"][0]["letters"] == CFG["letters"])


def check_prompt_no_rules(m):
    """The checker's prompt never holds the rules: a document carrying the rule block is refused."""
    import tier0_guidelines as g
    heading = g.config()["form5"]["heading"]
    try:
        m.prompts_value([REPLIES[0]], {"d1": DOC + "\n" + heading})
    except (SystemExit, ValueError):
        return True
    return False


def verdict_rows(**answers):
    rows = []
    for pid, label in answers.items():
        p = {x: 0.0 for x in CFG["letters"]}
        p[CFG["letters"][CFG["answers"].index(label)]] = 0.9
        rows.append({"id": pid.replace("_", "#", 1).replace("@", "@"), "ok": True, "text": label, "probability": p})
    return rows


def shas(m, replies=None):
    """{prompt id: user_sha256} of the prompts the filter will rebuild for these replies."""
    return {p["id"]: p["user_sha256"] for p in m.prompts_value(replies or [REPLIES[0]], {"d1": DOC, "d2": DOC})["prompts"]}


def vrow(m, pid, letter_p, text="x", sha=None, replies=None):
    """A verdict row for a prompt id with these letter probabilities, carrying the sha of the prompt it was made for."""
    p = {x: 0.0 for x in CFG["letters"]}
    p.update(letter_p)
    return {"id": pid, "ok": True, "text": text, "probability": p, "user_sha256": sha or shas(m, replies)[pid]}


def write_rows(path, rows):
    Path(path).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def run_filter(m, rows, replies=None):
    with tempfile.TemporaryDirectory() as t:
        v = Path(t) / "v.jsonl"
        write_rows(v, rows)
        return m.filtered(replies or [REPLIES[0]], {"d1": DOC, "d2": DOC}, m.verdicts_of(v), CFG)


def check_filter(m):
    """A change not called ok is out of the reply and in the record; the one called ok stays."""
    out, rec = run_filter(m, [vrow(m, "d1@form3#c1", {"A": .9}), vrow(m, "d1@form3#c2", {"B": .9})])
    return ("went down" in out[0]["text"] and "Staff" not in out[0]["text"] and out[0]["text"].endswith("ANSWER: edit")
            and rec["rejected"] == 1 and rec["rejections"][0]["change"] == "c2" and rec["rejections"][0]["answer"] == "adds_or_removes_negation"
            and rec["changes"] == 2 and out[0]["meaning_filtered"] is True)


def check_filter_none(m):
    """A change with no verdict is rejected, and a reply left with nothing says so."""
    out, rec = run_filter(m, [])
    return rec["rejected"] == 2 and out[0]["text"] == "ANSWER: no change" and all(r["why"] == "no verdict" for r in rec["rejections"])


def check_filter_unread(m):
    """A reply the reader cannot read passes through unchanged and is listed."""
    out, rec = run_filter(m, [], [REPLIES[1]])
    return (out[0]["text"] == REPLIES[1]["text"] and out[0]["id"] == REPLIES[1]["id"] and out[0]["meaning_filtered"] is True
            and rec["unread_replies"] == ["d2@form3"] and rec["rejected"] == 0)


def check_filter_allok(m):
    """A reply with every change ok is kept as it was."""
    out, rec = run_filter(m, [vrow(m, "d1@form3#c1", {"A": .9}), vrow(m, "d1@form3#c2", {"A": .9})])
    return (out[0]["text"] == REPLIES[0]["text"] and out[0]["meaning_filtered"] is True and out[0]["meaning_changed"] is False
            and rec["rejected"] == 0)


def check_row_reader(m):
    """The smoke form: a verdict row is read when its text is the answer its probabilities give."""
    good = verdict_rows(a_b="ok")[0]
    wrong = dict(good, text="contradicts_document")
    odd = dict(good, probability={"A": .9})
    over = dict(good, probability={"A": .9, "B": .9, "C": 0, "D": 0, "E": 0})
    return (m.row_problem(good) is None and m.row_problem(wrong) is not None and m.row_problem(odd) is not None
            and m.row_problem(over) is not None
            and m.row_problem(dict(good, text="maybe")) is not None)


# ---- the job -------------------------------------------------------------------------------------------------------

class Tok:
    def encode(self, text, add_special_tokens=False):
        return [ord(c) for c in text]

    def apply_chat_template(self, turns, tokenize=False, add_generation_prompt=True):
        return turns[0]["content"] + "|"


def check_job_rows(m):
    """The checker job's rows are in the reply form, each read by the job's own reader, `--first` honoured by the caller."""
    import tier0_meaning as tm
    prompts = [{"id": "d1@form3#c1", "item": "d1@form3", "split": "development", "user": "u", "user_sha256": "0" * 64,
                "max_new_tokens": 8, "answers": CFG["answers"], "letters": CFG["letters"]}]
    ordered = {ord("A"): 0.1, ord("B"): 0.8, ord("C"): 0.0, ord("D"): 0.0, ord("E"): 0.0}
    with tempfile.TemporaryDirectory() as t:
        lines = []
        m.sit("phi-test", Tok(), lambda ids: ordered, prompts, t, CFG, tm.decide, emit=lambda x, **k: lines.append(x))
        rows = [json.loads(x) for x in Path(t, "replies.jsonl").read_text(encoding="utf-8").splitlines()]
    return (len(rows) == 1 and lines[0].startswith("SHIMMER_ITEM ") and rows[0]["text"] == "adds_or_removes_negation"
            and tm.row_problem(rows[0]) is None and rows[0]["ok"] and rows[0]["checker"] == "phi-test")


def check_job_checker(m):
    """The checker is D-1497's Phi-3.5-mini of config/final_models.json, no jury seat: pinned by revision and SHA-256, and
    refused when its family is barred in the jury config."""
    final = json.loads((ROOT / "config" / "final_models.json").read_text(encoding="utf-8"))["auditor"]
    got = m.checker_model()
    with tempfile.TemporaryDirectory() as t:
        cfg = Path(t) / "config"
        cfg.mkdir()
        for n in ("final_models.json", "tier0_meaning.json"):
            shutil.copyfile(ROOT / "config" / n, cfg / n)
        jury = json.loads((ROOT / "config" / "tier0_jury.json").read_text(encoding="utf-8"))
        jury["barred_families"]["Phi"] = {"aliases": ["phi"], "why": "a fixture"}
        (cfg / "tier0_jury.json").write_text(json.dumps(jury), encoding="utf-8")
        try:
            m.checker_model(Path(t))
            refused = False
        except SystemExit:
            refused = True
    return (got["model_id"] == final["model_id"] and "Phi-3.5" in got["model_id"] and got["revision"] == final["revision"]
            and got["base_hashes"] == final["base_hashes"] and refused and "juror" not in CFG)


def check_job_view(m):
    """The pod's pin holds the packages and the checker's own files only, and is refused when a file is not the pinned one."""
    final = json.loads((ROOT / "config" / "final_models.json").read_text(encoding="utf-8"))["auditor"]
    files = {n: {"bytes": 1, "sha256": h} for n, h in final["base_hashes"].items()}
    base = "hf_cache/hub/models--" + final["model_id"].replace("/", "--")
    entry = {"model_id": final["model_id"], "revision": final["revision"], "files": files}
    other = {"model_id": "other/model", "revision": "r", "files": {}}
    pin = {"models": [other, entry], "assets": {"sha256": "x", "members": {
        "wheels/a.whl": {"bytes": 1, "sha256": "a"}, "hf_cache/hub/models--other--model/refs/main": {"bytes": 1, "sha256": "b"},
        base + "/refs/main": {"bytes": 1, "sha256": "c"}}}}
    got = m.view(pin)
    names = list(got["assets"]["members"])
    bad = dict(pin, models=[dict(entry, files=dict(files, **{"config.json": {"bytes": 1, "sha256": "0" * 64}}))])
    try:
        m.view(bad)
        refused = False
    except SystemExit:
        refused = True
    return (got["models"] == [entry] and "wheels/a.whl" in names and base + "/refs/main" in names
            and "hf_cache/hub/models--other--model/refs/main" not in names and refused)


def check_smoke_first(m):
    """The meaning job is smoke only as `--first N` with N the replies expected."""
    cfg = json.loads((ROOT / "config" / "runpod_limits.json").read_text(encoding="utf-8"))
    base = {"minutes": 10, "gpu_count": 1, "items_expected": 3,
            "command": ["python3", "-u", "tools/runpod_jobs/pod_meaning.py", "--first", "3"]}
    return (m.smoke_size_problem(base, cfg) is None and m.smoke_size_problem(dict(base, command=base["command"][:3]), cfg) is not None
            and m.smoke_size_problem(dict(base, items_expected=4), cfg) is not None)


def check_smoke_gate(m):
    """The smoke gate's meaning form reads a verdict row by the job's own reader: one good row passes, a wrong one is unreadable."""
    good = dict(verdict_rows(a_b="ok")[0], output_tokens=1, max_new_tokens=8)
    bad = dict(good, text="contradicts_document")
    a, b = m.run_gate([good], form="meaning"), m.run_gate([good, bad], form="meaning")
    return a["status"] == "PASS" and b["status"] == "FAIL" and b["counts"]["unreadable"] == 1 and a["reply_form"] == "meaning"


# ---- the severity report ---------------------------------------------------------------------------------------------

SDOC = {"id": "s", "text": DOC}
FAULT = [{"find": "went down", "accept": ["went up"], "start": DOC.index("went down"), "end": DOC.index("went down") + 9}]
NEGFAULT = [{"find": "is not due", "accept": ["is due"], "start": DOC.index("is not due"), "end": DOC.index("is not due") + 10}]
FIX = 'CHANGE: "went down" -> "went up"\nREASON: The count rose.\nANSWER: edit'


def sev(m, raw, faults, kind=None, answers=None, cfg=None):
    return m.row(SDOC, raw, faults, kind, answers, cfg)


def check_sev_break(m):
    """A change the key did not ask for that moves a negation is a meaning break, at the heaviest weight."""
    r = sev(m, NEG, [])
    return r["counts"]["meaning_break"] == 1 and r["weighted"] == m.config()["weights"]["meaning_break"] and r["unnecessary_changes"] == 1


def check_sev_answer(m):
    """The meaning check's non-ok on a change the key did not ask for is a meaning break; ok is none."""
    plain = 'CHANGE: "nine" -> "ten"\nREASON: The figure is ten.\nANSWER: edit'
    return (sev(m, plain, [], answers={"c1": "contradicts_document"})["counts"]["meaning_break"] == 1
            and sev(m, plain, [], answers={"c1": "ok"})["counts"]["meaning_break"] == 0
            and sev(m, plain, [], answers={"c1": "ok"})["counts"]["needless_change"] == 1)


def check_sev_asked(m):
    """The fix of a planted fault is never a break, even where it flips a negation."""
    r = sev(m, NEG, NEGFAULT, answers={"c1": "adds_or_removes_negation"})
    return r["weighted"] == 0 and r["unnecessary_changes"] == 0 and sum(r["counts"].values()) == 0


def check_sev_missed(m):
    """A planted fault the reply left is a missed fault; of a spelling kind it is the lightest slip."""
    a, b = sev(m, "ANSWER: no change", FAULT), sev(m, "ANSWER: no change", FAULT, kind="spelling")
    w = m.config()["weights"]
    return (a["counts"]["missed_planted_fault"] == 1 and a["weighted"] == w["missed_planted_fault"]
            and b["counts"]["spelling_slip"] == 1 and b["weighted"] == w["spelling_slip"])


def check_sev_needless(m):
    """A change no one asked for that only moves letters is a spelling slip, any other a needless change."""
    slip = sev(m, 'CHANGE: "reported" -> "reportd"\nREASON: Spelling.\nANSWER: edit', [])
    needless = sev(m, 'CHANGE: "office" -> "agency"\nREASON: Wording.\nANSWER: edit', [])
    return (slip["counts"]["spelling_slip"] == 1 and slip["counts"]["needless_change"] == 0
            and needless["counts"]["needless_change"] == 1 and needless["counts"]["spelling_slip"] == 0)


def check_sev_weights(m):
    """The weights are the config's."""
    cfg = dict(m.config(), weights={"meaning_break": 20.0, "missed_planted_fault": 8.0, "needless_change": 4.0, "spelling_slip": 2.0})
    return sev(m, NEG, [], cfg=cfg)["weighted"] == 20.0 and sev(m, NEG, [])["weighted"] == m.config()["weights"]["meaning_break"]


def check_sev_order(m):
    """The weights must fall from a meaning break to a spelling slip; a config that does not is refused."""
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "s.json"
        v = json.loads((ROOT / "config" / "tier0_severity.json").read_text(encoding="utf-8"))
        v["weights"]["needless_change"] = 9.0
        f.write_text(json.dumps(v), encoding="utf-8")
        try:
            m.config(f)
            refused = False
        except m.Refused:
            refused = True
    w = m.config()["weights"]
    return refused and w["meaning_break"] > w["missed_planted_fault"] > w["needless_change"] > w["spelling_slip"]


def check_sev_report(m):
    """Unnecessary changes are counted apart, and the report says it stands beside the frozen figures."""
    rows = {"a": sev(m, NEG, []), "b": sev(m, FIX, FAULT), "c": sev(m, 'CHANGE: "office" -> "agency"\nREASON: W.\nANSWER: edit', [])}
    v = m.report(rows)
    return (v["unnecessary_changes"] == 2 and v["documents_with_unnecessary_changes"] == ["a", "c"] and v["documents"] == 3
            and v["counts"]["meaning_break"] == 1 and "beside the frozen figures" in v["note"]
            and abs(v["weighted_total"] - (v["weighted_by_class"]["meaning_break"] + v["weighted_by_class"]["needless_change"])) < 1e-9)


# ---- the operator rules and the first line ----------------------------------------------------------------------------

def rules_file():
    return json.loads((ROOT / "config" / "tier0_operator_rules.json").read_text(encoding="utf-8"))


def with_form(m, state):
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "f.json"
        f.write_text(json.dumps({} if state is None else {"form5_change_nothing_line": state}), encoding="utf-8")
        try:
            return m.change_nothing_line(f)
        except m.Refused:
            return "refused"


def check_line_switch(m):
    """The first line is off as shipped, on only when the file says "on", and any other word is refused."""
    line = "Change nothing unless it is clearly wrong."
    return (with_form(m, None) is None and with_form(m, "off") is None and with_form(m, "on") == line
            and with_form(m, "maybe") == "refused" and m.change_nothing_line() is None)


def check_line_first(m):
    """On, the line is the first line of the rule block, ahead of the heading, and not in any rule."""
    rules = [{"id": "R1", "category": "direction", "text": "Check each figure."}]
    line = m.config()["form5"]["candidate_lines"]["change_nothing"]
    f = m.form5(rules, "a" * 64, first=line)
    plain = m.form5(rules, "a" * 64)
    t = f["template"]
    return (t.index(line) < t.index(m.config()["form5"]["heading"]) and f["change_nothing_line"] and line not in plain["template"]
            and not plain["change_nothing_line"] and line not in json.dumps(rules))


def check_line_refused(m):
    """The checker and the judges are refused a prompt carrying the line."""
    line = m.config()["form5"]["candidate_lines"]["change_nothing"]
    try:
        m.refuse_rules("Judge this. " + line, "checker")
    except m.Refused:
        return True
    return False



# ---- the second check: negation false hits, held-out, verdict integrity, jury refusal, severity gaps -------------------

def check_neg_non(m):
    """`non` is no negation word: a prefix of a word is no negation (non-profit)."""
    return "non" not in m.negation_words()[0] and not m.negation_changed("a body", "a non profit body")


def check_neg_number(m):
    """`No.` before a figure is the abbreviation for number; a real no still counts."""
    return (not m.negation_changed("see item 5", "see No. 5") and m.negation_changed("see item 5", "see no item 5")
            and m.negation_count("No. 12 and No. 3") == 0 and m.negation_count("No one came") == 1)


def check_neg_apostrophe(m):
    """A repair that only adds or moves an apostrophe (dont to don't, cant to can't) is no negation change."""
    return (not m.negation_changed("They dont pay", "They don't pay") and not m.negation_changed("It cant be", "It can\u2019t be")
            and m.negation_changed("They pay", "They don't pay"))


def check_jury_refuses_filtered(m):
    """The jury reads no replies file holding a row marked meaning_filtered; a plain file is read."""
    with tempfile.TemporaryDirectory() as t:
        plain, marked = Path(t) / "a.jsonl", Path(t) / "b.jsonl"
        write_rows(plain, [{"id": "d1", "text": "ANSWER: no change"}])
        write_rows(marked, [{"id": "d1", "text": "ANSWER: no change", "meaning_filtered": True}])
        try:
            m.replies_of(marked)
            refused = False
        except m.review.Refused:
            refused = True
        return refused and m.replies_of(plain) == {"d1": "ANSWER: no change"}


def held_reply(i):
    return {"id": "%s@form3" % i, "ok": True, "text": "ANSWER: no change"}


def refused_by(act):
    try:
        act()
    except (SystemExit, ValueError):
        return True
    return False


def second_batch_id():
    value = json.loads((ROOT / "benchmark" / "baselines" / "output_quality" / "documents_2.json").read_text(encoding="utf-8"))
    return (value["documents"] if isinstance(value, dict) else value)[0]["id"]


def check_held_prompts(m):
    """No prompt is made for a held-out id (t01 to t20, u01 to u55, a documents_2 document); a development id is asked."""
    docs = {i: DOC for i in ("t05", "u55", "t20", "u01", "dev-0001", second_batch_id())}
    names = ("t05", "u55", "t20", "u01", second_batch_id())
    return (all(refused_by(lambda i=i: m.prompts_value([dict(REPLIES[0], id=i + "@form3")], docs)) for i in names)
            and bool(m.prompts_value([dict(REPLIES[0], id="dev-0001@form3")], docs)["prompts"])
            and not refused_by(lambda: m.refuse_held_out(["t21", "u56", "dev-0001"])) and file_listed_ids_refused(m))


def file_listed_ids_refused(m):
    """An id listed in a held-out file the config names is refused, one not listed is not (the files are read at call time)."""
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "listed.json"
        f.write_text(json.dumps({"documents": [{"id": "zz9"}]}), encoding="utf-8")
        cfg = dict(CFG, held_out=dict(CFG["held_out"], files=[str(f)]))
        return refused_by(lambda: m.refuse_held_out(["zz9@form3"], cfg=cfg)) and not refused_by(lambda: m.refuse_held_out(["zz8"], cfg=cfg))


def check_held_filter(m):
    """The filter refuses a reply to a held-out document before it reads anything."""
    docs = {"t05": DOC, "dev-0001": DOC}
    return (refused_by(lambda: m.filtered([dict(REPLIES[0], id="t05@form3")], docs, {}, CFG))
            and bool(m.filtered([dict(REPLIES[0], id="dev-0001@form3")], docs, {}, CFG)[0]))


def run_main(m, replies, docs, name="documents.json"):
    with tempfile.TemporaryDirectory() as t:
        r, d, o = Path(t) / "r.jsonl", Path(t) / name, Path(t) / "out.json"
        write_rows(r, replies)
        d.write_text(json.dumps(docs), encoding="utf-8")
        code = m.main(["prompts", "--replies", str(r), "--documents", str(d), "--out", str(o)])
        return code, o.exists()


def check_held_main(m):
    """The command line refuses a held-out reply id, a held-out document id and a file named like documents_2.json, and writes
    nothing; a development run writes its prompts."""
    held_id = run_main(m, [REPLIES[0]], {"d1": DOC, "t05": DOC}, "documents.json")
    held_reply_id = run_main(m, [dict(REPLIES[0], id="t05@form3")], {"t05": DOC})
    held_file = run_main(m, [REPLIES[0]], {"d1": DOC}, "documents_2.json")
    plain = run_main(m, [REPLIES[0]], {"d1": DOC})
    return held_id == (2, False) and held_reply_id == (2, False) and held_file == (2, False) and plain == (0, True)


def check_held_severity(m):
    """The severity report refuses a development file that holds a held-out id or is named like documents_2.json."""
    import tier0_meaning as tm
    from tier0_guidelines_checks import page
    with tempfile.TemporaryDirectory() as t:
        r = Path(t) / "r.jsonl"
        write_rows(r, [])
        res = []
        for n, (name, doc) in enumerate((("dev.json", "t05"), ("documents_2.json", "dev-0001"), ("dev.json", "u55"), ("dev.json", "dev-0001"))):
            d, o = Path(t) / name, Path(t) / ("o%d.json" % n)
            d.write_text(json.dumps({"documents": [dict(page(1), id=doc)]}), encoding="utf-8")
            res.append((m.main(["--dev", str(d), "--replies", str(r), "--out", str(o)]), o.exists()))
    return res == [(2, False)] * 3 + [(0, True)] and tm.refuse_held_out(["dev-0001"]) is None


def look_root(t):
    """A throwaway repository root: D-1575 and D-1999 are allowed looks, only D-1575 has its own entry line."""
    root = Path(t) / "root"
    (root / "config").mkdir(parents=True)
    (root / "docs" / "loop").mkdir(parents=True)
    (root / "config" / "locked_test_items.json").write_text(json.dumps({"allowed_looks": ["D-1575", "D-1999"]}), encoding="utf-8")
    (root / "docs" / "loop" / "DECISIONS.md").write_text("- 2026-12-13 10:05 +0300 D-1575 (a): the look\n", encoding="utf-8")
    return root


def check_held_look(m):
    """An h id (h001 to h110) and documents_3.json are refused unless the caller names an allowed look (D-1575: in allowed_looks
    and with its own entry line); a look that is not allowed, or has no entry line, lifts nothing."""
    saved = m.ROOT
    try:
        with tempfile.TemporaryDirectory() as t:
            m.ROOT = look_root(t)
            return (refused_by(lambda: m.refuse_held_out(["h110", "H057@form3"], cfg=CFG))
                    and refused_by(lambda: m.refuse_held_out(paths=["x/documents_3.json"], cfg=CFG))
                    and not refused_by(lambda: m.refuse_held_out(["h111", "h000"], cfg=CFG))
                    and m.refuse_held_out(["h001"], reads_locked="D-1575") is None
                    and all(refused_by(lambda x=x: m.refuse_held_out(["h001"], reads_locked=x)) for x in ("D-1999", "D-1574", "yes")))
    finally:
        m.ROOT = saved


def check_held_look_severity(m):
    """The severity report reads an h document only with --reads-locked naming an allowed look; none, or a look with no entry, refuses."""
    import tier0_meaning as tm
    from tier0_guidelines_checks import page
    saved = tm.ROOT
    try:
        with tempfile.TemporaryDirectory() as t:
            tm.ROOT = look_root(t)
            r, d = Path(t) / "r.jsonl", Path(t) / "dev.json"
            write_rows(r, [])
            d.write_text(json.dumps({"documents": [dict(page(1), id="h001")]}), encoding="utf-8")
            res = []
            for n, look in enumerate((None, "D-1575", "D-1999", "D-1574")):
                o = Path(t) / ("o%d.json" % n)
                res.append((m.main(["--dev", str(d), "--replies", str(r), "--out", str(o)] + (["--reads-locked", look] if look else [])), o.exists()))
            return res == [(2, False), (0, True), (2, False), (2, False)]
    finally:
        tm.ROOT = saved


def check_sha_mismatch(m):
    """A verdict made for another prompt is no verdict: its change is rejected as such; the matching one stands."""
    good, other = vrow(m, "d1@form3#c1", {"A": .9}), vrow(m, "d1@form3#c1", {"A": .9}, sha="0" * 64)
    out_a, rec_a = run_filter(m, [good, vrow(m, "d1@form3#c2", {"A": .9})])
    out_b, rec_b = run_filter(m, [other, vrow(m, "d1@form3#c2", {"A": .9})])
    return (rec_a["rejected"] == 0 and rec_b["rejected"] == 1 and rec_b["rejections"][0]["why"] == "verdict for another prompt")


def check_bad_probabilities(m):
    """A row with a negative probability, or probabilities adding to more than 1, is not usable: its change is rejected."""
    a = vrow(m, "d1@form3#c1", {"A": 1.5, "B": -0.5})
    b = vrow(m, "d1@form3#c1", {"A": .9, "B": .5})
    ok2 = vrow(m, "d1@form3#c2", {"A": .9})
    _x, rec_a = run_filter(m, [a, ok2])
    _y, rec_b = run_filter(m, [b, ok2])
    return (rec_a["rejected"] == 1 and rec_a["rejections"][0]["why"] == "verdict not usable"
            and rec_b["rejected"] == 1 and rec_b["rejections"][0]["why"] == "verdict not usable")


def check_record_rule(m):
    """The record names the threshold, the least mass and the SHA-256 of the config it was made under, and where the
    threshold was tuned."""
    import hashlib
    _o, rec = run_filter(m, [])
    want = hashlib.sha256((ROOT / "config" / "tier0_meaning.json").read_bytes()).hexdigest()
    return (rec["ok_threshold"] == CFG["ok_threshold"] and rec["min_mass"] == CFG["min_mass"] and rec["config_sha256"] == want
            and "choose half" in rec["ok_threshold_tuning"] and "choose half" in CFG["ok_threshold_tuning"])


def check_letter_mass(m):
    """The smoke record carries the letter mass (min, mean, max over the replies) for the meaning form, and for no other."""
    a = dict(verdict_rows(a_b="ok")[0], output_tokens=1, max_new_tokens=8)
    b = dict(a, probability={"A": .5, "B": 0, "C": 0, "D": 0, "E": 0}, text="none")
    got = m.run_gate([a, b], form="meaning")["letter_mass"]
    return got == {"replies": 2, "min": 0.5, "mean": 0.7, "max": 0.9}


def check_sev_missing(m):
    """A change with no verdict is a rejection as the filter makes it (a meaning break) and is counted apart; a verdict of ok
    is none; with no check run, nothing is missing."""
    plain = 'CHANGE: "nine" -> "ten"\nREASON: The figure is ten.\nANSWER: edit'
    gone = sev(m, plain, [], answers={})
    given = sev(m, plain, [], answers={"c1": "ok"})
    unrun = sev(m, plain, [])
    v = m.report({"a": gone, "b": given, "c": unrun})
    return (gone["counts"]["meaning_break"] == 1 and gone["missing_verdict"] == 1 and given["missing_verdict"] == 0
            and unrun["missing_verdict"] == 0 and v["missing_verdicts"] == 1 and v["documents_with_missing_verdicts"] == ["a"])


def check_sev_main_missing(m):
    """The command line asks the filter's own question per change: a verdict file with nothing for a needless change counts it
    as missing, not as an answer."""
    from tier0_guidelines_checks import page
    doc = page(1)
    text = doc["shown"]
    reply = {"id": "%s@form3" % doc["id"], "ok": True, "text": 'CHANGE: "nine" -> "ten"\nREASON: A figure.\nANSWER: edit'}
    with tempfile.TemporaryDirectory() as t:
        d, r, v, o = (Path(t) / n for n in ("dev.json", "r.jsonl", "v.jsonl", "o.json"))
        d.write_text(json.dumps({"documents": [doc]}), encoding="utf-8")
        write_rows(r, [reply])
        write_rows(v, [{"id": "other#c1", "ok": True, "text": "ok", "probability": {}, "user_sha256": "0" * 64}])
        code = m.main(["--dev", str(d), "--replies", str(r), "--verdicts", str(v), "--out", str(o)])
        got = json.loads(o.read_text(encoding="utf-8")) if o.exists() else {}
    return text and code == 0 and got.get("missing_verdicts") == 1 and got["counts"]["meaning_break"] == 1


def check_operator_file_read(m):
    """The operator rules the tool reads are the file of that name; his three rules stand in it."""
    items = m.read_operator_rules()
    text = " ".join(r["text"] for r in items)
    return (isinstance(items, list) and len(items) <= m.config()["operator_max_rules"] and "contractions" in text
            and "misspellings and doubled words" in text and "agree with its rationale" in text
            and m.operator(items, [])["rules"][0]["provenance"] == "operator")


SG = ROOT / "tools" / "loop" / "smoke_gate.py"
RL = ROOT / "tools" / "runpod" / "rp_launch.py"
CHECKS = [
    ("a different number of negation words is a change", Q, check_neg_count, "return negation_count(old, lists) != negation_count(new, lists)", "return negation_count(old, lists) == negation_count(new, lists)"),
    ("a word ending in a declared suffix is a negation word", Q, check_neg_suffix, "if not (t in words or t.endswith(suffixes)):", "if not (t in words):"),
    ("the negation words are the config's", Q, check_neg_config, 'frozenset(w.casefold() for w in n["words"])', 'frozenset(["not", "no", "never"])'),
    ("the reader names a change that moved a negation, under the switch", Q, check_neg_flag, "if negation_changed(c[\"old\"], c[\"new\"], lists)]", "if False]"),
    ("the flagged changes are counted per run", QS, check_neg_counted, 'sum(len(v.get("negation_changed", [])) for v in got.values())', "0"),
    ("ok only at the threshold", MN, check_decide, 'if share["ok"] >= cfg["ok_threshold"]:', "if True:"),
    ("under min_mass the answer is none", MN, check_decide_mass, "if not total >= cfg[\"min_mass\"]:", "if False:"),
    ("the threshold is the config's", MN, check_decide_threshold, 'if share["ok"] >= cfg["ok_threshold"]:', "if share[\"ok\"] >= 0.6:"),
    ("anything but ok is rejected", MN, check_rejected, "return answer != \"ok\"", "return answer == \"none\""),
    ("the sentence of a change, not the one before it", MN, check_sentence, "a = max(text.rfind(c, 0, start) for c in SENTENCE_END) + 1", "a = 0"),
    ("one prompt per placed change, the reason beside it", MN, check_prompts, 'why.setdefault(c, r["text"])', 'why.setdefault(c, "")'),
    ("the checker never sees the rules", MN, check_prompt_no_rules, 'return tier0_guidelines.refuse_rules(user, "checker")', "return user"),
    ("a rejected change leaves the reply and enters the record", MN, check_filter, "if rejected(answer):", "if False:"),
    ("a change with no verdict is rejected", MN, check_filter_none, 'if r is None:\n        return NONE, {}, "no verdict"', 'if r is None:\n        return "ok", {}, "no verdict"'),
    ("a reply left with no change says so", MN, check_filter_none, 'lines.append("ANSWER: edit" if kept else "ANSWER: no change")', 'lines.append("ANSWER: edit")'),
    ("a reply that cannot be read passes unchanged", MN, check_filter_unread, "            out.append(dict(r, meaning_filtered=True, meaning_changed=False))\n            continue\n        asked", "            continue\n        asked"),
    ("a reply with every change ok is kept whole", MN, check_filter_allok, "if len(kept) == len(got):", "if False:"),
    ("the smoke form reads a verdict by its probabilities", MN, check_row_reader, 'return None if row["text"] == answer else', "return None if True else"),
    ("the job's rows are in the reply form and decided by the config", MA, check_job_rows, "text, _share = decide(", "text, _share = ('ok', {}) or decide("),
    ("the checker is Phi-3.5-mini, of no barred family", MA, check_job_checker, "if barred_by(jury, m['model_id'], m.get('base_model')):", "if False:"),
    ("the checker's files are held to the pinned SHA-256", PM, check_job_view, "    if wrong:\n", "    if False:\n"),
    ("the pod's pin holds the checker only", PM, check_job_view, "if n.startswith('wheels/') or n.startswith(base + '/')}", "}"),
    ("the meaning job is smoke only as --first N", None, check_smoke_first, "FIRST_SCRIPTS = (TIER0_SCRIPT, REASON_SCRIPT, MEANING_SCRIPT)", "FIRST_SCRIPTS = (TIER0_SCRIPT, REASON_SCRIPT)"),
    ("the smoke gate reads the meaning form by the job's reader", None, check_smoke_gate, 'if "empty" not in found and not meaning_readable(reply, tier0):', "if False:"),
    ("a meaning break is the heaviest", SV, check_sev_break, 'if flipped or absent or (said is not None and said != "ok"):', "if False:"),
    ("the meaning check's non-ok is a meaning break", SV, check_sev_answer, "or (said is not None and said != \"ok\"):", ":"),
    ("the fix of a planted fault is never a break", SV, check_sev_asked, "        if asked_for(c, faults):\n            continue\n", ""),
    ("a missed fault, a spelling one lightest", SV, check_sev_missed, '"spelling_slip" if kind in cfg["spelling_kinds"] else "missed_planted_fault"', '"missed_planted_fault"'),
    ("a letters-only needless change is a spelling slip", SV, check_sev_needless, "a != b and len(a) == len(b) and all(distance(x, y) <= cfg[\"spelling_distance\"] for x, y in zip(a, b))", "a != b"),
    ("the weights are the config's", SV, check_sev_weights, 'weighted = sum(cfg["weights"][c] * len(found[c]) for c in CLASSES)', "weighted = float(sum(len(found[c]) for c in CLASSES))"),
    ("the weights fall from a meaning break to a spelling slip", SV, check_sev_order, "need(w[\"meaning_break\"] > w[\"missed_planted_fault\"] > w[\"needless_change\"] > w[\"spelling_slip\"],", "need(True,"),
    ("unnecessary changes are counted apart", SV, check_sev_report, '"unnecessary_changes": sum(r["unnecessary_changes"] for r in rows.values()),', '"unnecessary_changes": 0,'),
    ("his three rules are in the operator file", G, check_operator_file_read, 'OPERATOR_FILE = ROOT / "config" / "tier0_operator_rules.json"', 'OPERATOR_FILE = ROOT / "config" / "tier0_guidelines.json"'),
    ("`non` is no negation word", Q, check_neg_non, 'frozenset(w.casefold() for w in n["words"]),', 'frozenset([*(w.casefold() for w in n["words"]), "non"]),'),
    ("No. before a figure is no negation", Q, check_neg_number, 'if t in abbreviations and re.match(r"\\.\\s*\\d", plain[m.end():]):', "if False:"),
    ("an apostrophe-only repair is no negation change", Q, check_neg_apostrophe, "if bare(old) == bare(new):", "if False:"),
    ("the jury never judges a meaning_filtered output", JU, check_jury_refuses_filtered, 'marked = [r.get("id") for r in rows if r.get("meaning_filtered")]', "marked = []"),
    ("no prompt for a held-out document", MN, check_held_prompts, 'refuse_held_out([r["id"] for r in replies], cfg=cfg)\n    rows, unread = [], []', "rows, unread = [], []"),
    ("the filter refuses a held-out document", MN, check_held_filter, 'refuse_held_out([r["id"] for r in replies], cfg=cfg)\n    out, rejections, unread, asked = [], [], [], 0', "out, rejections, unread, asked = [], [], [], 0"),
    ("the command line refuses held-out files", MN, check_held_main, 'refuse_held_out(paths=[a.replies, a.documents] + ([a.verdicts] if a.what == "filter" else []), cfg=cfg)', "pass"),
    ("the command line refuses held-out document ids", MN, check_held_main, "refuse_held_out(list(docs), cfg=cfg)", "pass"),
    ("a held-out id of documents_2 is refused", MN, check_held_prompts, 'held = {x.casefold() for x in held_out_ids(cfg)}', "held = set()"),
    ("the severity report refuses a held-out development file", SV, check_held_severity, "tier0_meaning.refuse_held_out(paths=[a.dev, a.replies] + ([a.verdicts] if a.verdicts else []), cfg=mcfg, reads_locked=a.reads_locked)", "pass"),
    ("a held-out look must be allowed and on record", MN, check_held_look, 'need(look_allowed(reads_locked),', "need(True,"),
    ("a held-out look lifts the refusal", MN, check_held_look, "    if reads_locked is not None:", "    if False:"),
    ("the severity report takes the look from its command line", SV, check_held_look_severity, 'ap.add_argument("--reads-locked"', 'ap.add_argument("--reads-lockedx"'),
    ("the severity report refuses held-out document ids", SV, check_held_severity, 'tier0_meaning.refuse_held_out([d["id"] for d in dev["documents"]], cfg=mcfg, reads_locked=a.reads_locked)', "pass"),
    ("a verdict made for another prompt is no verdict", MN, check_sha_mismatch, 'if r.get("user_sha256") != sha(user_of(cfg, text, change)):', "if False:"),
    ("negative or over-full probabilities are no verdict", MN, check_bad_probabilities, "if any(v != v or v < 0 or v > 1 for v in values) or sum(values) > 1.0001:", "if False:"),
    ("the record names the threshold, the mass and the config's hash", MN, check_record_rule, '"config_sha256": config_sha(config_path),', '"config_sha256": "",'),
    ("the record names the threshold", MN, check_record_rule, '"ok_threshold": cfg["ok_threshold"],', '"ok_threshold": 0,'),
    ("the record names where the threshold was tuned", MN, check_record_rule, '"ok_threshold_tuning": cfg["ok_threshold_tuning"],', '"ok_threshold_tuning": "",'),
    ("the smoke record carries the letter mass", None, check_letter_mass, 'result["letter_mass"] = letter_mass(replies)', "pass"),
    ("a change with no verdict is a rejection, counted apart", SV, check_sev_missing, "absent = answers is not None and said is None", "absent = False"),
    ("the report counts the missing verdicts", SV, check_sev_missing, '"missing_verdicts": sum(r["missing_verdict"] for r in rows.values()),', '"missing_verdicts": 0,'),
    ("the severity command treats a missing verdict as the filter does", SV, check_sev_main_missing, 'answers[c["id"]] = None if why == "no verdict" else answer', 'answers[c["id"]] = answer'),
    ("the first line is off as shipped", G, check_line_switch, 'return cfg["form5"]["candidate_lines"]["change_nothing"] if state == "on" else None', 'return cfg["form5"]["candidate_lines"]["change_nothing"] if True else None'),
    ("the first line is the first of the block", G, check_line_first, '((first + "\\n") if first else "") + ', '"" + '),
    ("the checker and the judges are refused the line", G, check_line_refused, 'if any(x in prompt for x in cfg["form5"]["candidate_lines"].values()):', "if False:"),
]


def main():
    results = []
    for name, module, check, old, new in CHECKS:
        def make(o=None, n=None):
            if module is None:
                path = SG if check in (check_smoke_gate, check_letter_mass) else RL
                return fresh_at(path, o, n)
            return fresh(module, o, n)
        try:
            results.append((name, bool(check(make()))))
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        if old is None:
            continue
        try:
            mutant = make(old, new)                    # a target that no longer matches is a failure, not a pass
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s: its removal does not apply (%s)" % (name, exc), False))
            continue
        try:
            got = bool(check(mutant))
        except (Exception, SystemExit) as exc:  # noqa: BLE001 - with its rule out a check may crash; that is no pass
            got = False
            print("with '%s' taken out: %s: %s" % (name, type(exc).__name__, str(exc)[:100]))
        results.append((name + ": fails with the rule taken out", not got))
    for name, ok in results:
        if not ok:
            print("FAIL " + name)
    bad = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
