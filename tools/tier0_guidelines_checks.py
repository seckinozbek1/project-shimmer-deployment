#!/usr/bin/env python3
"""Executed proofs of guideline learning (tools/tier0_guidelines.py, D-1497 and D-1533): invented pages and replies, no
network, no RunPod call, no model, no key.

    py -3.12 -X utf8 tools/tier0_guidelines_checks.py

Every check passes as built and fails with its one rule taken out of the source (output_quality_checks.fresh).
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
from output_quality_checks import fresh  # noqa: E402

G = "tier0_guidelines"
J = "output_quality_jury"
WORDS = ["amber", "birch", "cedar", "delta", "ember", "fjord", "gable", "harbor", "indigo", "juniper", "kestrel", "lagoon"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def refuses(m, act):
    """Whether the module's own Refused stops `act`: another kind of failure is no refusal."""
    try:
        act()
    except m.Refused:
        return True
    except (SystemExit, Exception):  # noqa: BLE001
        return False
    return False


def raises(act):
    try:
        act()
    except (SystemExit, Exception):  # noqa: BLE001 - the tools refuse with their own classes
        return True
    return False


def page(n, kind="direction", part="choose", extra=""):
    """An invented development document with one planted fault: the words of `kind` stand for a kind of config's list."""
    a, b = WORDS[n % 12], WORDS[(n * 5 + 3) % 12]
    text = "The %s office reported that the %s count went down from nine to four last week. %s" % (a, b, extra)
    shown = text.replace("went down", "went up")
    return {"id": "dev-%04d" % n, "text": text.strip(), "shown": shown.strip(), "part": part,
            "fault": {"kind": kind, "what": "x", "old": "went up", "new": "went down"}}


def dev_of(docs):
    return {"documents": docs, "sha256": "f" * 64}


def wrong_replies(docs, form="form3"):
    return {"%s@%s" % (d["id"], form): {"id": "%s@%s" % (d["id"], form), "ok": True, "text": "ANSWER: no change"} for d in docs}


def baseline(n=3):
    docs = [page(i) for i in range(1, n + 1)]
    dev = dev_of(docs)
    return dev, wrong_replies(docs)


V1 = {"documents": [{"id": "v1-1", "text": "Zebra wardens reported that rivers flooded the lower meadows twice.", "shown": "Zebra wardens reported that rivers flooded the lower meadows twice."}]}
NAMES = ["Held out text about gardens and paths. Brindle reported the figures to the hall. The Harlow committee met on a Monday."]
HELD = ["Held out text about the gardens, the paths and a Harlow committee that met on a Monday in the town hall."]


def prompts_of(m, inp, cfg=None):
    rows, _left = m.rule_prompts(inp, cfg)
    return {"prompts": rows}


def reply_for(prompts, category, text, support="W1, W2", **kw):
    p = next(x for x in prompts["prompts"] if x["id"] == "rule-" + category)
    body = "CATEGORY: %s\nRULE: %s\nSUPPORT: %s" % (kw.pop("shown_category", category), text, support)
    return dict({"id": p["id"], "ok": True, "text": body, "user_sha256": p["user_sha256"], "length_reached_allowance": False}, **kw)


def accepted(m, text, support="W1, W2", n=3, held=HELD, **kw):
    dev, rep = baseline(n)
    inp = m.collect(dev, rep)
    pr = prompts_of(m, inp)
    r = reply_for(pr, "direction", text, support, **kw)
    texts = m.page_texts(dev, inp, held, V1)
    return m.accept(inp, pr, {r["id"]: r}, texts)


GOOD = "Check that each word of rise or fall agrees with the figures it describes."


def standing(v):
    return [r["text"] for r in v["rules"]] == [GOOD]


def check_good(m):
    v = accepted(m, GOOD)
    return standing(v) and v["rules"][0]["support"] == ["W1", "W2"] and not v["refused"]


def refused_for(v, part):
    return not v["rules"] and any(part in x for r in v["refused"] for x in r["reasons"])


def check_overlap(m):
    ok = standing(accepted(m, GOOD))
    bad = accepted(m, "Always say the count went down from nine to four.")        # five words of a page in a row
    near = accepted(m, "Never say the count went down from ten to eight.")                    # four in a row only
    return ok and refused_for(bad, "consecutive words") and bool(near["rules"])


def check_number(m):
    texts = HELD + ["Fees were 400 pounds in May."]
    dev, rep = baseline()
    inp = m.collect(dev, rep)
    pr = prompts_of(m, inp)
    r = reply_for(pr, "direction", "Check any figure like 400 against the others.")
    v = m.accept(inp, pr, {r["id"]: r}, m.page_texts(dev, inp, texts, V1))
    r2 = reply_for(pr, "direction", "Check any figure like 777 against the others.")
    w = m.accept(inp, pr, {r2["id"]: r2}, m.page_texts(dev, inp, texts, V1))
    return refused_for(v, "number") and bool(w["rules"])


