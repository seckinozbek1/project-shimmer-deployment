#!/usr/bin/env python3
"""Executed proofs of the Tier 0 development set and its probe (tier0_dev_set.py, rp_probe.py, pod_probe.py,
probe_ask.py, tier0_probe_score.py): invented pages, invented replies and a stand-in model, no network, no RunPod call,
no model.

    py -3.12 -X utf8 tools/tier0_dev_checks.py

Every check passes as built and fails with its one rule taken out of the source (output_quality_checks.fresh). The
invented pages are output_quality_ogl_checks.py's fixtures and never data.
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
from output_quality_checks import fresh  # noqa: E402
import output_quality_ogl as ogl  # noqa: E402
import output_quality_ogl_checks as oc  # noqa: E402
import tier0_dev_set as real_dev  # noqa: E402

DEV = dict(real_dev.settings(), documents_most=16, pages_most=40)
NONE_DOC = "ANSWER: no change"


def stops(act, why):
    try:
        act()
    except (SystemExit, Exception) as exc:  # noqa: BLE001 - the tools refuse with their own Refused classes
        return why in str(exc)
    return False


def sha(b):
    return hashlib.sha256(b).hexdigest()


def groups_of(extra_training=()):
    """Known groups made of invented pages: the set (pages 1000 on), batch 1 (pages 2000 on), training rows."""
    set_docs = [{"id": d["id"], "text": d["text"], "source": d["source"]} for d in oc.held(3)]
    b1 = [{"id": "b1:%d" % i, "text": ogl.document_of(oc.page(2000 + i)["blocks"], oc.CFG),
           "source": {"url": oc.page(2000 + i)["url"]}} for i in range(3)]
    rows = [{"id": "tr:%d" % n, "text": t, "source": {"url": ""}} for n, t in enumerate(["filler words only here", *extra_training])]
    return {"set": set_docs, "ogl_batch_1": b1, "training_rows": rows}


def sources(n=24, start=0, more=()):
    s = oc.sources(n, start)
    s["pages"] += list(more)
    return s


def built(m=real_dev, groups=None, src=None, dev=None):
    return m.build(src or sources(), dev or DEV, groups or groups_of(), today="2026-12-12")


# ---- the development set ----------------------------------------------------------------------------------------

def check_fetch_skips_known(m):
    """A drawn page whose URL is known is never fetched; the others are."""
    cfg = dict(m.ogl_cfg(DEV), draw={"detailed_guide": 2})
    a, b = "/guidance/known-one", "/guidance/fresh-one"
    search = "https://www.gov.uk/api/search.json?filter_content_store_document_type=detailed_guide&count=0"
    listing = {"results": [{"link": a}, {"link": b}]}
    answers = {search: json.dumps({"total": 21})}
    for start in range(1):
        answers["https://www.gov.uk/api/search.json?filter_content_store_document_type=detailed_guide&count=20&start=%d"
                "&fields=link&order=-public_timestamp" % start] = json.dumps(listing)
    item = {"title": "t", "details": {"body": "".join("<p>%s</p>" % p for p in oc.page(5)["blocks"][1:])}}
    answers["https://www.gov.uk/api/content" + b] = json.dumps(item)
    answers["https://www.gov.uk" + b] = "<footer>All content is available under the Open Government License v3.0, except where otherwise stated</footer>"
    with tempfile.TemporaryDirectory() as t:
        c, asked = oc.client(ogl, t, answers)
        got = m.fetch(t, DEV, {"https://www.gov.uk" + a}, cfg=cfg, client=c, today="2026-12-12", emit=lambda *x: None)
    return not any(a in u for u in asked) and [p["url"] for p in got["pages"]] == ["https://www.gov.uk" + b] \
        and got["known_not_fetched"] == 1


def check_overlap_words(m):
    """A dev document sharing twelve words in a row of its shown text with a training row is counted."""
    d = {"id": "dev-0001", "url": "https://www.gov.uk/x", "text": "a b c", "shown": " ".join("w%d" % i for i in range(20))}
    g = {"training_rows": [{"id": "r", "text": " ".join("w%d" % i for i in range(5, 17)), "source": {"url": ""}}]}
    proof = m.overlap([d], g, 12)
    return proof["training_rows"]["by_words"] == 1 and not m.proven(proof) and m.proven(m.overlap([d], {"training_rows": [
        {"id": "r", "text": " ".join("w%d" % i for i in range(5, 16)), "source": {"url": ""}}]}, 12))


def check_overlap_url(m):
    d = {"id": "dev-0001", "url": "https://www.gov.uk/x/", "text": "a", "shown": "a"}
    return m.overlap([d], {"ogl_batch_1": [{"id": "b", "text": "z", "source": {"url": "https://www.gov.uk/x"}}]}, 12)[
        "ogl_batch_1"]["by_url"] == 1


def check_split_stratified(m):
    docs = [{"id": "dev-%04d" % i, "fault": None if i % 4 == 0 else {"kind": "x"}} for i in range(40)]
    split = m.split_of(docs, 7, 0.5)
    clean = [d["id"] for d in docs if d["fault"] is None]
    again = m.split_of(docs, 7, 0.5)
    return len(split) == 40 and sum(split[i] == "choose" for i in clean) == 5 \
        and sum(v == "choose" for v in split.values()) == 20 and split == again and split != m.split_of(docs, 8, 0.5)


def check_build(m):
    """About a quarter clean, at most documents_most, renamed, each in one part, the overlap proven, the batch whole."""
    known = groups_of()
    src = sources(30)
    src["pages"].insert(0, dict(oc.page(2001), url="https://www.gov.uk/guidance/elsewhere"))   # batch 1's text, first
    value, man = built(m, known, src)
    docs = value["documents"]
    clean = sum(d["fault"] is None for d in docs)
    ogl.check_batch(value, real_dev.held_of(known))
    return len(docs) == DEV["documents_most"] and clean == round(len(docs) * DEV["clean_share"]) \
        and [d["id"] for d in docs] == ["dev-%04d" % i for i in range(1, len(docs) + 1)] \
        and {d["part"] for d in docs} == {"choose", "report"} and man["overlap"]["proven"] \
        and all(v["by_url"] == 0 and v["by_words"] == 0 for v in man["overlap"]["groups"].values()) \
        and "https://www.gov.uk/guidance/elsewhere" not in {d["url"] for d in docs} \
        and all(d["license"] and d["fetched"] for d in docs) and man["seed"] == DEV["seed"]


def check_training_text_held(m):
    """A page whose document is in a training row (read from a rows file and a training file, as the prompt holds it)
    is never in the set; its provenance URL is known."""
    text = ogl.document_of(oc.page(3)["blocks"], oc.CFG)
    template = m.oqs._read("prompt.json")["template"]
    g = groups_of()
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "b1.json").write_text(json.dumps({"documents": [{"id": "ogl-0001", "url": "https://www.gov.uk/b1", "text": "b one",
                                                               "shown": "b one"}]}), encoding="utf-8")
        (t / "rows.jsonl").write_text(json.dumps({"id": "ogl-0009", "user": template.replace("{text}", text)}) + "\n", encoding="utf-8")
        (t / "training.json").write_text(json.dumps({"rows": [{"id": "r1", "user": template.replace("{text}", "other words")}]}),
                                         encoding="utf-8")
        (t / "prov.json").write_text(json.dumps({"rows": [{"id": "ogl-0009", "url": "https://www.gov.uk/row-page"}]}), encoding="utf-8")
        known = m.known_groups(t / "b1.json", [t / "rows.jsonl", t / "training.json"], [t / "prov.json"], set_docs=[
            {"id": d["id"], "text": d["text"], "source": d["source"]} for d in g["set"]])
    value, _man = built(m, known)
    return all(d["text"] != text for d in value["documents"]) and "https://www.gov.uk/row-page" in m.known_urls(known) \
        and any(d["text"] == text for d in built(m, groups_of())[0]["documents"])


def check_document_in(m):
    template = m.oqs._read("prompt.json")["template"]
    return m.document_in(template.replace("{text}", "THE DOC"), template) == "THE DOC"


# ---- v2 (D-1493) -------------------------------------------------------------------------------------------------

V2 = real_dev.settings(real_dev.ROOT / "config" / "tier0_dev_v2.json")


def check_v2_cfg(m):
    """v2's plant config carries its kinds, the more kinds' words, Markdown, the window, the balance and the body
    types; v1's carries none of them."""
    two, one = m.ogl_cfg(V2), m.ogl_cfg(DEV)
    return two["fault_kinds"] == V2["fault_kinds"] and two["markdown"] is True and two["balance"] is True \
        and two["window"] == "sites" and set(two["more"]["kinds"]) <= set(V2["fault_kinds"]) and two["body_types"] \
        and ogl.named_kinds(two) == V2["fault_kinds"] \
        and ogl.kind_list(two) == [k for k in V2["fault_kinds"] if k not in ("modal", "cross_reference")] and not any(k in one for k in (*m.PLANT_KEYS, "more")) \
        and ogl.kind_list(one) == list(oc.CFG["faults"])


