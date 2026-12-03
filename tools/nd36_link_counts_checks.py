#!/usr/bin/env python3
"""Fixture checks of tools/nd36_link_counts.py (D-1305, G-1341 and G-1343). Python only, on invented items built
here and in tools/neg_position_checks_checks.py; no real item, key or reply, no model, nothing launched. Every file
is written to a temporary folder outside the repository.

Proofs: the known sample reads to its declared counts; a wrong declared count stops main with EXIT_READING and no
figures; main counts the sample files, prints counts only (no id or text) and leaves its inputs unchanged; a
prompts file that is not the answers' own is refused, and so is --out inside the repository; an answers file made
by neg_advisor.answers_from_texts with position_checks on (the real saved shape) is counted as worked out by hand;
benchmark/baselines/neg_position_block_coherent.json differs from the pinned block texts in own and no_own only,
and with it as the block (config built in memory from the pinned attempt 3 base variant) the new sentences reach the
system advice prompt and not B1's; its texts equal those of neg_position_block_links.json (C1's copy, only the note
differs) and the coherent variant's advice.position_block (neg_advisor_prompt_att3base_coherent.json).
Neutralised (each must fail, then restored and passing): passages taken from every article, every party's
positions taken as own, the other-article flag off, the article derivation off, the reading check off, the block file
swapped for the pinned one, the links file swapped for the pinned one.

    py -3.12 -X utf8 tools/nd36_link_counts_checks.py
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "tools"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import nd36_link_counts as lc  # noqa: E402
import neg_advisor as na  # noqa: E402
import neg_position_checks as npc  # noqa: E402
import neg_position_checks_checks as pcc  # noqa: E402

RESULTS = []
COHERENT_BLOCK = ROOT / "benchmark" / "baselines" / "neg_position_block_coherent.json"
LINKS_BLOCK = ROOT / "benchmark" / "baselines" / "neg_position_block_links.json"
COHERENT_VARIANT = ROOT / "benchmark" / "baselines" / "neg_advisor_prompt_att3base_coherent.json"
OWN_ASK = "in this proposal's \"reasons\" put one of these POS- ids and the PAR- id of the passage of its article"
NO_OWN_ASK = "in its \"reasons\" put the PAR- id of the passage of its article your advice rests on"


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))


@contextlib.contextmanager
def patched(module, name, value):
    old = getattr(module, name)
    setattr(module, name, value)
    try:
        yield
    finally:
        setattr(module, name, old)


def write_pair(tmp, prompts, answers, link=True):
    pp = Path(tmp) / "prompts.json"
    pp.write_text(json.dumps(prompts), encoding="utf-8")
    answers = dict(answers, prompts_sha256=hashlib.sha256(pp.read_bytes()).hexdigest() if link else "0" * 64)
    ap = Path(tmp) / "answers.json"
    ap.write_text(json.dumps(answers), encoding="utf-8")
    return pp, ap


def run_main(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = lc.main([str(a) for a in argv])
    return code, buf.getvalue()


def no_ids(text):
    return not any(t in text for t in ("POS-", "PAR-", "P-A", "ALPHA", "BETA", "sample-1", "fix-1"))


def proofs():
    del RESULTS[:]
    check("sample: the known sample reads to its declared counts", lc.reading_check() == [], lc.reading_check())
    bad = copy.deepcopy(lc.SAMPLE_EXPECTED)
    bad["system_advice"]["all_three"] += 1
    check("sample: a wrong declared count is found", lc.reading_check(bad) == ["system_advice.all_three"],
          lc.reading_check(bad))
    with tempfile.TemporaryDirectory() as tmp:
        prompts, answers = lc.sample_files()
        pp, ap = write_pair(tmp, prompts, answers)
        before = (pp.read_bytes(), ap.read_bytes())
        with patched(lc, "SAMPLE_EXPECTED", bad):
            code, text = run_main(["--prompts", pp, "--answers", ap])
        check("main: a wrong declared sample count stops with EXIT_READING and no figures",
              code == lc.EXIT_READING and "{" not in text and "pieces" not in text, (code, text))
        code, text = run_main(["--prompts", pp, "--answers", ap, "--out", Path(tmp) / "counts.json"])
        got = json.loads(text) if code == 0 else {}
        check("main: the sample files are counted, counts only, written outside the repository",
              code == 0 and got.get("counts") == lc.SAMPLE_EXPECTED and got.get("article_source") == lc.ARTICLE_SOURCE
              and no_ids(text) and json.loads((Path(tmp) / "counts.json").read_text(encoding="utf-8")) == got,
              (code, text[:200]))
        check("main: the inputs are left byte for byte", (pp.read_bytes(), ap.read_bytes()) == before)
        code, text = run_main(["--prompts", pp, "--answers", ap, "--out", ROOT / "output" / "nd36_counts.json"])
        check("main: --out inside the repository is refused", code == lc.EXIT_INPUT
              and not (ROOT / "output" / "nd36_counts.json").exists(), (code, text))
        pp2, ap2 = write_pair(Path(tmp), prompts, answers, link=False)
        code, text = run_main(["--prompts", pp2, "--answers", ap2])
        check("main: an answers file not made from this prompts file is refused", code == lc.EXIT_INPUT, (code, text))

    # the real saved shape: neg_advisor.answers_from_texts with position_checks on (attempt 3 base variant)
    cfg = pcc.on_config()
    item = pcc.fixture_item()
    prompt = {"prompt_id": "a1", "group": "system_advice", "form": "advice", "item_id": "fix-1", "item": item}
    value = {"config": cfg, "prompts": [prompt]}
    ans = na.answers_from_texts(value, {"a1": pcc.text_of(pcc.clean_reply())})
    got = lc.counts({"prompts": [prompt]}, ans).get("system_advice", {})
    want = dict(lc._zero(), advice_rows=1, answered_rows=1, pieces=3, article_derived=3, own_available=2,
                own_pos_cited=2, article_par_cited=1, all_three=1)
    check("answers_from_texts: a reply in the runner's saved shape is counted as worked out by hand", got == want,
          got)

    # the coherent block file: the pinned texts with own and no_own replaced, nothing else; its sentences reach the
    # system advice prompt and not B1's (the config built here in memory, as the coherent variant declares it)
    texts = npc.block_texts(COHERENT_BLOCK)
    pinned = npc.block_texts()
    check("block file: the coherent texts are the pinned ones with only own and no_own changed, carrying the asks",
          {k for k in pinned if pinned[k] != texts[k]} == {"own", "no_own"} and OWN_ASK in texts["own"]
          and NO_OWN_ASK in texts["no_own"] and OWN_ASK not in pinned["own"], texts)
    coherent = copy.deepcopy(cfg)
    coherent["advice"][npc.BLOCK_KEY] = dict(texts)
    coherent = na.check_decoding(coherent)
    on = na.render_advice(coherent, item, None, "system_advice")
    b1 = na.render_advice(coherent, item, None, "b1")
    check("prompt: the system advice prompt shows the own ask under P-A1-1 and the no_own ask under P-A1-2",
          ("P-A1-1 (A1):\n  " + texts["own"]) in on and ("P-A1-2 (A1):\n  " + texts["no_own"]) in on
          and on.count(OWN_ASK) == 2 and on.count(NO_OWN_ASK) == 1)
    check("prompt: B1's prompt carries neither ask", OWN_ASK not in b1 and NO_OWN_ASK not in b1)
    # the two block files of the coherent step (this D-1305 file and C1's neg_position_block_links.json, read by the
    # coherent variant) hold the same texts, and the variant's advice.position_block is exactly those texts
    links = npc.block_texts(LINKS_BLOCK)
    variant = json.loads(COHERENT_VARIANT.read_text(encoding="utf-8"))
    check("block file: the texts equal the links block's and the coherent variant's advice.position_block",
          texts == links and variant["advice"][npc.BLOCK_KEY] == links, sorted(k for k in links if texts.get(k) != links[k]))
    return list(RESULTS)


def failed(results):
    return [r for r in results if not r[1]]


def _all_passages(item):
    arts, unplaced = _REAL_PASSAGES(item)
    every = set().union(*arts.values()) if arts else set()
    return {a: set(every) for a in arts}, unplaced


_REAL_PASSAGES = lc.passages_by_article


def neutralised():
    cases = [
        ("passages taken from every article", lambda: patched(lc, "passages_by_article", _all_passages)),
        ("every party's positions taken as own", lambda: patched(
            lc, "own_ids", lambda item, art, n: {p["id"] for p in item["positions"] if npc.position_applies(p, art, n)})),
        ("other-article flag off", lambda: patched(lc, "passages_by_article", _no_other)),
        ("article derivation off", lambda: patched(lc, "article_of", lambda item: {})),
        ("reading check off", lambda: patched(lc, "reading_check", lambda expected=None: [])),
        ("block file swapped for the pinned one", lambda: patched(
            sys.modules[__name__], "COHERENT_BLOCK", npc.BLOCK_FILE)),
        ("links file swapped for the pinned one", lambda: patched(
            sys.modules[__name__], "LINKS_BLOCK", npc.BLOCK_FILE)),
    ]
    out = []
    for name, make in cases:
        with make():
            try:
                bad = failed(proofs())
            except Exception as exc:  # a neutralised piece may also raise: that is a failure too
                bad = [("raised", False, type(exc).__name__)]
        out.append((name, bool(bad)))
    return out


def _no_other(item):
    """Neutralisation helper: the passage map still answers each article's own passages, but its walk over the
    other articles yields nothing, so no other-article passage is ever flagged."""
    arts, unplaced = _REAL_PASSAGES(item)
    return _FlagOff(arts), unplaced


class _FlagOff(dict):
    def items(self):
        return iter(())


def main(argv=None):
    results = proofs()
    for name, ok, detail in results:
        print("%s %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  %s" % (detail,)))
    neut = neutralised()
    for name, tripped in neut:
        print("%s neutralised: %s" % ("PASS" if tripped else "FAIL", name))
    restored = failed(proofs())
    print("%s restored and passing" % ("PASS" if not restored else "FAIL"))
    ok = not failed(results) and all(t for _n, t in neut) and not restored
    print("nd36_link_counts_checks: %d checks, %d neutralisations: %s" % (len(results), len(neut), "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