def check_name(m):
    bad = accepted(m, "Check each claim made by Harlow against the rest.")
    day = accepted(m, "Check each claim made on Monday against the rest.")                     # a weekday is on the allow list
    return refused_for(bad, "name") and bool(day["rules"])


def check_single_support(m):
    one = accepted(m, GOOD, support="W1")
    two = accepted(m, GOOD, support="W1, W3")
    other = accepted(m, GOOD, support="W1, W9")                                                 # W9 is no wrong reply
    return refused_for(one, "fewer than") and bool(two["rules"]) and refused_for(other, "fewer than")


def check_initials(m):
    cfg = m.config()
    dev, rep = baseline()
    rows = lambda i: [{"id": i, "kind": "direction", "shown": "A training page.", "old": "a", "new": "b"}]       # noqa: E731
    ok = m.collect(dev, rep, rows("l01"), cfg)
    return (bool(ok["items"]) and raises(lambda: m.collect(dev, rep, rows("t05"), cfg))
            and raises(lambda: m.collect(dev, rep, rows("U7"), cfg)))


def check_words(m):
    cfg = m.config()
    n25 = " ".join(["check"] * 25)
    n26 = " ".join(["check"] * 26)
    return bool(accepted(m, n25)["rules"]) and refused_for(accepted(m, n26), "words") and cfg["max_words"] == 25


def many(m):
    """Ten categories of two wrong replies each, an invented config of kinds k0 to k9."""
    cfg = copy.deepcopy(m.config())
    cfg["categories"] = [{"id": "c%d" % k, "label": "kind %d" % k, "kinds": ["k%d" % k]} for k in range(10)]
    docs = [dict(page(2 * k + j + 1, "k%d" % k)) for k in range(10) for j in range(2)]
    dev = dev_of(docs)
    inp = m.collect(dev, wrong_replies(docs), (), cfg)
    rows, _ = m.rule_prompts(inp, cfg)
    pr = {"prompts": rows}
    by_cat = {}
    for it in inp["items"]:
        by_cat.setdefault(it["category"], []).append(it["label"])
    replies = {}
    for k in range(10):
        r = reply_for(pr, "c%d" % k, "Compare each statement of kind %s with the others." % WORDS[k], ", ".join(by_cat["c%d" % k]))
        replies[r["id"]] = r
    return cfg, inp, pr, replies, m.page_texts(dev, inp, HELD, V1)


def check_eight(m):
    cfg, inp, pr, replies, texts = many(m)
    v = m.accept(inp, pr, replies, texts, cfg)
    cut = [r for r in v["refused"] if any("limit" in x for x in r["reasons"])]
    return cfg["max_rules"] == 8 and len(v["rules"]) == 8 and len(cut) == 2 and v["enough"]


def check_reasons(m):
    dev, rep = baseline()
    inp = m.collect(dev, rep)
    pr = prompts_of(m, inp)
    bad = {"id": "rule-direction", "ok": True, "text": "CATEGORY: nonsense\nRULE: x\nSUPPORT: W1", "user_sha256": pr["prompts"][0]["user_sha256"]}
    v = m.accept(inp, pr, {bad["id"]: bad}, m.page_texts(dev, inp, HELD, V1))
    return bool(v["refused"]) and all(r["reasons"] and all(x for x in r["reasons"]) for r in v["refused"])


def check_category(m):
    v = accepted(m, GOOD, shown_category="made_up")
    w = accepted(m, GOOD, shown_category="total")                                               # on the list, not the one asked
    return refused_for(v, "config list") and refused_for(w, "not the one asked")


def check_choose_only(m):
    docs = [page(1), page(2), page(3), page(4, part="report")]
    inp = m.collect(dev_of(docs), wrong_replies(docs))
    return [i["id"] for i in inp["items"]] == ["dev-0001", "dev-0002", "dev-0003"] and inp["counts"]["documents"] == 3


RIGHT = 'CHANGE: "went up" -> "went down"\nREASON: The figures fall.\nANSWER: edit'


def check_prune(m):
    d1, d2 = page(1), page(2)
    dev = dev_of([d1, d2])
    acc = {"sha256": "a" * 64, "rules": [{"id": "R1", "category": "direction", "text": GOOD}, {"id": "R2", "category": "total", "text": "Check totals."}]}

    def row(d, name, text):
        i = "%s@%s" % (d["id"], name)
        return i, {"id": i, "ok": True, "text": text}
    rows = dict([row(d1, "all", RIGHT), row(d2, "all", RIGHT), row(d1, "minus_R1", "ANSWER: no change"), row(d2, "minus_R1", RIGHT),
                 row(d1, "minus_R2", RIGHT), row(d2, "minus_R2", RIGHT)])
    v = m.prune(acc, dev, rows)
    return [r["id"] for r in v["rules"]] == ["R1"] and [r["id"] for r in v["dropped"]] == ["R2"] and v["right_with_all"] == 2