def check_known_batch(m):
    """An earlier development batch named is a known group: a page of it is held apart by its URL and its words."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        p = oc.page(4)
        text = ogl.document_of(p["blocks"], oc.CFG)
        (t / "b1.json").write_text(json.dumps({"documents": [{"id": "ogl-0001", "url": "https://www.gov.uk/b1", "text": "b one",
                                                               "shown": "b one"}]}), encoding="utf-8")
        (t / "rows.jsonl").write_text(json.dumps({"id": "r", "user": "some words"}) + "\n", encoding="utf-8")
        (t / "prov.json").write_text(json.dumps({"rows": [{"id": "r", "url": ""}]}), encoding="utf-8")
        (t / "v1.json").write_text(json.dumps({"documents": [{"id": "dev-0001", "url": p["url"], "text": text, "shown": text}]}),
                                   encoding="utf-8")
        g = groups_of()
        known = m.known_groups(t / "b1.json", [t / "rows.jsonl"], [t / "prov.json"], set_docs=g["set"], batches=[t / "v1.json"])
    value, man = built(m, known)
    return "dev_batch_1" in known and p["url"] in m.known_urls(known) and all(d["url"] != p["url"] for d in value["documents"]) \
        and man["overlap"]["groups"]["dev_batch_1"]["by_words"] == 0


def check_per_kind_least(m):
    """per_kind_least: the plant takes more pages until every kind has that many keyed faulty documents, or all pages
    are used; the kinds still short are named in the manifest."""
    cfg = dict(oc.MORE_CFG, balance=True, clean_share=0.25, seed=5)
    cfg["fault_kinds"] = ["word_twice", "spelling", "direction", "weekday"]
    src = {"schema": ogl.SOURCES_SCHEMA, "pages": [oc.page(i) for i in range(30)] + [oc.rich_page(100 + i) for i in range(30)]}
    value, used = m.plant_most(src, cfg, oc.HELD, 10, 4)
    got = m.by_kind(value["documents"])
    return used > 10 and all(got.get(k, 0) >= 4 for k in cfg["fault_kinds"]) and used < len(src["pages"])


def check_known_batch_named(m):
    """A set whose config asks for it is refused when no earlier development batch is named."""
    import contextlib
    with tempfile.TemporaryDirectory() as t:
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = m.main(["build", "--sources", str(Path(t) / "s.json"), "--out", t, "--training", "x.jsonl",
                           "--provenance", "p.json", "--config", str(real_dev.ROOT / "config" / "tier0_dev_v2.json")])
    return code == 2 and "name it with --known-batch" in said.getvalue()


# ---- the pod --------------------------------------------------------------------------------------------------

class Backend:
    """A stand-in model: P(change) by the prompt's own number, a change reply on even prompts."""

    def __init__(self, fail=False):
        self.fail = fail

    def count_prompt(self, s, u):
        return 10

    def max_context(self):
        return 100000

    def choose(self, s, u, answers):
        if self.fail:
            raise RuntimeError("cuda gone")
        p = int(u[-1]) / 10
        return {"decision": {"answers": [dict(a, probability=x, token_id=n) for n, (a, x) in enumerate(zip(answers, (p, 1 - p)))],
                             "declared_mass": 0.9, "undeclared_top": None}}

    def generate(self, s, u, n):
        return {"text": 'CHANGE: "a" -> "b"\nANSWER: edit' if int(u[-1]) % 2 == 0 else NONE_DOC, "output_tokens": 5, "payload": u}


