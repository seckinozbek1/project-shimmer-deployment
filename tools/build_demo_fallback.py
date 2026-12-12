"""Build the FALLBACK demo package (D-1563): a folder that opens from file:// with no network and no model.

    py -3.12 -X utf8 tools/build_demo_fallback.py --out <folder>

It is DEMO-A (tools/build_demo.py) plus a landing page: the saved demonstration cases (scripts/fixtures/demo,
invented cases), a review page, and the negotiation advice page rendered by scripts/neg_advice_assemble.py and
scripts/neg_advice_docx.py from a saved advice answer of the committed fixture. Every page and advice file opens with
the label that the material is invented, recorded, and made with no model call. Nothing here runs a pipeline, calls a
model or reads a held-out item: the inputs are saved files only. The second case of build_demo.py is labelled there
as a real public text; here it is invented, so the built demo page is relabelled (no organisation named). The finished
folder is scanned, text and the XML inside .docx files, for locked or held-out ids (counts only).

What it writes: index.html (landing, every text inlined, no script, no link to the web), demo/ (the DEMO-A folder),
advice/ (advice.md, advice_MODEL_ONLY.md, advice.docx), README.md. Two builds are byte-identical except the two Word
copies (docx_builder stamps a time inside one part).
"""
import argparse
import html
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))

import build_demo  # noqa: E402

FIXTURE = ROOT / "scripts" / "fixtures" / "demo"
CASES = {"synthetic": "demo_water_accord", "public": "demo_clean_rivers_resolution"}
BANNER = "Recorded showing. No model call. No network. Everything on this page was saved earlier."
LABEL = "Invented test material. Recorded showing, no model call."
_ID = r"(?<![A-Za-z0-9])(?:t(?:0[1-9]|1[0-9]|20)|u(?:0[1-9]|[1-4][0-9]|5[0-5])|l(?:0[1-9]|1[0-9]|20))"
TOKEN = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")
# The invented documents' own unit labels (u01-share, u02-article-2-annual-share ...) are the only ids with a hyphen
# that may stand: they are read from the committed fixture documents (_allowed_unit_labels), never typed here.
REMOTE = re.compile(r"""(?:https?:)?//[A-Za-z0-9.-]+\.[A-Za-z]{2,}|<script[^>]*\ssrc=|<link[^>]*\shref=["']?https?:|fetch\(|XMLHttpRequest""", re.I)
# Words no part of the package may carry: the invented cases are not a text of any organisation (D-1563 check).
BANNED_ORGANISATION = ("United Nations", "UN text", "BM ", "Birleşmiş")
# Internal codes and jargon the landing page must not show (plain words only).
BANNED_JARGON = ("CONV-", "conv-a", "REF-", "review_data", "PRACTICE_AUDITOR", "no_conflict", "persona", "promoted",
                 "POS-", "P-A", "on_record", "NEG_", ".json", "(required)", "]: ?", "[u0")
SAMPLE_AUTHOR = "Recorded sample (invented, no model call)"
TEXT_SUFFIXES = (".html", ".md", ".txt", ".json", ".bat", ".sh")
OFFICE_SUFFIXES = (".docx",)

README = """# Fallback demo package

A recorded showing of Shimmer for the AI Negotiation Forum Exhibit Hall demo. It works with no network, no model, no
key and no installation. Nothing in it runs Shimmer: every screen is a saved file.

All of the material is INVENTED test material (two made-up cases and one made-up advice answer). It is not a real
document of any organisation or state, not a measured result and not benchmark evidence.

## How to open it

Double-click `index.html` (or `demo/open_demo.bat` on Windows, `demo/open_demo.sh` on macOS or Linux). It opens from
`file://`; the pages make no request and carry a Content Security Policy that forbids one.

## What it shows

1. `index.html`: the landing page, with the review of a document (what was found, in plain words) and the
   negotiation advice for one side. Both state: recorded showing, no model call.
2. `demo/index.html`: the case browser: two invented cases, rounds side by side, what changed, findings, positions,
   downloads. English and Turkish.
3. `advice/advice.md`, `advice/advice_MODEL_ONLY.md`, `advice/advice.docx`: the negotiation advice, rendered from a
   saved invented advice answer. The Word file has real tracked changes and margin comments only where the invented
   answer's quote was found word for word in the text. Its comment author reads "Recorded sample (invented, no model
   call)".

## Saved, and rendered

- Saved, byte for byte: the review files under `demo/files/` (`review_findings.md`, `document_summary.md`,
  `tracked_changes.docx` and the like) are copies of the files the saved fixture runs wrote.
- Rendered by Python from saved records, with no model: every page of `demo/index.html` and `index.html`, and the
  advice Markdown and Word files. Each carries the label "%(label)s" at its start.
- Invented: the cases and the advice answer (committed fixture, `scripts/fixtures/demo` and
  `scripts/neg_advice_docx_checks.py`). No held-out, locked or test-side item is in the folder.
- Anything a model wrote in a saved record carries the mark that it is not promoted and not checked by Python.

Rebuild: `py -3.12 -X utf8 tools/build_demo_fallback.py --out <folder>`.
""" % {"label": LABEL}