def rules_of(n):
    return [{"id": "R%d" % k, "category": "direction", "text": "Rule %d: check the figures against the words." % k} for k in range(1, n + 1)]


def check_freeze(m):
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "rules.json"
        h = m.freeze({"rules": rules_of(3)}, out)
        side = (Path(t) / "rules.json.sha256").read_text(encoding="utf-8").split()[0]
        short = raises(lambda: m.freeze({"rules": rules_of(2)}, Path(t) / "two.json"))
        return h == sha(out.read_bytes()) == side and short


def switched(t, m, rules, h, state="on"):
    cfg = Path(t) / "form.json"
    cfg.write_text(json.dumps({"form5": state, "form5_rules": str(rules), "form5_rules_sha256": h}), encoding="utf-8")
    return cfg


def check_hash_carried(m):
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "rules.json"
        h = m.freeze({"rules": rules_of(3)}, out)
        f = m.active(switched(t, m, out, h))
        user = m.oqs.prompt_of(f, "DOC TEXT")
        return h in user and f["rules_sha256"] == h and user.endswith("DOCUMENT:\nDOC TEXT") and "Rule 2:" in user


def check_hash_held(m):
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "rules.json"
        h = m.freeze({"rules": rules_of(3)}, out)
        out.write_bytes(out.read_bytes().replace(b"Rule 2", b"Rule X"))
        return raises(lambda: m.active(switched(t, m, out, h)))


def check_ahead(m):
    f = m.form5(rules_of(3), "b" * 64)
    t = f["template"]
    base = m.oqs.form(3)["template"]
    return t.index("Rule 1:") < t.index("DOCUMENT:") and t.replace(t[t.index("Rules learned"):t.index("DOCUMENT:")], "") == base


def check_off(m):
    on, _h, _r = m.switch()
    form = m.oqs._read("prompt.json")
    shipped = m.oqs.prompts_value()["form_sha256"] == m.sha_text(json.dumps(form, sort_keys=True))
    return on is False and m.active() is None and shipped and raises(lambda: m.oqs.form(5))


def check_judges(m):
    user = m.oqs.prompt_of(m.form5(rules_of(3), "c" * 64), "A page.")
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "rules.json"
        h = m.freeze({"rules": rules_of(3)}, out)
        by_text = raises(lambda: m.refuse_rules("Judge this: Rule 2: check the figures against the words.", "judge", None, switched(t, m, out, h)))
    return raises(lambda: m.refuse_rules(user, "judge")) and not raises(lambda: m.refuse_rules("Is this reply sensible? Answer yes or no.", "judge")) and by_text


def check_checker(m):
    user = m.oqs.prompt_of(m.form5(rules_of(3), "d" * 64), "A page.")
    return (raises(lambda: m.refuse_rules(user, "checker")) and raises(lambda: m.form5(rules_of(3), "d" * 64, role="checker"))
            and raises(lambda: m.form5(rules_of(3), "d" * 64, role="judge")) and not raises(lambda: m.form5(rules_of(3), "d" * 64)))


def check_jury_wiring(m):
    user = m.guidelines.form5(rules_of(3), "e" * 64)["template"].replace("{text}", "A page.")
    ok = m.row("x.place", "Is this sensible? yes or no.", ["yes", "no"])
    return ok["id"] == "x.place" and raises(lambda: m.row("x.place", user, ["yes", "no"]))


def check_writer_rows(m):
    dev, _ = baseline(2)
    rows = m.writer_rows(dev, m.prune_variants(rules_of(3)), ["choose"])
    names = {r["id"].split("@")[1] for r in rows}
    return names == {"all", "minus_R1", "minus_R2", "minus_R3"} and all(r["rules_sha256"] in r["user"] for r in rows) and len({r["rules_sha256"] for r in rows}) == 4


def check_v1_pages(m):
    bad = accepted(m, "Say that rivers flooded the lower meadows quickly.")                    # five words of a v1-only page
    return refused_for(bad, "consecutive words") and standing(accepted(m, GOOD))


def check_v1_unreadable(m):
    dev, rep = baseline()
    inp = m.collect(dev, rep)
    cfg = copy.deepcopy(m.config())
    cfg["dev_v1"] = "output/no_such_folder/dev_batch.json"
    return refuses(m, lambda: m.page_texts(dev, inp, HELD, None, cfg)) and refuses(m, lambda: m.v1_documents(cfg, Path("no_such_v1.json")))