def probe_value(n=4, arms=("before", "trial")):
    prompts = [{"id": "dev-%04d" % i, "split": "development", "user": "doc %d" % i, "max_new_tokens": 64} for i in range(n)]
    for p in prompts:
        p["user_sha256"] = hashlib.sha256(p["user"].encode()).hexdigest()
    return {"prompts": prompts, "arms": [{"name": a, "adapter": None} for a in arms], "asked_by": len(arms),
            "answers": real_dev.settings()["probe"]["answers"], "forced_prefix": "CHANGE:"}


def run_arm(m, backend, value=None):
    value = value or probe_value()
    said, forced = [], []
    with tempfile.TemporaryDirectory() as t:
        m.probe_arm("trial", backend, value, t, lambda u, pre, n: forced.append(u) or {"text": pre + ' "a" -> "b"', "output_tokens": 3},
                    emit=lambda line, flush=True: said.append(line))
        rows = [json.loads(x) for x in (Path(t) / "probes.jsonl").read_text(encoding="utf-8").splitlines()]
    return rows, said, forced


def check_probe_rows(m):
    rows, said, forced = run_arm(m, Backend())
    return len(rows) == 4 == len(said) and all(s.startswith("SHIMMER_ITEM ") for s in said) \
        and [r["probe"]["p_change"] for r in rows] == [0.0, 0.1, 0.2, 0.3] \
        and forced == ["doc 1", "doc 3"] and rows[1]["forced"]["text"].startswith("CHANGE:") and rows[0]["forced"] is None \
        and [r["id"] for r in rows] == ["dev-%04d.trial" % i for i in range(4)] and rows[2]["starts"] == "change"