DEMO_README = """Shimmer demo (fallback package): recorded showing, invented test material
=====================================================================

%(label)s

Open index.html in a web browser (on Windows, double-click open_demo.bat). It shows the saved results of two
invented demonstration cases. They are not benchmark evidence and not real documents of any organisation. Nothing
runs: no model, no internet connection, no key and no password. The page makes no request of any kind; the files
under files/ are copies of what the saved runs wrote.

Shimmer demosu (yedek paket): kayıtlı gösterim, uydurma deneme malzemesi
=====================================================================

Uydurma deneme malzemesi. Kayıtlı gösterim, model çağrısı yok.

index.html dosyasını bir web tarayıcısında aç (Windows'ta open_demo.bat dosyasına çift tıkla). Sayfa iki uydurma
gösterim örneğinin kayıtlı sonuçlarını gösterir. Bunlar kıyaslama kanıtı değildir ve hiçbir kurumun gerçek belgesi
değildir. Hiçbir şey çalışmaz: model, internet bağlantısı, anahtar ya da parola kullanılmaz. Sayfa hiçbir istek
yapmaz; files/ altındaki dosyalar kayıtlı çalıştırmaların yazdıklarının kopyalarıdır.
""" % {"label": LABEL}

# build_demo.py's labels for its second case kind speak of a real public text; in the fallback the case is invented,
# so the built demo page is relabelled here (English and Turkish), each replacement required to apply.
RELABEL = (
    ("Public UN text", "Second invented case"),
    ("Kamuya açık BM metni", "İkinci uydurma örnek"),
    ("A real public United Nations draft and its revision.",
     "Made up for this demonstration. No real text, organisation or state is meant."),
    ("Kamuya açık gerçek bir Birleşmiş Milletler taslağı ve gözden geçirilmiş metni.",
     "Bu gösterim için uydurulmuştur. Gerçek bir metin, kurum ya da devlet kastedilmemiştir."),
    (": one synthetic, one a public UN text.", ": both are made up."),
    (": biri kurgusal, biri kamuya açık bir BM metni.", ": ikisi de uydurmadır."),
)

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shimmer fallback demo</title>
<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:60rem;margin:0 auto;padding:1rem 1rem 3rem;background:#fff;color:#111}
.banner{background:#fff3cd;color:#111;border:1px solid #c9a227;padding:.6rem 1rem;font-weight:600;position:sticky;top:0}
nav a{margin-right:1rem} pre{white-space:pre-wrap;background:#f5f5f5;padding:1rem;border-radius:6px;overflow-x:auto}
.card{border:1px solid #bbb;border-radius:6px;padding:.4rem 1rem;margin:.8rem 0}
.mark{font-style:italic}
h2{margin-top:2.2rem;border-bottom:1px solid #ccc}
@media(prefers-color-scheme:dark){body{background:#161616;color:#eee}pre{background:#252525}.card{border-color:#555}}
</style></head><body>
<p class="banner">%(banner)s</p>
<h1>Shimmer: fallback demo</h1>
<p>%(label)s The cases and the advice answer are made up for this demonstration. They are not a measured result.</p>
<nav><a href="#review">Review</a><a href="#advice">Negotiation advice</a><a href="demo/index.html">Case browser (English and Turkish)</a><a href="advice/advice.docx">Advice as a Word file</a></nav>
<h2 id="review">1. Review of a document</h2>
<p>%(label)s Saved review of an invented accord. What the computer checked comes first; anything a model wrote is marked apart.</p>
<h3>The document as given</h3><pre>%(document)s</pre>
<h3>Found by computation from the document's own figures and the rules</h3>
%(found)s
<h3>Written by a model: not checked by anyone</h3>
%(model)s
<h2 id="advice">2. Negotiation advice for one side</h2>
<p>%(label)s Advice for one side of an invented negotiation, round 2. Every suggestion comes from an invented answer; none was checked against anyone's real interest. The Word file shows each suggested wording as a tracked change.</p>
%(advice)s
<p>The full advice is in <a href="advice/advice.md">advice/advice.md</a>.</p>
</body></html>
"""

STANCE = {"counter": "Counter-proposal", "accept": "Accept as written", "reject": "Reject"}


def _fixture_cases():
    return {kind: {"rounds": FIXTURE / "runs" / (name + "_rounds"), "review": FIXTURE / "runs" / (name + "_review"),
                   "documents": FIXTURE / "documents" / name} for kind, name in CASES.items()}


def _sample_reply(fx):
    """The fixture's invented advice answer with two awkward lines made plain: no 'persona' in a reason, and the quote
    that was written not to be found replaced by a sentence that is in the text (so both counters show)."""
    reply = fx.good_reply()
    entries = reply["proposals"]
    entries["P-A1-1"]["rationale"] = "Reporting every six months is more than this side said it could manage in round one."
    entries["P-A2-1"]["basis_quote"] = fx.PROPOSAL_2
    entries["P-A2-1"]["rationale"] = "A jointly held fund is easier for both sides to accept."
    return reply


def _label_docx(path):
    """The advice Word file, relabelled in place: a first paragraph saying invented, recorded, no model call, and the
    comment and change author a recorded sample, never a live model. Then the source record's hash is renewed, so
    the demo build still holds the draft to the bytes its record describes."""
    import neg_advice_docx
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        members = [(i, z.read(i.filename)) for i in z.infolist()]
    out = []
    for info, data in members:
        if info.filename in ("word/document.xml", "word/comments.xml"):
            text = data.decode("utf-8").replace("Shimmer / NEG_ADVISOR", SAMPLE_AUTHOR)
            text = text.replace('w:initials="AD"', 'w:initials="RS"')
            if info.filename == "word/document.xml":
                para = '<w:p><w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r></w:p>' % html.escape(LABEL)
                if text.count("<w:body>") != 1:
                    raise build_demo.Refused("refused: the advice Word file has no single w:body to label")
                text = text.replace("<w:body>", "<w:body>" + para, 1)
            data = text.encode("utf-8")
        out.append((info, data))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in out:
            z.writestr(zipfile.ZipInfo(info.filename, date_time=(2026, 12, 12, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    side = neg_advice_docx.sidecar_path(path)
    record = json.loads(side.read_text(encoding="utf-8"))
    record["docx_sha256"] = neg_advice_docx._sha(path)
    side.write_text(json.dumps(record, indent=1, sort_keys=True), encoding="utf-8", newline="\n")


def _advice_files(tmp, item_id):
    import neg_advice_docx
    import neg_advice_docx_checks as fx
    import neg_advice_assemble as na
    reply = _sample_reply(fx)
    prompts, answers = fx.fixture_files(tmp, item_id=item_id, reply=reply)
    docx = tmp / "negotiation_advice.docx"
    neg_advice_docx.render_files(prompts, answers, item_id, docx)
    _label_docx(docx)
    config, prompt, row = neg_advice_docx.advice_inputs(json.loads(prompts.read_text(encoding="utf-8")),
                                                        json.loads(answers.read_text(encoding="utf-8")), item_id,
                                                        neg_advice_docx.DEFAULT_GROUP)
    record = na.assemble(config, prompt, row)
    label = "> %s\n\n" % LABEL
    props = {p["id"]: p["text"] for a in prompt["item"]["articles"] for p in a["proposals"]}
    return docx, label + na.render_md(record), label + na.render_model_only_md(record), reply, props


def _plain_place(slug):
    """'u02-article-2-annual-share' -> 'Article 2 annual share'."""
    words = re.sub(r"^u\d+-", "", slug).replace("-", " ")
    return words[:1].upper() + words[1:]


def _cards(items):
    return "\n".join('<div class="card">%s</div>' % "".join("<p>%s</p>" % i for i in c) for c in items) or "<p>None.</p>"


def _review_blocks(data):
    found, model = [], []
    for a in data.get("amendments") or []:
        why = re.sub(r"\s*\(rule [^)]*\)", "", str(a.get("comment") or ""))
        found.append(["<strong>%s</strong>" % html.escape(_plain_place(str(a.get("location") or ""))),
                      "Text: %s" % html.escape(str(a.get("original_text") or "")), html.escape(why)])
    for f in data.get("model_findings_not_promoted") or []:
        model.append(["<strong>%s</strong>" % html.escape(_plain_place(str(f.get("unit_id") or ""))),
                      '<span class="mark">A model wrote this. Nobody has checked it, and it is not one of the '
                      'checked findings.</span>',
                      "The model wrote: %s" % html.escape(str(f.get("explanation") or ""))])
    return _cards(found), _cards(model)


def _advice_cards(reply, props):
    cards = []
    for pid, text in props.items():
        entry = (reply.get("proposals") or {}).get(pid)
        if not entry:
            cards.append(["Proposal: %s" % html.escape(text), "No advice was written for this one."])
            continue
        card = ["Proposal: %s" % html.escape(text),
                "Advice: <strong>%s</strong>" % STANCE.get(entry.get("stance"), "Not stated")]
        if entry.get("wording"):
            card.append("Suggested wording: %s" % html.escape(entry["wording"]))
        if entry.get("rationale"):
            card.append("Reason: %s" % html.escape(entry["rationale"]))
        cards.append(card)
    return _cards(cards)


def _allowed_unit_labels():
    """The unit labels of the committed fixture documents, as the pipeline's own splitter makes them."""
    import pairing_map
    import text_extract
    labels = set()
    for folder in CASES.values():
        for path in sorted((FIXTURE / "documents" / folder).iterdir()):
            if path.is_file() and path.suffix.lower() in build_demo.DOCUMENT_SUFFIXES:
                for unit in pairing_map.split_units(text_extract.extract_text(path), document_id=path.stem):
                    labels.add(str(unit["unit_id"]).lower())
    return labels


def _texts(folder):
    """(name, text, is_office) for every text file and every XML part of a .docx under `folder`."""
    for p in sorted(Path(folder).rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lower() in TEXT_SUFFIXES:
            yield p, p.read_text(encoding="utf-8", errors="replace"), False
        elif p.suffix.lower() in OFFICE_SUFFIXES:
            with zipfile.ZipFile(p) as z:
                for name in sorted(z.namelist()):
                    if name.endswith((".xml", ".rels")):
                        yield "%s!%s" % (p, name), z.read(name).decode("utf-8", errors="replace"), True


def held_out_hits(text, allowed):
    """Every held-out id, bare or with a hyphen tail (t07-a), except a unit label of the invented documents."""
    n = 0
    for m in re.finditer(_ID, text, re.I):
        token = TOKEN.match(text, m.start()).group(0).lower()
        if "-" in token and token in allowed:
            continue
        if re.match(r"(?![A-Za-z0-9])", text[m.end():]) is not None:
            n += 1
    return n


def scan(folder):
    """Counts only: files read, held-out id hits, remote references, banned organisation words, invented unit labels."""
    allowed = _allowed_unit_labels()
    files = held = remote = banned = labels = 0
    for _name, text, office in _texts(folder):
        files += 1
        held += held_out_hits(text, allowed)
        labels += sum(1 for m in re.finditer(_ID, text, re.I)
                      if TOKEN.match(text, m.start()).group(0).lower() in allowed)
        banned += sum(text.count(w) for w in BANNED_ORGANISATION)
        remote += len(re.findall(r'TargetMode="External"', text)) if office else len(REMOTE.findall(text))
    return {"files_read": files, "held_out_id_hits": held, "remote_references": remote,
            "banned_organisation_words": banned, "unit_labels_of_invented_documents": labels}


def label_problems(folder):
    """Pages and advice files without the label (the Word files' body and author included): a list of names."""
    folder = Path(folder)
    missing = []
    landing = (folder / "index.html").read_text(encoding="utf-8")
    if "Recorded showing. No model call." not in landing or LABEL not in landing:
        missing.append("index.html")
    demo = (folder / "demo" / "index.html").read_text(encoding="utf-8")
    if "invented test material" not in demo or "No model" not in demo:
        missing.append("demo/index.html")
    for name in ("advice/advice.md", "advice/advice_MODEL_ONLY.md"):
        if not (folder / name).read_text(encoding="utf-8").startswith("> " + LABEL):
            missing.append(name)
    for name in ("advice/advice.docx", "demo/files/synthetic/advice/negotiation_advice.docx"):
        with zipfile.ZipFile(folder / name) as z:
            body = z.read("word/document.xml").decode("utf-8")
            comments = z.read("word/comments.xml").decode("utf-8")
        first = re.search(r"<w:body>.*?<w:t[^>]*>([^<]*)</w:t>", body, re.S)
        if not first or first.group(1) != LABEL or "NEG_ADVISOR" in body + comments or SAMPLE_AUTHOR not in comments:
            missing.append(name)
    if (folder / "demo" / "README.txt").read_text(encoding="utf-8").count(LABEL) != 1:
        missing.append("demo/README.txt")
    return missing


def jargon_in(page):
    return [w for w in BANNED_JARGON if w in page]


def _relabel(text):
    for old, new in RELABEL:
        if old not in text:
            raise build_demo.Refused("refused: the demo page no longer holds %r to relabel" % old)
        text = text.replace(old, new)
    return text


def build(out):
    out = Path(out)
    dev = sorted(build_demo.dev_case_ids())
    if not dev:
        raise build_demo.Refused("refused: no declared development case under benchmark/dev_cases/")
    if out.exists():
        if not (out / "README.md").is_file() and any(out.iterdir()):
            raise build_demo.Refused("refused: %s exists and is not a fallback package" % out)
        shutil.rmtree(out)
    with tempfile.TemporaryDirectory(prefix="shimmer_fallback_") as td:
        tmp = Path(td)
        docx, advice_md, advice_model, reply, props = _advice_files(tmp, dev[0])
        cases = _fixture_cases()
        cases["synthetic"]["advice"] = docx
        out.mkdir(parents=True)
        build_demo.build(out / "demo", cases, test_material=True)
        (out / "advice").mkdir()
        shutil.copyfile(docx, out / "advice" / "advice.docx")
        (out / "advice" / "advice.md").write_text(advice_md, encoding="utf-8", newline="\n")
        (out / "advice" / "advice_MODEL_ONLY.md").write_text(advice_model, encoding="utf-8", newline="\n")
    index = out / "demo" / "index.html"
    index.write_text(_relabel(index.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    (out / "demo" / "README.txt").write_text(DEMO_README, encoding="utf-8", newline="\n")
    name = CASES["synthetic"]
    review = FIXTURE / "runs" / (name + "_review") / "run" / "deliverables"
    doc_dir = sorted(p for p in review.iterdir() if p.is_dir())[0]
    doc = next(p for p in sorted((FIXTURE / "documents" / name).iterdir()) if p.stem == doc_dir.name)
    found, model = _review_blocks(json.loads((doc_dir / "review_data.json").read_text(encoding="utf-8")))
    page = PAGE % {"banner": html.escape(BANNER), "label": html.escape(LABEL),
                   "document": html.escape(doc.read_text(encoding="utf-8")), "found": found, "model": model,
                   "advice": _advice_cards(reply, props)}
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (out / "README.md").write_text(README, encoding="utf-8", newline="\n")
    return scan(out)


def problems(folder):
    """Everything the package must not have: label gaps, jargon on the landing page, a scan count above zero."""
    folder = Path(folder)
    counts = scan(folder)
    out = ["label: " + m for m in label_problems(folder)]
    out += ["jargon: " + w for w in jargon_in((folder / "index.html").read_text(encoding="utf-8"))]
    out += ["%s: %d" % (k, counts[k]) for k in ("held_out_id_hits", "remote_references", "banned_organisation_words")
            if counts[k]]
    return out, counts


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the fallback demo package from saved fixture files (D-1563).")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    build(a.out)
    found, counts = problems(a.out)
    print("fallback package written: %s; problems: %s" % (json.dumps(counts, sort_keys=True), found or "none"))
    return 3 if found else 0


if __name__ == "__main__":
    sys.exit(main())