def check_name_start(m):
    v = accepted(m, "Harlow reports must be checked against the stated figures.", held=NAMES)
    return refused_for(v, "name") and standing(accepted(m, GOOD, held=NAMES))


def check_name_colon(m):
    return refused_for(accepted(m, "Compare statements like this: Harlow said one thing, the figures say another.", held=NAMES), "name")


def check_name_sentence_start(m):
    return refused_for(accepted(m, "Check whether Brindle contradicts the figures.", held=NAMES), "name")


def check_name_lower(m):
    return refused_for(accepted(m, "Check what harlow says against the other figures stated.", held=NAMES), "name")


def frozen_in(t, m, n=3):
    out = Path(t) / "rules.json"
    return out, m.freeze({"rules": rules_of(n)}, out)


def check_form5_edited(m):
    dev, _ = baseline(2)
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, m)
        ok = m.form5_rows(out, dev, ["choose"])
        good = len(ok) == 2 and all(h in r["user"] for r in ok)
        out.write_bytes(out.read_bytes().replace(b"Rule 2", b"Rule X"))
        return good and refuses(m, lambda: m.form5_rows(out, dev, ["choose"]))


def check_form5_needs_sha(m):
    dev, _ = baseline(2)
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, m)
        bare = Path(t) / "bare.json"                         # the same bytes with no .sha256 file beside them
        bare.write_bytes(out.read_bytes())
        return refuses(m, lambda: m.form5_rows(bare, dev, ["choose"])) and len(m.form5_rows(bare, dev, ["choose"], sha=h)) == 2


def check_form5_base(m):
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, m)
        value = json.loads(out.read_text(encoding="utf-8"))
        value["base_form_sha256"] = "0" * 64
        out.write_text(m.dump(value), encoding="utf-8", newline="\n")
        return refuses(m, lambda: m.read_rules(out, sha(out.read_bytes())))


def check_prune_report_scoring(m):
    d1, d2, d3 = page(1), page(2), page(3, part="report")
    dev = dev_of([d1, d2, d3])
    acc = {"sha256": "a" * 64, "rules": [{"id": "R1", "category": "direction", "text": GOOD}, {"id": "R2", "category": "total", "text": "Check totals."}]}
    rows = {}
    for d in (d1, d2):
        for name in ("all", "minus_R1", "minus_R2"):
            rows["%s@%s" % (d["id"], name)] = {"id": "%s@%s" % (d["id"], name), "ok": True, "text": RIGHT}
    v = m.prune(acc, dev, rows)                      # no reply of the report document is asked for
    return v["documents"] == 2 and v["right_with_all"] == 2


def check_prune_report_prompts(m):
    dev = dev_of([page(1), page(2), page(3, part="report")])
    rows = m.prune_rows(dev, rules_of(3))
    return len(rows) == 8 and not any(r["id"].startswith("dev-0003") for r in rows)


def check_real_held_out(m):
    dev, rep = baseline()
    inp = m.collect(dev, rep)
    texts = set(m.page_texts(dev, inp, None, V1))
    second = [d["text"] for d in m.oqs._read("documents_2.json")["documents"]]
    first = [d["text"] for d in m.oqs._read("documents.json")["documents"] if d["split"] == "test"]
    return len(second) == 55 and len(first) == 20 and set(second) <= texts and set(first) <= texts


def form5_on(act):
    import tier0_guidelines as real
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, real)
        old, real.FORM_CONFIG = real.FORM_CONFIG, switched(t, real, out, h)
        try:
            return act()
        finally:
            real.FORM_CONFIG = old


def stopped(m, split):
    try:
        m.prompts_value(split)
    except ValueError as exc:
        return "development halves only" in str(exc)
    return False


def check_form5_not_training(m):
    return form5_on(lambda: all(stopped(m, s) for s in (None, "training", "all"))) and bool(m.prompts_value()["prompts"])


def check_form5_not_held_out(m):
    return form5_on(lambda: all(stopped(m, s) for s in ("test", "second", "held_out")))


def check_empty_id(m):
    dev, rep = baseline()
    row = {"kind": "direction", "shown": "A training page.", "old": "a", "new": "b"}
    return (refuses(m, lambda: m.collect(dev, rep, [dict(row, id="")]))
            and refuses(m, lambda: m.collect(dev, rep, [dict(row)])) and bool(m.collect(dev, rep, [dict(row, id="l01")])["items"]))


# ---- D-1535: the operator's rules and the full-sentence candidate line --------------------------------------------------

OWN = [{"category": "direction", "text": GOOD}, {"category": "total", "text": "Check that each total follows from the parts it is made of."},
       {"category": "cross_reference", "text": "Check that a stated reference points to something that exists."}]