def check_failed_prompt(m):
    rows, said, _f = run_arm(m, Backend(fail=True))
    return len(rows) == 4 == len(said) and all(not r["ok"] and r["error"].startswith("RuntimeError") for r in rows)


def check_no_mistral(m):
    v = probe_value()
    ok = m.check_value(copy.deepcopy(v)) is not None
    v["arms"][1]["adapter"] = {"base": "mistralai/Mistral-Small"}
    return ok and stops(lambda: m.check_value(v), "Mistral")


def check_answers_declared(m):
    v = probe_value()
    v["answers"] = list(reversed(v["answers"]))
    return stops(lambda: m.check_value(v), "not the declared")


def check_start_surfaces(m):
    answers = real_dev.settings()["probe"]["answers"]
    other = [{"label": "change", "surface": "EDIT:"}, {"label": "no change", "surface": "KEEP"}]
    return m.start_of('CHANGE: "a" -> "b"', answers) == "change" and m.start_of(NONE_DOC, answers) == "no change" \
        and m.start_of("ANSWER: edit", answers) == "other" and m.start_of("EDIT: x", other) == "change" \
        and m.start_of('CHANGE: "a"', other) == "other"


def check_lay_arms(m):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        store, package, run = t / "vol" / "light" / "frozen", t / "pkg", t / "run"
        store.mkdir(parents=True)
        (package / "input").mkdir(parents=True)
        w, c = b"weights", b"{}"
        (store / sha(w)).write_bytes(w)
        (store / sha(c)).write_bytes(c)
        v = {"arms": [{"name": "before", "adapter": None},
                      {"name": "trial", "adapter": {"weights_sha256": sha(w), "config_sha256": sha(c)}}]}
        (package / "input" / "prompts.json").write_text(json.dumps(v), encoding="utf-8")
        m.lay_arms(run, package, t / "vol")
        good = (run / "adapters" / "trial" / "adapter_model.safetensors").read_bytes() == w \
            and not (run / "adapters" / "before").exists()
        (store / sha(c)).write_bytes(b"tampered")
        bad = stops(lambda: m.lay_arms(t / "run2", package, t / "vol"), "not the one named")
    return good and bad


# ---- the laptop's job steps -------------------------------------------------------------------------------------

def result_dir(t, weights=b"w-bytes", config=b"c-bytes", named=None):
    d = Path(t) / "launch"
    (d / "training" / "adapter").mkdir(parents=True)
    (d / "training" / "adapter" / "adapter_model.safetensors").write_bytes(weights)
    (d / "training" / "adapter" / "adapter_config.json").write_bytes(config)
    named = named or {"adapter_model.safetensors": sha(b"w-bytes"), "adapter_config.json": sha(b"c-bytes")}
    (d / "RESULT.json").write_text(json.dumps({"exit_code": 0, "why": None, "launch_id": "L", "files": {
        "training/adapter/" + k: {"sha256": v} for k, v in named.items()}}), encoding="utf-8")
    (d / "training" / "result.json").write_text(json.dumps({"adapter": {
        "weights_sha256": named["adapter_model.safetensors"], "config_sha256": named["adapter_config.json"]}}), encoding="utf-8")
    return d


def check_adapter_held(m):
    with tempfile.TemporaryDirectory() as t:
        got, files = m.adapter_of(result_dir(t))
        good = got["weights_sha256"] == sha(b"w-bytes") and len(files) == 2
    with tempfile.TemporaryDirectory() as t:
        bad = stops(lambda: m.adapter_of(result_dir(t, weights=b"other")), "not the file named")
    return good and bad


def dev_batch():
    value, _man = built()
    return value


def check_prompts_no_key(m):
    dev = dev_batch()
    v = m.prompts_value(dev, made=[{"name": "before", "adapter": None}])
    faulty = [d for d in dev["documents"] if d["fault"]]
    users = {p["id"]: p["user"] for p in v["prompts"]}
    form = m.t0.oq._read("prompt.json")
    return all(users[d["id"]] == form["template"].replace("{text}", d["shown"]) for d in dev["documents"]) \
        and all(d["text"] not in users[d["id"]] for d in faulty) and "fault" not in json.dumps(v["prompts"]) \
        and v["dev_sha256"] == dev["sha256"] and v["asked_by"] == 1


