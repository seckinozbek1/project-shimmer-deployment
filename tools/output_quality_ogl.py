#!/usr/bin/env python3
"""Training pairs for the general output quality writer from public texts (D-1463): pages under the UK Open Government License (OGL v3.0), a
fault planted by code, and the reason for its fix written by an open model on a rented machine.

    py -3.12 -X utf8 tools/output_quality_ogl.py fetch    --cache DIR --out SOURCES.json
    py -3.12 -X utf8 tools/output_quality_ogl.py plant    --sources SOURCES.json --out BATCH.json
    py -3.12 -X utf8 tools/output_quality_ogl.py prompts  --batch BATCH.json --out REASON_PROMPTS.json
    py -3.12 -X utf8 tools/output_quality_ogl.py assemble --batch BATCH.json --reasons replies.jsonl --out ROWS.jsonl
                                                          --provenance PROVENANCE.json

fetch     draws pages of www.gov.uk by content type from its search index at seeded offsets (config/output_quality_ogl.json),
          one request a second, from the declared hosts only; a page is kept only when its public page names OGL v3.0
          (license_pattern), and its URL, that statement and the day are recorded. A refusal of the site (403,
          429) stops the fetch: it is never retried or worked round. Raw answers are kept in DIR so a second run asks
          nothing twice.
plant     makes one document of each page (a run of whole paragraphs), refuses every page, text or near copy of the 95
          documents of the set (output_quality_set.py, both batches and the training side), and plants one fault by
          code in each, of the kinds of the test set's faults; about one in seven is left as it is and its target is
          "ANSWER: no change". Each fault's CHANGE line is checked by the writer's own reader (output_quality.from_reply):
          it must give back the page's own text, word for word. A plant config may also name the more kinds of
          config/output_quality_fault_kinds.json (D-1493: direction of change, negation, weekday, chronology,
          arithmetic, cross-reference, modal, Markdown; fault_kinds, more), keep documents as Markdown (markdown),
          take the run of a page that holds a place of a preferred kind (window "sites", prefer_kinds) and plant the
          kind planted least so far first (balance); config/tier0_dev_v2.json does. Without them nothing changes.
prompts   the reason model's prompts (tools/runpod_jobs/rp_reason.py prepare writes them into its work folder).
assemble  reads the reason model's replies: a reason is kept only when it is one sentence, not UNSURE, and every quote
          in it stands in the document or in its fixed text; then the row is built, CHANGE, REASON and ANSWER, read
          again by the writer's reader, and refused if it does not give back the page's text with every check passed.
          ROWS.jsonl is in the form output_quality_train.py --second reads ({id, provenance, written_by, user, target});
          PROVENANCE.json holds, per row, the page, its license statement, the fault's kind and who wrote the reason.

Claude writes no part of a row: the document and the fix are the page's own words, the fault is code's, the reason is
the declared open model's. A reason model named as Claude, or any Anthropic model, is refused.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import html.parser
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
import output_quality as oq  # noqa: E402
import output_quality_set as oqs  # noqa: E402

ROOT = HERE.parent
CONFIG = ROOT / "config" / "output_quality_ogl.json"
SOURCES_SCHEMA = "output-quality-ogl-sources-v1"
BATCH_SCHEMA = "output-quality-ogl-batch-v1"
PROMPTS_SCHEMA = "output-quality-reason-prompts-v1"
PROVENANCE_SCHEMA = "output-quality-ogl-provenance-v1"
NO_CHANGE = "ANSWER: no change"
CODE_MADE = "code"  # the writer of a row with no free words: a clean document's "ANSWER: no change" (train_ask.CODE_MADE)
RUN = 12            # output_quality_train.RUN: a run this long counts as one text's
NOT_A_WRITER = re.compile(r"claude|anthropic", re.I)


class Refused(SystemExit):
    pass


def need(ok, why):
    if not ok:
        raise Refused("refused: " + why)


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def words(text):
    return re.findall(r"\w+", text.casefold())


def shingles(text, n):
    w = words(text)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def sentences(text):
    return {" ".join(words(s)) for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(words(s)) >= 5}


# ---- fetch ------------------------------------------------------------------------------------------------------

class Client:
    """One request a second, to the declared hosts only; a refusal of the site stops everything."""

    def __init__(self, cfg, cache, opener=None, sleep=time.sleep, clock=time.monotonic):
        self.cfg, self.cache = cfg, Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.opener = opener or (lambda req: urllib.request.urlopen(req, timeout=60))
        self.sleep, self.clock, self.last = sleep, clock, None

    def allowed(self, url):
        host = urllib.parse.urlsplit(url).hostname or ""
        never = any(host == h or host.endswith("." + h) for h in self.cfg["hosts_never"])
        return urllib.parse.urlsplit(url).scheme == "https" and host in self.cfg["hosts"] and not never

    def get(self, url):
        need(self.allowed(url), "not a declared host: %s" % url)
        kept = self.cache / (sha(url)[:32] + ".raw")
        if kept.is_file():
            return kept.read_text(encoding="utf-8")
        if self.last is not None:
            self.sleep(max(0.0, self.cfg["seconds_between_requests"] - (self.clock() - self.last)))
        self.last = self.clock()
        req = urllib.request.Request(url, headers={"User-Agent": self.cfg["user_agent"]})
        try:
            with self.opener(req) as r:
                body = r.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            need(exc.code not in (401, 403, 429), "the site refused the fetch (%d): stopped, not retried" % exc.code)
            raise
        kept.write_text(body, encoding="utf-8")
        return body


class Blocks(html.parser.HTMLParser):
    """The text blocks of a body: headings, paragraphs and list items, the links' own words kept; tables, figures,
    scripts and asides left out whole. Beside each block its Markdown mark (D-1493): a heading's #, a bullet's -, a
    numbered item's number, nested items indented four spaces a level; a paragraph inside a list item takes the item's
    mark. The blocks themselves are the same with or without the marks."""
    KEEP = {"p", "li", "h2", "h3", "h4"}
    SKIP = {"table", "script", "style", "figure", "aside", "nav", "pre", "code"}
    LISTS = {"ul", "ol"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.text, self.depth, self.skip = [], None, 0, 0
        self.marks, self.mark, self.lists, self.item = [], "", [], None

    def keep(self):
        self.blocks.append(self.text)
        self.marks.append(self.mark)
        if self.item is not None and self.mark == self.item:
            self.item = None

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag in self.LISTS and not self.skip:
            self.lists.append([tag, 0])
        elif tag in self.KEEP and not self.skip:
            if self.text is not None and self.text.strip():
                self.keep()
            if tag == "li" and self.lists:
                self.lists[-1][1] += 1
                kind, n = self.lists[-1]
                self.item = "    " * (len(self.lists) - 1) + ("- " if kind == "ul" else "%d. " % n)
                self.mark = self.item
            elif tag[0] == "h":
                self.mark = "#" * int(tag[1]) + " "
            else:
                self.mark = self.item or ""
            self.text, self.depth = "", self.depth + 1

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in self.LISTS and not self.skip and self.lists:
            self.lists.pop()
        elif tag in self.KEEP and self.text is not None:
            if self.text.strip():
                self.keep()
            self.text = None
        if tag == "li" and not self.skip:
            self.item = None

    def handle_data(self, data):
        if self.text is not None and not self.skip:
            self.text += data


def blocks_of(body, marks=False):
    """The blocks; with marks, (blocks, their Markdown marks)."""
    p = Blocks()
    p.feed(body or "")
    both = [(b, m) for b, m in ((" ".join(x.replace("\xa0", " ").split()), m) for x, m in zip(p.blocks, p.marks)) if b]
    got = [b for b, _m in both]
    return (got, [m for _b, m in both]) if marks else got


def body_of(item):
    """The page's text body from its content item: a guide's parts in order, else its body."""
    d = item.get("details") or {}
    if d.get("parts"):
        return "\n".join(p.get("body") or "" for p in d["parts"])
    return d.get("body") or ""


def cached_source(cache, url, cfg=None):
    """(the text blocks of a page as its cached content item holds them, the cache file's SHA-256), read offline: the
    page's own content item first, its HTML attachment where its body holds none. A page not in the cache is refused,
    never fetched (output_quality_train.py: a restored planted fault held to its public source, D-1488)."""
    def offline(_req):
        raise OSError("not in the cache: nothing is fetched here")
    client = Client(cfg or config(), cache, opener=offline)
    path = urllib.parse.urlsplit(url).path
    try:
        raw = client.get("https://www.gov.uk/api/content" + path)
        item = json.loads(raw)
        blocks = blocks_of(body_of(item))
        if not blocks and html_attachment(item):
            raw = client.get("https://www.gov.uk/api/content" + html_attachment(item))
            blocks = blocks_of(body_of(json.loads(raw)))
    except OSError as exc:
        raise ValueError("the source page %s: %s" % (url, exc)) from None
    return blocks, hashlib.sha256(raw.encode("utf-8")).hexdigest()


def html_attachment(item):
    for a in (item.get("details") or {}).get("attachments") or []:
        url = a.get("url") or ""
        if (a.get("attachment_type") == "html" or a.get("content_type") == "text/html") and url.startswith("/government/"):
            return url
    return None


def kind_of(content_type):
    return {"correspondence": "letter", "research": "report", "statutory_guidance": "policy"}.get(content_type, "procedure")


def draw(client, cfg, rng):
    """[(content type, path)] drawn at seeded offsets; one search a type a page of twenty."""
    out = []
    for ctype, n in cfg["draw"].items():
        q = "https://www.gov.uk/api/search.json?filter_content_store_document_type=%s&count=0" % ctype
        total = json.loads(client.get(q))["total"]
        seen = set()
        while len(seen) < n:
            start = rng.randrange(max(1, total - 20))
            url = ("https://www.gov.uk/api/search.json?filter_content_store_document_type=%s&count=20&start=%d"
                   "&fields=link&order=-public_timestamp" % (ctype, start))
            for r in json.loads(client.get(url))["results"]:
                if len(seen) < n and r["link"].startswith("/") and r["link"] not in seen:
                    seen.add(r["link"])
                    out.append((ctype, r["link"]))
    return out


def page_of(client, cfg, ctype, path, today):
    """{url, license, fetched, content_type, kind, title, blocks} of one page, or None where it holds no text or does
    not state the license."""
    item = json.loads(client.get("https://www.gov.uk/api/content" + path))
    if item.get("withdrawn_notice") or (item.get("locale") or "en") != "en":
        return None
    if ctype not in cfg.get("body_types", ("detailed_guide", "answer", "guide")):
        path = html_attachment(item)
        if not path:
            return None
        item = json.loads(client.get("https://www.gov.uk/api/content" + path))
    blocks, marks = blocks_of(body_of(item), marks=True)
    if sum(len(words(b)) for b in blocks) < cfg["words"]["least"]:
        return None
    url = "https://www.gov.uk" + path
    public = client.get(url)
    named = re.search(cfg["license_pattern"], public)
    if not named:
        return None
    near = re.sub("<[^>]+>", "", public[max(0, named.start() - 300):named.end() + 300])
    stated = re.search(r"[^.]{0,200}%s[^.]{0,200}" % cfg["license_pattern"], near)
    return {"url": url, "license": cfg["license_attribution"].replace("{name}", named.group(0)),
            "license_stated": " ".join((stated.group(0) if stated else named.group(0)).split()),
            "fetched": today, "content_type": ctype, "kind": kind_of(ctype), "title": item.get("title", ""), "blocks": blocks, "marks": marks}


def fetch(cache, cfg=None, client=None, today=None, emit=print):
    cfg = cfg or config()
    client = client or Client(cfg, cache)
    today = today or datetime.date.today().isoformat()
    rng = random.Random(cfg["seed"])
    pages, skipped = [], 0
    for ctype, path in draw(client, cfg, rng):
        try:
            got = page_of(client, cfg, ctype, path, today)
        except urllib.error.HTTPError as exc:
            emit("skipped %s: %d" % (path, exc.code))
            got = None
        except ValueError:
            got = None
        if got is None:
            skipped += 1
        else:
            pages.append(got)
    return {"schema": SOURCES_SCHEMA, "decision": cfg["decision"], "fetched": today, "pages": pages, "skipped": skipped}


# ---- plant ------------------------------------------------------------------------------------------------------

def held_texts():
    """Every document of the set, both batches and the training side: nothing of theirs may come back."""
    return oqs.documents() + oqs.documents("second")


def document_of(blocks, cfg, marks=None, want=None):
    """The first run of whole blocks of `least` to `most` words that ends on a sentence, or None. With markdown on in
    the config and the page's marks, each block keeps its Markdown mark (D-1493). With `want`, the first such run that
    `want` takes, else the first run."""
    lo, hi = cfg["words"]["least"], cfg["words"]["most"]
    shown = [m + b for m, b in zip(marks, blocks)] if cfg.get("markdown") and marks and len(marks) == len(blocks) else blocks
    first = None
    for i in range(len(blocks)):
        run, n = [], 0
        for b, s in zip(blocks[i:], shown[i:]):
            n += len(b.split())
            run.append(s)
            if n > hi:
                break
            if n >= lo and re.search(r"[.!?:]$", b) and len(run) >= 2:
                text = "\n\n".join(run)
                if want is None or want(text):
                    return text
                first = first or text
                break
    return first


class Guard:
    """Refuses a page, a text or a near copy of the set's documents, and a text the batch already holds."""

    def __init__(self, cfg, held=None):
        held = held_texts() if held is None else held
        self.n = cfg["near"]["run"]
        self.urls = {d["source"]["url"].rstrip("/") for d in held if d.get("source")}
        self.near = set().union(*(shingles(d["text"], self.n) for d in held)) if held else set()
        self.said = set().union(*(sentences(d["text"]) for d in held)) if held else set()
        self.mine = set()

    def why(self, url, text):
        if url.rstrip("/") in self.urls:
            return "a page of the set"
        if shingles(text, self.n) & self.near:
            return "a run of %d words of a document of the set" % self.n
        if sentences(text) & self.said:
            return "a sentence of a document of the set"
        if shingles(text, RUN) & self.mine:
            return "a run of %d words of a document already in the batch" % RUN
        return None

    def take(self, text):
        self.mine |= shingles(text, RUN)


def sites(text, kind, cfg):
    """[(start, end, new words)] where a fault of this kind can be planted; each a span of the page's text and the words
    that stand there in its place."""
    out = []
    w = r"(?<![\w'’-])%s(?![\w'’-])"
    if kind == "word_twice":
        for m in re.finditer(w % ("(%s)" % "|".join(cfg["doubled"])), text):
            if text[m.end():m.end() + 1] == " ":
                out.append((m.start(), m.end(), "%s %s" % (m.group(0), m.group(0))))
    elif kind == "agreement":
        # Only after a pronoun, whose number decides the verb: after a noun British English takes either.
        one, many = ([p[i] for p in cfg["agreement_pairs"]] for i in (0, 1))
        swap = {a: b for a, b in zip(one + many, many + one)}
        subjects = cfg["agreement_subjects"]
        rule = r"(?<![\w'’-])(%s) (%s)(?![\w'’-])" % ("|".join(subjects["singular"] + subjects["plural"]), "|".join(swap))
        for m in re.finditer(rule, text, re.I):
            pronoun, verb = m.group(1).casefold(), m.group(2)
            agrees = verb in one if pronoun in subjects["singular"] else verb in many
            if verb.islower() and agrees:
                out.append((m.start(2), m.end(2), swap[verb]))
    elif kind == "spelling":
        for m in re.finditer(r"(?<![\w'’-])[a-z]{8,}(?![\w'’-])", text):
            word = m.group(0)
            for i in range(2, len(word) - 3):
                if word[i] != word[i + 1]:
                    out.append((m.start(), m.end(), word[:i] + word[i + 1] + word[i] + word[i + 2:]))
                    break
    elif kind == "period":
        for m in re.finditer(r"(?<=[a-z])\. (?=[A-Z][a-z]+ [a-z])", text):
            out.append((m.start(), m.end(), " "))
    elif kind == "verb_form":
        swap = dict(cfg["verb_forms"])
        for m in re.finditer(w % ("(%s) (%s)" % ("|".join(cfg["verb_form_before"]), "|".join(swap))), text):
            if (m.group(1), m.group(2)) not in (("has", "be"), ("have", "be"), ("to", "been")):
                out.append((m.start(), m.end(), "%s %s" % (m.group(1), swap[m.group(2)])))
    elif kind in MORE and planted_kind(cfg, kind):
        out = MORE[kind](text, cfg["more"])
    return out


# ---- the kinds of D-1493 (config/output_quality_fault_kinds.json) ------------------------------------------------
# Each finds the places where the document's own words and figures decide that the planted words are wrong and what the
# right ones are. Every word they look for is the config's; the code holds patterns of form only.

KINDS_FILE = ROOT / "config" / "output_quality_fault_kinds.json"
SP = r"[^\S\n]+"      # white space inside one line
EDGE_L, EDGE_R = r"(?<![\w'’-])", r"(?![\w'’-])"


def more_kinds(path=KINDS_FILE):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fault_defs(cfg):
    """Every declared kind: output_quality_ogl.json's five, and the more kinds where the plant config holds them."""
    return {**cfg["faults"], **((cfg.get("more") or {}).get("kinds") or {})}


def planted_kind(cfg, kind):
    """Whether a kind is planted: a kind declared "plant": false is a prompt and annotation category only."""
    return fault_defs(cfg).get(kind, {}).get("plant", True) is not False


def named_kinds(cfg):
    """The kinds the config names: its fault_kinds where it names them, else output_quality_ogl.json's five."""
    kinds = list(cfg.get("fault_kinds") or cfg["faults"])
    need(all(k in fault_defs(cfg) and (k in cfg["faults"] or k in MORE) for k in kinds), "an undeclared fault kind")
    return kinds


def kind_list(cfg):
    """The kinds this plant uses: the named kinds that are planted (not declared "plant": false)."""
    return [k for k in named_kinds(cfg) if planted_kind(cfg, k)]


def one_of(words):
    return EDGE_L + "(%s)" % "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + EDGE_R


def figure_of(s):
    """(value, a share): a figure's number, and whether a sign of share stands behind its digits."""
    digits = re.search(r"\d[\d,]*(?:\.\d+)?", s).group(0)
    return float(digits.replace(",", "")), not s.rstrip()[-1].isdigit()


def written_like(value, like):
    """A number written as `like` is: its decimals, and thousands commas where it has them."""
    dec = len(like.split(".")[1]) if "." in like else 0
    return ("{:,.%df}" if "," in like else "{:.%df}").replace("%d", str(dec)).format(value)


def digits_in(m, group):
    """(start, end, digits) of the number inside one group of a match."""
    d = re.search(r"\d[\d,]*(?:\.\d+)?", m.group(group))
    return m.start(group) + d.start(), m.start(group) + d.end(), d.group(0)


def year_like(figure, more):
    """Whether a figure is written as a year: four bare digits inside the declared years."""
    d = more["dates"]
    return bool(re.fullmatch(r"\d{4}", figure.strip())) and d["year_least"] <= int(figure) <= d["year_most"]


def direction_sites(text, more):
    up = dict(more["direction_pairs"])
    down = {b: a for a, b in more["direction_pairs"]}
    frm, to = more["from_to"]
    fig = more["figure_pattern"]
    rule = one_of(list(up) + list(down)) + r"((?:%s[^\s.!?]+){0,%d}?)%s%s%s(%s)%s%s%s(%s)(?![\d\w])" % (
        SP, more["direction_gap_words"], SP, re.escape(frm), SP, fig, SP, re.escape(to), SP, fig)
    out = []
    for m in re.finditer(rule, text):
        (a, sa), (b, sb) = figure_of(m.group(3)), figure_of(m.group(4))
        word = m.group(1)
        if any(year_like(m.group(g), more) for g in (3, 4)):
            continue        # from one year to another: a span of time, not the figures that changed
        if sa == sb and a != b and (word in up) == (b > a):
            out.append((m.start(1), m.end(1), up.get(word) or down[word]))
    return out


def negation_sites(text, more):
    neg = more["negation"]
    out = []
    for m in re.finditer(one_of(neg["auxiliaries"]) + "(%s)(%s)(?=%s[a-z])" % (SP, re.escape(neg["not"]), SP), text):
        out.append((m.start(3), m.end(3), neg["no"]))
    for m in re.finditer(EDGE_L + "(%s)%s%s" % (re.escape(neg["no"]), SP, one_of(neg["no_before"])), text):
        out.append((m.start(1), m.end(1), neg["not"]))
    return out


def dates_in(text, more):
    """[(start, end, date, (start, end) of its year)] of every whole date with its year, in either order."""
    d = more["dates"]
    months = "|".join(d["months"])
    out = []
    for rule, order in ((r"(?<![\d\w])(\d{1,2})%s(%s)%s(\d{4})(?!\d)" % (SP, months, SP), (1, 2, 3)),
                        (EDGE_L + r"(%s)%s(\d{1,2}),?%s(\d{4})(?!\d)" % (months, SP, SP), (2, 1, 3))):
        for m in re.finditer(rule, text):
            day, month, year = (m.group(i) for i in order)
            if not d["year_least"] <= int(year) <= d["year_most"]:
                continue
            try:
                when = datetime.date(int(year), d["months"].index(month) + 1, int(day))
            except ValueError:
                continue
            out.append((m.start(), m.end(), when, m.span(order[2])))
    return sorted(out)


def weekday_sites(text, more):
    days = more["dates"]["weekdays"]      # Monday first, as the calendar counts them
    out = []
    for start, _end, when, _y in dates_in(text, more):
        m = re.search(EDGE_L + "(%s),?%s$" % ("|".join(days), SP), text[:start])
        if m and days.index(m.group(1)) == when.weekday():
            other = days[(when.weekday() + 1 + start % 6) % 7]
            out.append((m.start(1), m.end(1), other))
    return out


def chronology_sites(text, more):
    d = more["dates"]
    whole = {s: (e, when, y) for s, e, when, y in dates_in(text, more)}
    out = []
    for a, b in d["span_words"]:
        for m in re.finditer(EDGE_L + "%s%s" % (re.escape(a), SP), text):
            first = whole.get(m.end())
            if first:
                gap = re.match(SP + re.escape(b) + SP, text[first[0]:])
                second = whole.get(first[0] + gap.end()) if gap else None
                if second and first[1] < second[1]:
                    try:
                        moved = datetime.date(first[1].year - 1, second[1].month, second[1].day)
                    except ValueError:
                        continue
                    out.append((second[2][0], second[2][1], str(moved.year)))
                continue
            y = re.match(r"(\d{4})%s%s%s(\d{4})(?![\d\w])" % (SP, re.escape(b), SP), text[m.end():])
            if y and d["year_least"] <= int(y.group(1)) < int(y.group(2)) <= d["year_most"]:
                end = 2 * int(y.group(1)) - int(y.group(2))
                if end >= d["year_least"]:
                    out.append((m.end() + y.start(2), m.end() + y.end(2), str(end)))
    return out


def arithmetic_sites(text, more):
    ar = more["arithmetic"]
    fig = more["figure_pattern"]
    count = r"(?<![\d.,])(\d[\d,]*)%s(?:%s)%s(\d[\d,]*)(?![\d.%%])" % (SP, "|".join(re.escape(w) for w in ar["out_of"]), SP)
    out = []

    def share_site(m, n_g, w_g, s_g):
        (n, _a), (w, _b), (s, share) = figure_of(m.group(n_g)), figure_of(m.group(w_g)), figure_of(m.group(s_g))
        start, end, digits = digits_in(m, s_g)
        dec = len(digits.split(".")[1]) if "." in digits else 0
        if share and 0 < n <= w and abs(s - 100 * n / w) <= 0.5 * 10 ** -dec + 1e-9:
            moved = s + ar["share_step"] if s + ar["share_step"] <= 100 else s - ar["share_step"]
            out.append((start, end, written_like(moved, digits)))
    for m in re.finditer(count + r"[^\S\n]*[(,]?[^\S\n]*(%s)" % fig, text):
        share_site(m, 1, 2, 3)
    for m in re.finditer(r"(?<![\d.,])(%s)[^\S\n]*[(,]?[^\S\n]*" % fig + count, text):
        share_site(m, 2, 3, 1)
    for sent in re.finditer(r"[^\n]+?(?:[.!?](?=\s|$)|$)", text, re.M):
        s = sent.group(0)
        for t in re.finditer(one_of(ar["total_words"]) + r"((?:%s[^\s\d]+){0,2}?)%s(%s)" % (SP, SP, fig), s):
            figs = [f for f in re.finditer(r"(?<![\w.,])%s" % fig, s) if f.span() != t.span(3)]
            total, kind = figure_of(t.group(3))
            if len(figs) >= 2 and all(figure_of(f.group(0))[1] == kind for f in figs) \
                    and abs(sum(figure_of(f.group(0))[0] for f in figs) - total) < 1e-9:
                start, end, digits = digits_in(t, 3)
                out.append((sent.start() + start, sent.start() + end, written_like(total + ar["total_step"], digits)))
    return out


def cross_reference_sites(text, more):
    p = more["periods"]
    names = p["number_words"]
    # The same statement of the period: the same words before it and after it, so that both concern one subject.
    rule = EDGE_L + r"((?:[\w'’-]+%s){%d})(\d+|%s)%s%s((?:%s[\w'’-]+){%d})" % (
        SP, p["context_before"], "|".join(names), SP, one_of(p["units"]), SP, p["context_after"])
    seen = {}
    for m in re.finditer(rule, text):
        seen.setdefault((" ".join(m.group(1).split()).casefold(), m.group(2), m.group(3),
                         " ".join(m.group(4).split()).casefold()), []).append(m)
    out = []
    for (_b, n, _u, _a), ms in seen.items():
        if len(ms) < 2 or n in ("1", names[0]):
            continue        # one: its unit would no longer agree
        if n.isdigit():
            new = str(int(n) * 2)
        elif names.index(n) + 1 < len(names):
            new = names[names.index(n) + 1]
        else:
            continue
        out.append((ms[-1].start(2), ms[-1].end(2), new))
    return out


def modal_sites(text, more):
    md = more["modal"]
    swap = dict(md["swaps"])
    # Only an explicit restatement of one obligation: the same subject words before the modal and the same words after
    # it, written twice; the earlier statement decides the modal of the later one.
    rule = EDGE_L + r"((?:[\w'’-]+%s){%d})" % (SP, md["subject_words"]) + one_of(list(swap)) + \
        r"((?:%s[\w'’-]+){%d})" % (SP, md["context_words"])
    seen = {}
    for m in re.finditer(rule, text):
        seen.setdefault((" ".join(m.group(1).split()).casefold(), m.group(2), " ".join(m.group(3).split()).casefold()),
                        []).append(m)
    return [(ms[-1].start(2), ms[-1].end(2), swap[k[1]]) for k, ms in seen.items() if len(ms) >= 2]


def markdown_sites(text, more):
    """A heading's or a bullet's space taken out, or a numbered item given the number before it; each place runs to
    the next word, so that its words stand once."""
    mk = more["markdown"]
    out = []
    for m in re.finditer(r"^(%s{1,6})( )(\S+)" % re.escape(mk["heading"]), text, re.M):
        out.append((m.start(), m.end(), m.group(1) + m.group(3)))
    for m in re.finditer(r"^( *)(%s)( )(\S+)" % re.escape(mk["bullet"]), text, re.M):
        out.append((m.start(2), m.end(), m.group(2) + m.group(4)))
    last = {}
    for m in re.finditer(r"^( *)(\d+)(\. \S+)", text, re.M):
        n, at = int(m.group(2)), len(m.group(1))
        if last.get(at) == n - 1 and n > 1:
            out.append((m.start(2), m.end(), str(n - 1) + m.group(3)))
        last[at] = n
    return out


MORE = {"direction": direction_sites, "negation": negation_sites, "weekday": weekday_sites,
        "chronology": chronology_sites, "arithmetic": arithmetic_sites, "cross_reference": cross_reference_sites,
        "modal": modal_sites, "markdown": markdown_sites}


def unique_change(faulty, original, start, end):
    """(old words in the faulty text, the page's words) around one planted place: widened a word at a time until the
    old words stand once in the faulty text, or None."""
    left, right = start, end
    for _ in range(8):
        old = faulty[left:right]
        if oq.place_of(faulty, old) == (left, right) and old.strip() == old and "\n" not in old:
            head, tail = original[:left], original[len(original) - (len(faulty) - right):]
            return old, original[len(head):len(original) - len(tail)]
        if left > 0:
            left = len(faulty[:left].rstrip()) - len(re.search(r"\S*$", faulty[:left].rstrip()).group(0))
        if right < len(faulty):
            more = re.match(r"\s*\S*", faulty[right:])
            right += len(more.group(0))
        left, right = max(0, left), min(len(faulty), right)
    return None


def target_of(old, new, reason=None):
    lines = ['CHANGE: "%s" -> "%s"' % (old, new)]
    if reason is not None:
        lines.append("REASON: " + reason)
    return "\n".join(lines + ["ANSWER: edit"])


REASONED = ("reason_to_change", "change_has_reason")


def reads_back(faulty, original, target):
    """Whether the writer's own reader takes this reply on the faulty text and builds the page's text from it, every
    code check passed; a reply with no REASON line yet (the batch, before the reason model) is not read on its reasons."""
    out, _why = oq.from_reply("x", faulty, target)
    if out is None or out["proposed"] != original:
        return False
    measured, reasoned = oq.measure(out), "\nREASON: " in target
    return all(v.get("passed") == v.get("of") for k, v in measured.items()
               if k in oq.SCORED and "of" in v and (reasoned or k not in REASONED))


def plant_one(text, kind, cfg, rng):
    """{kind, what, faulty, old, new} of one planted fault, or None where this kind has no place here."""
    places = sites(text, kind, cfg)
    rng.shuffle(places)
    for start, end, new in places:
        faulty = text[:start] + new + text[end:]
        if faulty == text:
            continue
        got = unique_change(faulty, text, start, start + len(new))
        if got and '"' not in got[0] + got[1] and reads_back(faulty, text, target_of(*got)):
            return {"kind": kind, "what": fault_defs(cfg)[kind]["what"], "faulty": faulty, "old": got[0], "new": got[1]}
    return None


def kinds_in_order(cfg, rng):
    kinds, defs = kind_list(cfg), fault_defs(cfg)
    weights = [defs[k]["weight"] for k in kinds]
    order = []
    while kinds:
        k = rng.choices(kinds, weights)[0]
        i = kinds.index(k)
        order.append(kinds.pop(i))
        weights.pop(i)
    return order


def plant(sources, cfg=None, held=None):
    """The batch: one document a page, planted or left clean; and what was refused, by reason."""
    cfg = cfg or config()
    need(sources.get("schema") == SOURCES_SCHEMA, "not a sources file")
    guard, docs, refused = Guard(cfg, held), [], {}
    kind_list(cfg)
    # window "sites": the first run of a page that holds a place of one of the preferred kinds, else its first run, so
    # that the rarer kinds find their places; a clean document is chosen the same way, so that dates and figures stand
    # in clean documents as often as in faulty ones.
    prefer = cfg.get("prefer_kinds") or []
    want = (lambda t: any(sites(t, k, cfg) for k in prefer)) if cfg.get("window") == "sites" and prefer else None
    for page in sources["pages"]:
        need(all(page.get(k) for k in ("url", "license", "fetched")), "a page with no URL, license or day")
        need(re.search(cfg["license_pattern"], page["license"]), "%s: not under the declared license" % page["url"])
        text = document_of(page["blocks"], cfg, page.get("marks"), want)
        why ="no run of whole paragraphs of the declared length" if text is None else (
            "a long dash, which no file of the repository holds" if chr(0x2014) in text else guard.why(page["url"], text))
        if why:
            refused[why] = refused.get(why, 0) + 1
            continue
        guard.take(text)
        docs.append({"id": "ogl-%04d" % (len(docs) + 1), "url": page["url"], "license": page["license"],
                     "license_stated": page.get("license_stated", ""), "fetched": page["fetched"],
                     "kind": page.get("kind", ""), "content_type": page.get("content_type", ""), "text": text,
                     "text_sha256": sha(text)})
    ranked = sorted(docs, key=lambda d: sha("%s:clean:%s" % (cfg["seed"], d["id"])))
    clean = {d["id"] for d in ranked[:round(len(docs) * cfg["clean_share"])]}
    out, planted = [], {}
    for d in docs:
        rng = random.Random("%s:%s" % (cfg["seed"], d["id"]))
        if d["id"] in clean:
            out.append(dict(d, fault=None, shown=d["text"]))
            continue
        order = kinds_in_order(cfg, rng)
        if cfg.get("balance"):
            # balance: the kind planted least so far first, the seeded order breaking ties
            order = sorted(order, key=lambda k: planted.get(k, 0))
        fault = next((f for f in (plant_one(d["text"], k, cfg, rng) for k in order) if f), None)
        if fault is not None:
            planted[fault["kind"]] = planted.get(fault["kind"], 0) + 1
        if fault is None:
            refused["no place for any fault kind"] = refused.get("no place for any fault kind", 0) + 1
            continue
        shown = fault.pop("faulty")
        out.append(dict(d, fault=fault, shown=shown))
    value = {"schema": BATCH_SCHEMA, "decision": cfg["decision"], "seed": cfg["seed"], "config_sha256": sha(json.dumps(cfg, sort_keys=True)),
             "planted_by": "code: tools/output_quality_ogl.py plant", "documents": out, "refused": refused,
             "note": "One pair a document; the split is by whole document and every one is training data. `text` is "
                     "the page's own words, `shown` the document the writer is asked about (the fault planted, or the "
                     "page's text where nothing was planted). No document here is one of the set's 95, by page, text "
                     "or near copy."}
    value["sha256"] = sha(json.dumps({k: v for k, v in value.items() if k != "sha256"}, sort_keys=True, ensure_ascii=False))
    return check_batch(value, held)


def check_batch(value, held=None):
    """The batch whole, and still apart from every document of the set."""
    need(value.get("schema") == BATCH_SCHEMA, "not a batch file")
    need(value["sha256"] == sha(json.dumps({k: v for k, v in value.items() if k != "sha256"}, sort_keys=True, ensure_ascii=False)),
         "the batch is not whole")
    held = held_texts() if held is None else held
    ids = {d["id"] for d in held}
    taken = set().union(*(shingles(d["text"], RUN) for d in held)) if held else set()
    seen = set()
    for d in value["documents"]:
        need(d["id"] not in ids and d["id"] not in seen, "%s: a document of the set, or twice" % d["id"])
        seen.add(d["id"])
        need(not ((shingles(d["text"], RUN) | shingles(d["shown"], RUN)) & taken), "%s: the text of a document of the set" % d["id"])
        need(sha(d["text"]) == d["text_sha256"], "%s: not the page's text" % d["id"])
        f = d["fault"]
        if f is None:
            need(d["shown"] == d["text"], "%s: a clean document that was changed" % d["id"])
        else:
            need(d["shown"] != d["text"] and reads_back(d["shown"], d["text"], target_of(f["old"], f["new"])),
                 "%s: its change does not give back the page's text" % d["id"])
    return value


# ---- the reason model's prompts and replies ---------------------------------------------------------------------

def reason_model(cfg):
    r = cfg["reason"]
    need(not NOT_A_WRITER.search(r["model_id"]) and not NOT_A_WRITER.search(r.get("base_model", "")),
         "the reason model is a Claude or Anthropic model")
    held = json.loads((ROOT / r["files_from"]).read_text(encoding="utf-8"))
    jury = held["jurors"] + held.get("retired", [])
    files = next((j for j in jury if j["model_id"] == r["model_id"] and j["revision"] == r["revision"]), None)
    need(files is not None, "the reason model's files are not pinned in %s" % r["files_from"])
    return {"name": "reason", "model_id": r["model_id"], "revision": r["revision"], "license": r["license"], "files": files["files"]}


def prompt_of(cfg, d):
    f = d["fault"]
    return cfg["reason"]["template"].replace("{old}", f["old"]).replace("{new}", f["new"]).replace("{text}", d["shown"])


def prompts_value(batch, cfg=None):
    cfg = cfg or config()
    check_batch(batch)
    model = reason_model(cfg)
    rows = []
    for d in batch["documents"]:
        if d["fault"] is not None:
            user = prompt_of(cfg, d)
            rows.append({"id": d["id"], "split": "training", "user": user, "user_sha256": sha(user),
                         "max_new_tokens": cfg["reason"]["decoding"]["max_new_tokens"]})
    return {"schema": PROMPTS_SCHEMA, "batch_sha256": batch["sha256"], "model": {k: model[k] for k in ("model_id", "revision", "license")},
            "decoding": cfg["reason"]["decoding"], "prompts": rows, "asked_by": 1}


def about_the_change(quote, fault):
    """Whether a quote is of the changed words: inside the old or the new words, or holding them whole."""
    return any(oq.stands_in(quote, side) or oq.stands_in(side, quote) for side in (fault["old"], fault["new"]))


def reason_problem(reason, d, cfg):
    """None, or why the reason model's reply is not kept."""
    text = (reason or "").strip()
    if not text:
        return "empty"
    line = " ".join(text.splitlines()[0].split())
    if line.upper().strip(" .") == cfg["reason"]["unsure"] or cfg["reason"]["unsure"] in text.upper():
        return "unsure"
    if len(text.splitlines()) > 1 and any(x.strip() for x in text.splitlines()[1:]):
        return "more than one line"
    if len(line.split()) > cfg["reason"]["max_words"]:
        return "too long"
    if len(re.findall(r"[.!?](?:\s|$)", oq.QUOTED.sub('""', line))) > 1:
        return "more than one sentence"
    if re.search(r"\b(CHANGE|ANSWER|REASON|NOTE)\s*:", line, re.I) or oq.only_a_change(line):
        return "the reply's own lines"
    if NOT_A_WRITER.search(line):
        return "names a writer"
    quotes = oq.quoted(line)
    if any(not (oq.stands_in(q, d["shown"]) or oq.stands_in(q, d["text"])) for q in quotes):
        return "a quote that is not in the text"
    if not any(about_the_change(q, d["fault"]) for q in quotes):
        return "no quote of the changed words"
    if not reads_back(d["shown"], d["text"], target_of(d["fault"]["old"], d["fault"]["new"], line)):
        return "the row does not read back"
    return None


def assemble(batch, replies, cfg=None):
    """(rows, provenance, dropped by reason): the rows in output_quality_train.py's second-source form."""
    cfg = cfg or config()
    check_batch(batch)
    model = reason_model(cfg)
    asked = {p["id"]: p["user_sha256"] for p in prompts_value(batch, cfg)["prompts"]}
    declared = cfg["second_source"]
    need(declared["written_by"] == model["model_id"], "the declared writer is not the reason model")
    got = {}
    for r in replies:
        need(asked.get(r["id"]) == r.get("user_sha256"), "%s: a reply to another prompt" % r["id"])
        need(r["id"] not in got, "%s: two replies" % r["id"])
        got[r["id"]] = r
    form = oqs._read("prompt.json")
    rows, prov, dropped = [], [], {}
    for d in batch["documents"]:
        user = oqs.prompt_of(form, d["shown"])
        if d["fault"] is None:
            target, reason, written = NO_CHANGE, None, CODE_MADE
        else:
            r = got.get(d["id"])
            why = "no reply" if r is None or not r.get("ok", True) else reason_problem(r.get("text"), d, cfg)
            if why:
                dropped[why] = dropped.get(why, 0) + 1
                continue
            reason = " ".join(r["text"].strip().splitlines()[0].split())
            target, written = target_of(d["fault"]["old"], d["fault"]["new"], reason), model["model_id"]
        rows.append({"id": d["id"], "provenance": declared["tag"], "written_by": written, "user": user, "target": target})
        prov.append({"id": d["id"], "url": d["url"], "license": d["license"], "license_stated": d["license_stated"],
                     "fetched": d["fetched"], "kind": d["kind"], "fault": None if d["fault"] is None else d["fault"]["what"],
                     "fault_planted_by": None if d["fault"] is None else "code (tools/output_quality_ogl.py)",
                     "fix_words": "the page's own" if d["fault"] else None, "row_made_by": written,
                     "reason_written_by": written if reason else None,
                     "reason_model": {k: model[k] for k in ("model_id", "revision", "license")} if reason else None,
                     "quotes_checked": oq.quoted(reason) if reason else [], "text_sha256": d["text_sha256"]})
    return rows, {"schema": PROVENANCE_SCHEMA, "batch_sha256": batch["sha256"], "second_source": declared, "rows": prov,
                  "dropped": dropped}, dropped


def summary(batch):
    docs = batch["documents"]
    kinds = {}
    for d in docs:
        k = d["fault"]["kind"] if d["fault"] else "clean"
        kinds[k] = kinds.get(k, 0) + 1
    return "%d documents (%d planted, %d left clean); by kind: %s; refused: %s" % (
        len(docs), sum(d["fault"] is not None for d in docs), sum(d["fault"] is None for d in docs),
        ", ".join("%s %d" % kv for kv in sorted(kinds.items())), ", ".join("%s %d" % kv for kv in sorted(batch["refused"].items())) or "none")


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    f, p, q, a = (sub.add_parser(x) for x in ("fetch", "plant", "prompts", "assemble"))
    f.add_argument("--cache", type=Path, required=True)
    p.add_argument("--sources", type=Path, required=True)
    for x in (q, a):
        x.add_argument("--batch", type=Path, required=True)
    a.add_argument("--reasons", type=Path, required=True)
    a.add_argument("--provenance", type=Path, required=True)
    for x in (f, p, q, a):
        x.add_argument("--out", type=Path, required=True)
    o = ap.parse_args(argv)
    try:
        need(not o.out.exists(), "the output file exists")
        if o.what == "fetch":
            value = fetch(o.cache)
            write(o.out, value)
            print("%d pages kept, %d skipped" % (len(value["pages"]), value["skipped"]))
        elif o.what == "plant":
            value = plant(json.loads(o.sources.read_text(encoding="utf-8")))
            write(o.out, value)
            print(summary(value))
        elif o.what == "prompts":
            value = prompts_value(json.loads(o.batch.read_text(encoding="utf-8")))
            write(o.out, value)
            print("%d prompts" % len(value["prompts"]))
        else:
            need(not o.provenance.exists(), "the provenance file exists")
            replies = [json.loads(x) for x in o.reasons.read_text(encoding="utf-8").splitlines() if x.strip()]
            rows, prov, dropped = assemble(json.loads(o.batch.read_text(encoding="utf-8")), replies)
            o.out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
            write(o.provenance, prov)
            print("%d rows (%d say nothing needs changing); dropped: %s" % (
                len(rows), sum(r["target"] == NO_CHANGE for r in rows), ", ".join("%s %d" % kv for kv in sorted(dropped.items())) or "none"))
    except (Refused, ValueError, KeyError, OSError) as exc:
        print(exc if isinstance(exc, Refused) else "refused: %s %s" % (type(exc).__name__, exc))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