def operator_texts(m, held=HELD):
    dev, rep = baseline()
    return m.page_texts(dev, m.collect(dev, rep), held, V1)


def check_operator_freezes(m):
    """The operator's list is frozen like freeze does, the hash file beside it, each rule marked operator, in his order, and
    a frozen file reads back under its hash."""
    v = m.operator(OWN, operator_texts(m))
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "rules.json"
        h = m.freeze(v, out)
        side = (Path(t) / "rules.json.sha256").read_text(encoding="utf-8").split()[0]
        back = m.read_rules(out, h)
        same = h == side == sha(out.read_bytes())
    return same and [r["id"] for r in v["rules"]] == ["R1", "R2", "R3"] \
        and all(r["provenance"] == "operator" for r in back) and [r["category"] for r in back] == [o["category"] for o in OWN]


def check_line_active(m):
    """With form 5 and the line both on, the writer's template carries the line; with the line off it does not."""
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, m)
        cfg = Path(t) / "form.json"
        got = []
        for state in ("on", "off"):
            cfg.write_text(json.dumps({"form5": "on", "form5_rules": str(out), "form5_rules_sha256": h, "form5_full_sentence_line": state}), encoding="utf-8")
            got.append(LINE in m.active(cfg)["template"])
    return got == [True, False]


def check_operator_overlap(m):
    bad = [dict(OWN[0], text="Never say the count went down from nine to four.")] + OWN[1:]
    return refuses(m, lambda: m.operator(bad, operator_texts(m))) and bool(m.operator(OWN, operator_texts(m))["rules"])


def check_operator_number(m):
    texts = operator_texts(m, HELD + ["Fees were 400 pounds in May."])
    bad = [dict(OWN[0], text="Check any figure like 400 against the others.")] + OWN[1:]
    free = [dict(OWN[0], text="Check any figure like 777 against the others.")] + OWN[1:]
    return refuses(m, lambda: m.operator(bad, texts)) and bool(m.operator(free, texts)["rules"])


def check_operator_name(m):
    bad = [dict(OWN[0], text="Check each claim made by Harlow against the rest.")] + OWN[1:]
    return refuses(m, lambda: m.operator(bad, operator_texts(m))) and bool(m.operator(OWN, operator_texts(m))["rules"])


def check_operator_held_out(m):
    """A rule that copies a held-out page is refused: the held-out pages are in the index."""
    bad = [dict(OWN[0], text="Held out text about the gardens, the paths and more.")] + OWN[1:]
    return refuses(m, lambda: m.operator(bad, operator_texts(m))) and bool(m.operator(OWN, operator_texts(m, ["Other text."]))["rules"])


def check_operator_words(m):
    n25, n26 = " ".join(["check"] * 25), " ".join(["check"] * 26)
    return bool(m.operator([dict(OWN[0], text=n25)] + OWN[1:], operator_texts(m))["rules"]) \
        and refuses(m, lambda: m.operator([dict(OWN[0], text=n26)] + OWN[1:], operator_texts(m)))


def check_operator_cap(m):
    ten = [dict(OWN[k % 3], text="Check the %s claim against the rest." % WORDS[k]) for k in range(10)]
    return len(m.operator(ten, operator_texts(m))["rules"]) == 10 and refuses(m, lambda: m.operator(ten + [OWN[0]], operator_texts(m))) \
        and m.config()["operator_max_rules"] == 10


def check_operator_category(m):
    one = {"category": "made_up", "text": GOOD}
    extra = dict(OWN[0], more="x")
    return (refuses(m, lambda: m.operator([one] + OWN[1:], operator_texts(m))) and refuses(m, lambda: m.operator([extra] + OWN[1:], operator_texts(m)))
            and refuses(m, lambda: m.operator([], operator_texts(m))) and refuses(m, lambda: m.operator({"category": "total"}, operator_texts(m))))


def check_operator_no_support(m):
    """No support count: a rule with no wrong reply behind it stands, where a learned one is refused."""
    return bool(m.operator(OWN, operator_texts(m))["rules"]) and refused_for(accepted(m, GOOD, support="W1"), "fewer than")


def check_operator_read_back_cap(m):
    """A file of ten operator rules reads back; ten rules not marked operator do not."""
    ten = [dict(OWN[k % 3], text="Check the %s claim against the rest." % WORDS[k]) for k in range(10)]
    with tempfile.TemporaryDirectory() as t:
        out, plain = Path(t) / "op.json", Path(t) / "plain.json"
        h = m.freeze(m.operator(ten, operator_texts(m)), out)
        learned = m.freeze({"rules": [{"id": "R%d" % k, "category": "direction", "text": "Check %s." % WORDS[k]} for k in range(10)]}, plain)
        return len(m.read_rules(out, h)) == 10 and refuses(m, lambda: m.read_rules(plain, learned))