def check_estimate(m):
    figures = {"setup": 300.0, "change": 8.0, "other": 2.0, "other_share": 0.5}
    minutes, parts = m.estimate(100, read=lambda path: figures)
    per = m.PROBE_SECONDS + 0.5 * 8.0 + 0.5 * (2.0 + 8.0)
    want = -(-((per * 100 * 3 + 300 + m.LOAD_SECONDS * 2) * 1.5) // 60) + 10
    return minutes == want and parts["seconds_a_prompt"]["trial"] == round(per, 2)


def check_cap(m):
    return m.over_cap({"cost_cap_usd": 1.0}) is None and m.over_cap({"cost_cap_usd": 1.01}) is not None


def check_same_card(m):
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "prompts.json").write_text(json.dumps({"prompts": []}), encoding="utf-8")
        a = types.SimpleNamespace(what="pick", work=t, same_card_as="tier0-train-2", minutes=None)
        return stops(lambda: m.run(a, None), "held to the BEFORE launch")


# ---- the score --------------------------------------------------------------------------------------------------

def change_text(d):
    return 'CHANGE: "%s" -> "%s"\nANSWER: edit' % (d["fault"]["old"], d["fault"]["new"]) if d["fault"] else \
        'CHANGE: "%s" -> "%s"\nANSWER: edit' % (d["shown"].split()[0], d["shown"].split()[0].upper())


def row(d, arm, text, starts, p, forced=None, **kw):
    return dict({"id": d["id"] + "." + arm, "item": d["id"], "arm": arm, "user_sha256": "u" + d["id"], "text": text, "ok": True,
                 "error": "", "starts": starts, "forced": forced, "probe": {"p_change": p, "declared_mass": 0.9}}, **kw)


def score_case():
    """The fixture batch, its two parts made to differ. BEFORE: on the choose part a change everywhere (right on every
    faulty document), on the report part no change everywhere. The trial: no change greedily, its forced changes right;
    P(change) on the choose part 0.7 faulty and 0.3 clean, on the report part 0.95 faulty and 0.9 clean."""
    dev = dev_batch()
    prompts = {"dev_sha256": dev["sha256"], "arms": [{"name": "before"}, {"name": "trial"}],
               "answers": real_dev.settings()["probe"]["answers"],
               "prompts": [{"id": d["id"], "user_sha256": "u" + d["id"]} for d in dev["documents"]]}
    rows = []
    for d in dev["documents"]:
        choose = d["part"] == "choose"
        rows.append(row(d, "before", change_text(d) if choose else NONE_DOC, "change" if choose else "no change", 0.9))
        p = (0.7 if d["fault"] else 0.3) if choose else (0.95 if d["fault"] else 0.9)
        rows.append(row(d, "trial", NONE_DOC, "no change", p, {"text": change_text(d)}))
    return dev, prompts, rows


def check_threshold_rule(m):
    """The t chosen on the choose part alone (0.5: the middle of the right ones), BEFORE's floor from the choose part,
    the change kept only at p >= t, the figures and the stop rule from the report part."""
    dev, prompts, rows = score_case()
    v = m.report(dev, prompts, rows)
    trial, before = v["arms"]["trial"], v["arms"]["before"]
    rep = [d for d in dev["documents"] if d["part"] == "report"]
    faulty = sum(d["fault"] is not None for d in rep)
    chose = [d for d in dev["documents"] if d["part"] == "choose"]
    return trial["chosen_t"] == 0.5 and v["before_fault_fixed_on_choose"] == sum(d["fault"] is not None for d in chose) \
        and trial["report"]["chosen"]["right"]["passed"] == faulty and trial["report"]["chosen"]["fault_fixed"]["passed"] == faulty \
        and before["report"]["greedy"]["right"]["passed"] == len(rep) - faulty \
        and before["report"]["greedy"]["fault_fixed"]["passed"] == 0 \
        and v["stop_rule"]["shown_by"] == ["trial"] and trial["auroc_report"]["value"] == 1.0


def check_reply_rules_in_report(m):
    """Each arm of the probe scorer's report names the switch and carries the reply rule counts of its greedy replies (D-1535)."""
    dev, prompts, rows = score_case()
    v = m.report(dev, prompts, rows)
    got = v["arms"]["trial"]["reply_rules"]
    return got["switch"] in ("on", "off") and {"no_change_pair", "reason_quotes_absent", "flagged_no_new_words"} <= set(got) \
        and "reply rules" in "\n".join(m.lines(v))


def check_failed_rows(m):
    """A failed row is unreadable at every t and counted by its reason; a refused answer pair stops the scoring."""
    dev, prompts, rows = score_case()
    i = next(n for n, r in enumerate(rows) if r["arm"] == "trial" and r["item"] in {
        d["id"] for d in dev["documents"] if d["part"] == "report" and d["fault"]})
    rows[i] = dict(rows[i], ok=False, error="RuntimeError: cuda gone")
    v = m.report(dev, prompts, rows)
    trial = v["arms"]["trial"]
    rep = [d for d in dev["documents"] if d["part"] == "report"]
    good = trial["failed_by_reason"] == {"RuntimeError": 1} and \
        trial["report"]["chosen"]["right"]["passed"] == sum(d["fault"] is not None for d in rep) - 1
    rows[i] = dict(rows[i], error="ChoiceRefused: answers 'change' and 'no change' share their first token")
    return good and stops(lambda: m.report(dev, prompts, rows), "refused the answer pair")


def check_answer_edit_counted(m):
    dev, prompts, rows = score_case()
    i = next(n for n, r in enumerate(rows) if r["arm"] == "trial")
    rows[i] = dict(rows[i], text="ANSWER: edit", starts="no change")
    v = m.report(dev, prompts, rows)
    return v["arms"]["trial"]["answer_edit_starts"] == 1 and v["arms"]["before"]["answer_edit_starts"] == 0 \
        and "ANSWER: edit" in v["contrast"]


def repeated_case():
    """A document whose planted word ("are" for "is") stands four times: the fault is the third place."""
    return {"id": "dev-0001", "text": "They are here. We are there. It is late now, and you are not.",
            "shown": "They are here. We are there. It are late now, and you are not.",
            "fault": {"kind": "agreement", "old": "are", "new": "is"}}


def check_place_from_difference(m):
    d = repeated_case()
    doc, faults = m.key_of(d)
    at = d["shown"].index("It are") + len("It ")
    return m.place(d) == (at, at + 3) and faults[0]["start"] <= at and at + 3 <= faults[0]["end"] \
        and m.oqs.fixed(doc, faults[0], d["text"]) and not m.oqs.fixed(doc, faults[0], d["shown"])


def check_unkeyed(m):
    """A document whose fixed passage stands again later: the input copied would read as the fault put right at every
    width, so its key is refused and the set leaves it out, counted."""
    s = "The office must keep the records of every payment made by the applicant before the end of the month."
    bad = s.replace("keep the records", "keep the the records")
    d = {"id": "ogl-0001", "text": " ".join([s, s, s]), "shown": " ".join([bad, s, s]),
         "fault": {"kind": "word_twice", "old": "the the", "new": "the"}}
    fine = dict(d, id="ogl-0002", text=s + " Then it ends here today.", shown=bad + " Then it ends here today.")
    v = m.keyed({"documents": [d, fine], "refused": {}})
    return stops(lambda: m.key_of(d), "reads as the fault put right") and [x["id"] for x in v["documents"]] == ["ogl-0002"] \
        and v["refused"] == {m.UNKEYED: 1}


def real_batch():
    import rp_probe
    path = rp_probe.home("output/tier0_dev/dev_batch.json")
    if not path.is_file():
        raise SystemExit("the real development batch is not on this laptop: %s" % path)
    return json.loads(path.read_text(encoding="utf-8"))


def check_real_batch_key(m):
    """On the real batch: every fault placed where text and shown differ (words repeated elsewhere, as in dev-0058 and
    dev-0093, included), the input copied unchanged fixes no fault (dev-0084 included), and the planted fix fixes each."""
    dev = real_batch()
    oqs = m.oqs
    for d in dev["documents"]:
        doc, faults = m.key_of(d)
        if not faults:
            continue
        if oqs.score_reply(doc, oqs.COPY, faults)[0]["fault_fixed"] != 0:
            return False
        fixed = oqs.oq.apply(doc["text"], [{"id": "0", "start": faults[0]["start"], "end": faults[0]["end"], "old": faults[0]["find"],
                                         "new": faults[0]["accept"][0]}])
        if fixed != d["text"] or not oqs.fixed(doc, faults[0], d["text"]):
            return False
    repeated = [d["id"] for d in dev["documents"] if d["fault"] and d["shown"].count(d["fault"]["old"]) > 1]
    return len(repeated) >= 2