def check_operator_file(m):
    """The shipped operator rules: 10 rules (his eight and the three of D-1537, the house-style rule folded into the style rule), each on the config list, within the limits, and standing against every page."""
    cfg = m.config()
    items = json.loads((m.ROOT / "config" / "tier0_operator_rules.json").read_text(encoding="utf-8"))
    ids = {c["id"] for c in cfg["categories"]}
    return (len(items) == 10 and all(set(i) == {"category", "text"} and i["category"] in ids and len(i["text"].split()) <= 25 for i in items)
            and len(m.operator(items, operator_texts(m))["rules"]) == 10)


LINE = "Always give the full corrected sentence."


def line_cfg(t, state):
    path = Path(t) / ("line_%s.json" % state)
    path.write_text(json.dumps({"form5_full_sentence_line": state}), encoding="utf-8")
    return path


def check_line_off(m):
    """The full-sentence line is off as shipped, on only when the file says on, and any other value is refused; off, a
    form 5 prompt holds no such line."""
    with tempfile.TemporaryDirectory() as t:
        on, off, bad = line_cfg(t, "on"), Path(t) / "off.json", line_cfg(t, "maybe")
        bad = Path(bad)
        off.write_text(json.dumps({"form5_full_sentence_line": "off"}), encoding="utf-8")
        got = (m.full_sentence_line(on), m.full_sentence_line(off), m.full_sentence_line())
        refused = refuses(m, lambda: m.full_sentence_line(bad))
    plain = m.oqs.prompt_of(m.form5(rules_of(3), "b" * 64), "A page.")
    return got == (LINE, None, None) and refused and LINE not in plain


def check_line_in_form5(m):
    """On, the line stands after the hash line and before the document, outside the rules; the rules hash is the same."""
    h = "b" * 64
    user = m.oqs.prompt_of(m.form5(rules_of(3), h, line=LINE), "A page.")
    plain = m.form5(rules_of(3), h)
    return user.index(h) < user.index(LINE) < user.index("DOCUMENT:") and "3. Rule 3" in user and plain["rules_sha256"] == h \
        and m.form5(rules_of(3), h, line=LINE)["rules_sha256"] == h and plain["full_sentence_line"] is False


def check_line_reaches_rows(m):
    """The prompt builder for a frozen file puts the line in only while the switch is on; the pruning prompts never hold it."""
    dev, _ = baseline(2)
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, m)
        saved = m.FORM_CONFIG
        try:
            m.FORM_CONFIG = line_cfg(t, "on")
            on = m.form5_rows(out, dev, ["choose"])
            m.FORM_CONFIG = line_cfg(t, "off")
            off = m.form5_rows(out, dev, ["choose"])
        finally:
            m.FORM_CONFIG = saved
    prune = m.prune_rows(dev, rules_of(3))
    return all(LINE in r["user"] and r["full_sentence_line"] for r in on) and not any(LINE in r["user"] for r in off + prune)


LINE2 = "Change nothing unless it is clearly wrong."


def check_first_line_reaches(m):
    """Turning form5_change_nothing_line on puts the line in the writer's template (active) and in the prompt rows of a frozen
    file (form5_rows); off, in neither."""
    dev, _ = baseline(2)
    with tempfile.TemporaryDirectory() as t:
        out, h = frozen_in(t, m)
        got, rows, saved = [], [], m.FORM_CONFIG
        try:
            for state in ("on", "off"):
                cfg = Path(t) / ("first_%s.json" % state)
                cfg.write_text(json.dumps({"form5": "on", "form5_rules": str(out), "form5_rules_sha256": h,
                                           "form5_change_nothing_line": state}), encoding="utf-8")
                got.append(LINE2 in m.active(cfg)["template"])
                m.FORM_CONFIG = cfg
                rows.append(m.form5_rows(out, dev, ["choose"]))
        finally:
            m.FORM_CONFIG = saved
    on, off = rows
    return (got == [True, False] and all(LINE2 in r["user"] and r["change_nothing_line"] for r in on)
            and not any(LINE2 in r["user"] or r["change_nothing_line"] for r in off))


def check_line_not_judges(m):
    user = m.oqs.prompt_of(m.form5(rules_of(3), "c" * 64, line=LINE), "A page.")
    return raises(lambda: m.refuse_rules("Judge this reply. " + LINE, "judge")) and raises(lambda: m.refuse_rules(user, "checker"))