def check_floor(m):
    """A t that fixes fewer faults than BEFORE on the choose part is never chosen, whatever its right."""
    sweep = {t: {"right": {"passed": 9 if t == 0.9 else 5}, "fault_fixed": {"passed": 1 if t == 0.9 else 4}} for t in m.THRESHOLDS}
    return m.choose(sweep, 3) != 0.9 and m.choose(sweep, 5) is None


def check_report_part_only(m):
    dev, prompts, rows = score_case()
    v = m.report(dev, prompts, rows)
    rep = [d for d in dev["documents"] if d["part"] == "report"]
    g = v["arms"]["before"]["report"]["greedy"]
    return g["right"]["of"] == len(rep) and g["fault_fixed"]["of"] == sum(d["fault"] is not None for d in rep) \
        and v["parts"]["report"] == len(rep) and g["right"]["low"] <= g["right"]["share"] <= g["right"]["high"]


def check_reply_of_other_prompt(m):
    dev, prompts, rows = score_case()
    rows[0]["user_sha256"] = "other"
    return stops(lambda: m.report(dev, prompts, rows), "a reply to another prompt")


def check_auroc(m):
    return m.auroc([0.9, 0.5], [0.5, 0.1]) == (1 + 1 + 0.5 + 1) / 4 and m.auroc([0.2], [0.8]) == 0.0


def check_forced_below(m):
    """Under a low t the forced change of a greedy no-change reply is the reply."""
    row = {"starts": "no change", "text": NONE_DOC, "forced": {"text": "CHANGE: x"}}
    return m.change_reply(row) == "CHANGE: x" and m.change_reply(dict(row, starts="change", text="CHANGE: y")) == "CHANGE: y"


D, RP, PP, PA, S = "tier0_dev_set", "rp_probe", "pod_probe", "probe_ask", "tier0_probe_score"
CHECKS = [
    ("the probe report carries the reply rule counts", check_reply_rules_in_report, S, '"reply_rules": oqs.reply_rule_counts(', '"reply_rules_off": oqs.reply_rule_counts('),
    ("a known page is never fetched", check_fetch_skips_known, D, "if norm(GOV + path) in urls:", "if False:"),
    ("twelve words in a row of the shown text", check_overlap_words, D, "(ogl.shingles(d[\"text\"], run) | ogl.shingles(d[\"shown\"], run)) & words",
     "ogl.shingles(d[\"text\"], run) & words"),
    ("a known source URL", check_overlap_url, D, '"by_url": sum(norm(d["url"]) in urls for d in docs),', '"by_url": 0,'),
    ("the split is stratified and seeded", check_split_stratified, D, 'if (d["fault"] is None) == clean),', "if clean),"),
    ("the set's size, share, names, parts and proof", check_build, D, "if (short <= 0 and not lacking) or n >= len(pages):", "if True:"),
    ("a training row's document is held apart", check_training_text_held, D, '"text": document_in(r["user"], template),', '"text": "x",'),
    ("a training prompt's document", check_document_in, D, "return user[len(head):] if user.startswith(head) else user", "return user"),
    ("forced only where the greedy reply is no change", check_probe_rows, PA, "if start_of(text, value['answers']) != CHANGE:", "if True:"),
    ("a failed prompt is a row", check_failed_prompt, PA, "except (RuntimeError, ValueError) as exc:", "except ZeroDivisionError as exc:"),
    ("no Mistral-family model", check_no_mistral, PA, "if NEVER.search(json.dumps(value['arms'])):", "if False:"),
    ("the two declared answers", check_answers_declared, PA, "if labels != [CHANGE, NO_CHANGE] or", "if"),
    ("adapters laid out and held to their SHA-256", check_lay_arms, PP,
     "t0.lr.refuse(t0.lr.sha_file(home / name) == sha,", "t0.lr.refuse(True,"),
    ("an adapter held to its RESULT.json", check_adapter_held, RP, "t0.model.need(path.is_file() and t0.work.sha(path.read_bytes()) == named,",
     "t0.model.need(True,"),
    ("the prompts carry the shown text, never the key", check_prompts_no_key, RP, "user = t0.oq.prompt_of(form, d['shown'])",
     "user = t0.oq.prompt_of(form, d['text'])"),
    ("minutes from measured times", check_estimate, RP, "+ m['other_share'] * (m['other'] + change)", "+ m['other_share'] * m['other']"),
    ("the cap is at most the probe's", check_cap, RP, "return None if spec['cost_cap_usd'] <= most else", "return None if True else"),
    ("the card of the BEFORE launch", check_same_card, RP, "t0.model.need(getattr(a, 'same_card_as', None) == cfg['same_card_as'],",
     "t0.model.need(True,"),
    ("the threshold rule and the stop rule", check_threshold_rule, S,
     "return min(fit, key=lambda t: (-sweep[t][\"right\"][\"passed\"], -sweep[t][\"fault_fixed\"][\"passed\"], abs(t - 0.5), t))",
     "return min(fit)"),
    ("the sweep reads the choose part alone", check_threshold_rule, S,
     "sweep = {t: counts([s.at(arm, i, t) for i in ids[CHOOSE]]) for t in THRESHOLDS}",
     "sweep = {t: counts([s.at(arm, i, t) for i in ids[REPORT]]) for t in THRESHOLDS}"),
    ("BEFORE's floor from the choose part alone", check_threshold_rule, S,
     'floor = counts([s.at(BEFORE, i, None) for i in ids[CHOOSE]])', 'floor = counts([s.at(BEFORE, i, None) for i in ids[REPORT]])'),
    ("a change kept only at p >= t", check_threshold_rule, S, '"change" if p >= t and', '"change" if p < t and'),
    ("a failed row is unreadable and counted", check_failed_rows, S, 'return self.of(arm, i, "failed")', "pass"),
    ("a refused answer pair stops the scoring", check_failed_rows, S, 'need(not str(r.get("error") or "").startswith(REFUSED_PAIR),',
     "need(True,"),
    ("greedy replies beginning ANSWER: edit counted", check_answer_edit_counted, S, "startswith(edit_surface)", 'startswith("\\x00")'),
    ("the fault's place from where text and shown differ", check_place_from_difference, D,
     "at = [i for i in range(len(shown)) if shown.startswith(old, i) and shown[:i] + new + shown[i + len(old):] == text]",
     "at = [shown.index(old)]"),
    ("the real batch: every fault at its place, the copy fixing none", check_real_batch_key, D,
     "at = [i for i in range(len(shown)) if shown.startswith(old, i) and shown[:i] + new + shown[i + len(old):] == text]",
     "at = [shown.index(old)]"),
    ("the input copied never reads as a fix: such a document is refused", check_unkeyed, D,
     'if oqs.score_reply(doc, oqs.COPY, [f])[0]["fault_fixed"] == 0:', "if True:"),
    ("a reply's start read from the declared surfaces", check_start_surfaces, PA, "if head.startswith(a['surface']):",
     "if head.startswith(a['label'].upper()):"),
    ("never under BEFORE's fault_fixed", check_floor, S, 'fit = [t for t in THRESHOLDS if sweep[t]["fault_fixed"]["passed"] >= floor]',
     "fit = list(THRESHOLDS)"),
    ("figures on the report part only", check_report_part_only, S, "here = {i: s.at(arm, i, th) for i in ids[REPORT]}",
     "here = {i: s.at(arm, i, th) for i in ids[REPORT] + ids[CHOOSE]}"),
    ("a reply to another prompt", check_reply_of_other_prompt, S, 'need(asked.get(r["item"]) == r["user_sha256"],', "need(True,"),
    ("v2 carries its plant settings, v1 none", check_v2_cfg, D, "cfg.update({k: dev[k] for k in PLANT_KEYS if k in dev})", "pass"),
    ("an earlier development batch is held apart", check_known_batch, D, "for n, path in enumerate(batches, 1):",
     "for n, path in enumerate((), 1):"),
    ("pages until every kind has its least", check_per_kind_least, D, "if (short <= 0 and not lacking) or n >= len(pages):",
     "if short <= 0 or n >= len(pages):"),
    ("v2 needs the earlier batch named", check_known_batch_named, D,
     'need(not dev.get("known_batches_least") or len(o.known_batch) >= dev["known_batches_least"],', "need(True,"),
    ("AUROC with ties a half", check_auroc, S, "+ 0.5 * (p == q)", "+ 0"),
    ("the forced change below the arm's choice", check_forced_below, S, 'return (row.get("forced") or {}).get("text")', "return row[\"text\"]"),
]


def main():
    results = []
    for name, check, module, old, new in CHECKS:
        try:
            results.append((name, bool(check(fresh(module)))))
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        try:
            got = bool(check(fresh(module, old, new)))
        except (Exception, SystemExit) as exc:  # noqa: BLE001 - with its rule out a check may crash; that is no pass
            got = False
            print("with '%s' taken out: %s: %s" % (name, type(exc).__name__, exc))
        results.append((name + ": fails with the rule taken out", not got))
    for name, ok in results:
        if not ok:
            print("FAIL " + name)
    bad = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