CHECKS = [
    ("a rule that stands is kept with its support", G, check_good, None, None),
    ("a rule sharing 5 consecutive words with a page is refused", G, check_overlap,
     'if any(tuple(w[i:i + cfg["overlap_run"]]) in runs for i in range(len(w) - cfg["overlap_run"] + 1)):', "if False:"),
    ("a number from a page is refused", G, check_number, 'if [x for x in w if any(c.isdigit() for c in x) and x in vocab]:', "if False:"),
    ("a name from a page is refused, a weekday is not one", G, check_name, "if (set(w) & names) - allowed:", "if False:"),
    ("a rule with one wrong reply behind it is refused", G, check_single_support, 'if len(support) < cfg["min_support"]:', "if False:"),
    ("an id beginning t or u is refused", G, check_initials, "need(str(ident)[:1]", "need(True or str(ident)[:1]"),
    ("at most 25 words", G, check_words, 'if len(text.split()) > cfg["max_words"]:', "if False:"),
    ("at most 8 rules", G, check_eight, 'good = good[:cfg["max_rules"]]', "good = good"),
    ("every refusal carries its reason", G, check_reasons, '"text": rule, "reasons": why})', '"text": rule, "reasons": []})'),
    ("the category must be on the list and the one asked", G, check_category, "if cat not in order:", "if False:"),
    ("only the choose half is collected", G, check_choose_only, 'if d["part"] != half:', "if False:"),
    ("a rule whose removal does not lower right is dropped", G, check_prune, "(kept if without < base else dropped)", "(kept if True else dropped)"),
    ("freeze writes the hash and refuses below 3 rules", G, check_freeze, 'need(len(rules) >= cfg["min_rules_to_freeze"],', "need(True,"),
    ("the frozen hash is carried into the form 5 prompt", G, check_hash_carried, ', "%s %s" % (f["hash_label"], rules_sha)]', "]"),
    ("a rules file that does not hash to its name is refused", G, check_hash_held, "need(sha_bytes(data) == expect_sha,", "need(True,"),
    ("the rules stand ahead of the document in form 3's own words", G, check_ahead, "block + f[\"anchor\"]", "f[\"anchor\"] + block"),
    ("form 5 is off as shipped", G, check_off, 'state = v.get("form5", "off")', 'state = "on"'),
    ("the judges never see the rules (the guard)", G, check_judges, "need(not seen,", "need(True,"),
    ("the checker never sees the rules, form 5 is the writer's only", G, check_checker,
     'need(role not in cfg["form5"]["roles_never"] and role == "writer",', "need(True,"),
    ("the judges' prompt builder calls the guard", J, check_jury_wiring, 'guidelines.refuse_rules(user, "judge")', "pass"),
    ("the pruning prompts each carry their own rules hash", G, check_writer_rows,
     'sha = sha_bytes(rules_bytes(rules, cfg, base))', 'sha = "0" * 64'),
    ("development set v1 pages are in the index", G, check_v1_pages, 'for d in (*dev["documents"], *v1) for x', 'for d in (*dev["documents"],) for x'),
    ("development set v1 unreadable is refused", G, check_v1_unreadable, 'raise Refused("development set v1 cannot be read', 'return []; raise Refused("development set v1 cannot be read'),
    ("a name at the start of a rule is refused", G, check_name_start, "if (set(w) & names) - allowed:", "if (set(w[1:]) & names) - allowed:"),
    ("a name after a colon is refused", G, check_name_colon, "if (set(w) & names) - allowed:", 'if (set(words_of(re.sub(r":\\s*\\w+", ":", text))) & names) - allowed:'),
    ("a name only at a sentence start on the pages is refused", G, check_name_sentence_start,
     "if len(x) >= 2 and x[0].isupper():", 'if len(x) >= 2 and x[0].isupper() and not re.search(r"(?:^|[.!?]\\s+)" + x + r"\\b", t):'),
    ("a lower-case use of a name is refused", G, check_name_lower, "if (set(w) & names) - allowed:",
     'if ({x.casefold() for x in re.findall(r"\\w+", text) if x[0].isupper()} & names) - allowed:'),
    ("an edited rules file is refused on the form 5 prompt path", G, check_form5_edited, "need(sha_bytes(data) == expect_sha,", "need(True,"),
    ("form 5 prompts need the .sha256 file or --sha", G, check_form5_needs_sha, 'need(side.is_file(), "no SHA-256', 'need(True, "no SHA-256'),
    ("rules frozen against another form 3 are refused", G, check_form5_base, 'need(value.get("base_form_sha256") ==', 'need(True or value.get("base_form_sha256") =='),
    ("report-half pages are not scored in pruning", G, check_prune_report_scoring, 'docs = [d for d in dev["documents"] if d["part"] == half]', 'docs = list(dev["documents"])'),
    ("report-half pages are not in the pruning prompts", G, check_prune_report_prompts, 'writer_rows(dev, prune_variants(rules), ["choose"], cfg)', 'writer_rows(dev, prune_variants(rules), ["choose", "report"], cfg)'),
    ("the real held-out load holds both batches", G, check_real_held_out, 'oqs.documents("held_out")', 'oqs.documents("test")'),
    ("form 5 never reaches a training build", "output_quality_set", check_form5_not_training, "if tier0_guidelines.active() is not None:", "if False:"),
    ("form 5 never reaches a held-out build", "output_quality_set", check_form5_not_held_out, "if tier0_guidelines.active() is not None:", "if False:"),
    ("operator rules are frozen with their provenance", G, check_operator_freezes, '"category": it["category"], "text": it["text"], "provenance": cfg["operator_provenance"]}', '"category": it["category"], "text": it["text"]}'),
    ("the provenance is in the frozen bytes", G, check_operator_freezes, '"text", "provenance") if k in r}', '"text") if k in r}'),
    ("operator rules go through the page refusals", G, check_operator_overlap, 'refused += ["rule %d: %s" % (n, why) for why in problems_of(cfg, it["text"], index)]', "pass"),
    ("an operator rule sharing 5 words with a page is refused", G, check_operator_overlap,
     'if any(tuple(w[i:i + cfg["overlap_run"]]) in runs for i in range(len(w) - cfg["overlap_run"] + 1)):', "if False:"),
    ("an operator rule with a number from a page is refused", G, check_operator_number, 'if [x for x in w if any(c.isdigit() for c in x) and x in vocab]:', "if False:"),
    ("an operator rule with a name from a page is refused", G, check_operator_name, "if (set(w) & names) - allowed:", "if False:"),
    ("an operator rule is checked against the held-out pages", G, check_operator_held_out, "index, ids, refused = page_index(texts, cfg[\"overlap_run\"]),", "index, ids, refused = page_index([], cfg[\"overlap_run\"]),"),
    ("an operator rule of over 25 words is refused", G, check_operator_words, 'if len(text.split()) > cfg["max_words"]:', "if False:"),
    ("at most 10 operator rules", G, check_operator_cap, 'need(len(items) <= cfg["operator_max_rules"],', "need(True,"),
    ("an operator rule names a category of the config", G, check_operator_category, 'elif it["category"] not in ids:', "elif False:"),
    ("an operator rule is an object of a category and a text", G, check_operator_category, 'set(it) == {"category", "text"} and ', ""),
    ("an empty operator list is refused", G, check_operator_category, "need(isinstance(items, list) and items,", "need(True,"),
    ("operator rules need no support", G, check_operator_no_support, None, None),
    ("ten operator rules read back, ten learned ones do not", G, check_operator_read_back_cap, 'limit = cfg["operator_max_rules"] if by_operator else cfg["max_rules"]', 'limit = cfg["max_rules"]'),
    ("the shipped operator rules stand against every page", G, check_operator_file, None, None),
    ("the full-sentence line is off as shipped", G, check_line_off, 'return cfg["form5"]["candidate_lines"]["full_sentence"] if state == "on" else None', 'return cfg["form5"]["candidate_lines"]["full_sentence"] if True else None'),
    ("a switch value other than on or off is refused", G, check_line_off, 'need(state in ("off", "on"), "form5_full_sentence_line is off or on, not %r" % (state,))', "pass"),
    ("the line stands after the hash line, outside the rules", G, check_line_in_form5, '("\\n" + line if line else "")', '""'),
    ("the prompt builder takes the line from the switch", G, check_line_reaches_rows, 'line=full_sentence_line(cfg=cfg), first=change_nothing_line(cfg=cfg))', "line=None)"),
    ("the writer's template takes the line from the switch", G, check_line_active, 'form5(got[0], got[1], line=full_sentence_line(path), first=change_nothing_line(path))', "form5(got[0], got[1])"),
    ("the first line reaches the writer's template", G, check_first_line_reaches, "form5(got[0], got[1], line=full_sentence_line(path), first=change_nothing_line(path))", "form5(got[0], got[1], line=full_sentence_line(path))"),
    ("the first line reaches the prompt rows of a frozen file", G, check_first_line_reaches, ", first=change_nothing_line(cfg=cfg))", ")"),
    ("the judges and the checker never see the line", G, check_line_not_judges, 'if any(x in prompt for x in cfg["form5"]["candidate_lines"].values()):', "if False:"),
    ("an empty id is refused", G, check_empty_id, 'need(str(ident).strip() != "", "refused: an empty id (no row of the training side may go without its id)")', "pass"),
]


def main():
    results = []
    for name, module, check, old, new in CHECKS:
        try:
            results.append((name, bool(check(fresh(module)))))
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        if old is None:
            continue
        try:
            mutant = fresh(module, old, new)                    # a target that no longer matches is a failure, not a pass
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
