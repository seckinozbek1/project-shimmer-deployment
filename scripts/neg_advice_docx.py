#!/usr/bin/env python3
"""The negotiation advice as a Word draft with real tracked changes and margin comments (NEG-ADVICE-DOCX-A).

One saved advice answer (a row of a `neg-advisor-answers-v1` file, or of a composed `neg-quote-composed-v1` file) is
rendered against the document it advises on (the item inside the prompts file the answer was made from) into a .docx,
through scripts/docx_builder.py, the builder document review's tracked_changes.docx uses (its revision marks, its
comments part, its comment author from provenance). It is a RENDER: it reads saved files, writes one new file, and
decides nothing. No model is called, no measurement, answer or score file is written or changed, and no answer key is
read (the answers and prompts files hold none).

What goes where:

- A proposal whose advice entry passed the quote gate (benchmark/baselines/neg_quote_gate.gate_reply, the rule of
  quote-checked Shimmer, called here and never copied) is anchored in the draft. Only a text change the advice
  proposes becomes a tracked change: a `counter` with its own `wording` deletes the proposal's text (w:del) and inserts
  the wording (w:ins). Every other stance keeps the text as it stands. The reasoning, the quote and the labels go into
  a margin comment on that proposal, headed by QUOTE_CHECKED_MARK (a tracked change) or QUOTE_CHECKED_COMMENT_MARK
  (a comment only): Python found the quote word for word; it did not check that the quote supports the advice.
- An entry that did not pass the gate stays apart, in its own section after the draft text, each with
  finding_record.MODEL_FINDING_MARK (HONEST-OUTPUT-A); its wording is shown as text, never applied as a change.
- The rest of the reply (trades, whom to approach, alignment, article states) is model-written and unchecked: listed
  in that section too, marked the same way.
- A part of the reply not in the expected form (a field of the wrong type, proposals not keyed by id, a trade with
  no give or get, an alignment that is no object), or an entry naming a proposal the item does not have, is never
  laid on the text, never dropped and never a crash: it stands apart with the mark, its reason and its raw text.

Beside the draft it writes <name>.docx.source.json (item id, group, SHA-256 of both inputs and of the draft), which
tools/build_demo.py --advice reads to hold the draft to a declared development case.

    py -3.12 -X utf8 scripts/neg_advice_docx.py --prompts <prompts.json> --answers <answers.json> \
        --item <item id> --out <negotiation_advice.docx> [--group system_advice] [--output-language en|tr]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASELINES = ROOT / "benchmark" / "baselines"
for _p in (str(HERE), str(BASELINES)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import docx_builder  # noqa: E402
import finding_record  # noqa: E402
import localization  # noqa: E402

AGENT = "NEG_ADVISOR"
MARKED_PROMPTS = "neg-advisor-marked-prompts-v1"     # neg_advisor_marked.PROMPTS_SCHEMA
DEFAULT_GROUP = "system_advice"
FILE_NAME = "negotiation_advice.docx"
MODEL_MARK = finding_record.MODEL_FINDING_MARK
# The mark heading a checked entry's comment, in two forms so it says what the draft shows: a tracked change, or a
# comment alone (an accept or reject, or a counter with no wording).
QUOTE_CHECKED_MARK = ("Model-written advice, shown as a tracked change for you to accept or reject. Python found the "
                      "quote word for word but did not check that it supports the advice. Shimmer does not apply it.")
QUOTE_CHECKED_COMMENT_MARK = ("Model-written advice, shown as a comment only. Python found the quote word for word "
                              "but did not check that it supports the advice. Shimmer does not apply it.")
# The comment author of every change and comment here: the model agent that wrote the advice, read from provenance
# by docx_builder.comment_author (HONEST-OUTPUT-A), never the drafter.
PROVENANCE = {"derived_from": "model_finding", "agent": AGENT}
GATE_WORDS = {
    "empty_quote": "The advice gave no quote from the document.",
    "not_in_source": "Its quote is not found word for word in the document.",
    "cited_passage_unknown": "It cites a passage that was not shown for this proposal.",
    "weak_quote": "Its quote is too short or too common to support the advice.",
    "not_in_cited_passage": "Its quote is not in the passage it cites.",
}
# Every text this render writes of its own. Each has a row in the second language (tr) in
# scripts/ui/localization_catalog.js (the gate check holds it), so no part falls back to English there.
STRINGS = [
    "Negotiation advice draft: {item}", "Advice for {persona}, round {round}.",
    "Draft text with the advice's tracked changes",
    "Only a counter-proposal with its own wording, whose quote Python found in the document, is a tracked change. "
    "Every other piece of advice is a comment, or is listed apart below.",
    "Article {id}: {title}", "Proposals", "Proposal {id}",
    "Advice a model wrote that Python did not check",
    "Nothing here is applied to the text above.", "No advice was given on: {ids}.",
    "Stance: {stance}. Conflict with your position: {conflict}.", "Suggested wording: {wording}",
    "Suggested wording (not applied): {wording}", "Reasoning, as the model gave it: {text}",
    "What it changes, as the model gave it: {text}", "Quote: \"{quote}\"", "Rests on: {basis}.",
    "Passages and positions cited: {ids}.", "Second model's audit of this advice: {label}.",
    "Labels taken from: {sources}.", "Why Python did not check it: {why}",
    "Trades suggested", "Give {give} for {get}.", "Parties to approach first: {ids}.", "Alignment on article {id}",
    "Aligned: {aligned}. Opposed: {opposed}.", "State of article {id}: {state}.",
    "The advice reply could not be read, so no advice is shown.", "(none)",
    "Part of the reply not in the expected form: {part}", "Why it is set apart: {why}",
    "As the model gave it: {text}", "The proposal id is not one of this document's proposals.",
    "A field is not in the expected form: {fields}.", "It is not in the expected form.",
    QUOTE_CHECKED_MARK, QUOTE_CHECKED_COMMENT_MARK,
] + list(GATE_WORDS.values())


class Refused(ValueError):
    pass


def _t(original, **values):
    return localization.text(original, **values)


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def advice_inputs(prompts_value, answers_value, item_id, group=DEFAULT_GROUP):
    """(config, prompt, row): the one advice prompt and the one answers row of `item_id` in `group`; refused
    otherwise, and for a game item (no document text to change). A marked prompts file (neg_advisor_marked.py: one
    prompt per proposal) gives its own one row, held to its raw replies."""
    if prompts_value.get("schema") == MARKED_PROMPTS:
        import neg_advisor_marked
        try:
            return neg_advisor_marked.reader_inputs(prompts_value, answers_value, item_id, group)
        except ValueError as e:
            raise Refused(str(e))
    prompts = [p for p in prompts_value.get("prompts") or [] if p.get("form") == "advice"
               and p.get("group") == group and p.get("item_id") == item_id]
    rows = [r for r in answers_value.get("rows") or [] if r.get("form") == "advice"
            and r.get("group") == group and r.get("item_id") == item_id]
    if len(prompts) != 1 or len(rows) != 1:
        raise Refused("refused: %d advice prompt(s) and %d answer row(s) of item %s in group %s, not one each"
                      % (len(prompts), len(rows), item_id, group))
    if prompts[0]["item"].get("game"):
        raise Refused("refused: item %s is a game; it has no document text to change" % item_id)
    if "config" not in prompts_value:
        raise Refused("refused: the prompts file carries no config")
    return prompts_value["config"], prompts[0], rows[0]


def gate(config, prompt, reply):
    """{proposal id: {passed, reason}}: neg_quote_gate's own rule, called on the prompt's config, item and group."""
    import neg_quote_gate
    return neg_quote_gate.gate_reply(config, prompt, reply)


TEXT_FIELDS = ("stance", "conflict", "wording", "rationale", "changes", "basis_quote", "basis", "cites")
RAW_MAX_CHARS = 2000


def _raw(value):
    """A malformed part of a reply as the model gave it, as text (cut at RAW_MAX_CHARS, said so)."""
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    return text if len(text) <= RAW_MAX_CHARS else text[:RAW_MAX_CHARS] + " [...]"


def _str_list(value):
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def _bad_fields(entry):
    """The fields of one proposal entry that are not in the expected form (strings, `reasons` a list of strings)."""
    bad = [k for k in TEXT_FIELDS if k in entry and not isinstance(entry[k], str)]
    if "reasons" in entry and not _str_list(entry["reasons"]):
        bad.append("reasons")
    if "from" in entry and not isinstance(entry["from"], dict):
        bad.append("from")
    return bad


def sanitise(reply, known_ids):
    """(clean reply, set apart): the reply with only well-formed parts kept, and every part that is not in the
    expected form, or names a proposal the item does not have, as (heading, why, raw) so it is shown apart with
    the mark (HONEST-OUTPUT-A), never dropped and never a crash. A clean entry keeps its own fields unchanged."""
    apart = []
    clean = {"proposals": {}, "trades": [], "approach": [], "alignment": {}, "state": {}}
    malformed = "It is not in the expected form."
    part = "Part of the reply not in the expected form: {part}"
    proposals = reply.get("proposals")
    if isinstance(proposals, dict):
        for key, entry in proposals.items():
            pid = entry.get("id", key) if isinstance(entry, dict) else key
            if key not in known_ids:
                apart.append((("Proposal {id}", {"id": str(key)}),
                              ("The proposal id is not one of this document's proposals.", {}), entry))
            elif not isinstance(entry, dict) or pid != key:
                apart.append((("Proposal {id}", {"id": key}), (malformed, {}), entry))
            elif _bad_fields(entry):
                apart.append((("Proposal {id}", {"id": key}),
                              ("A field is not in the expected form: {fields}.",
                               {"fields": ", ".join(_bad_fields(entry))}), entry))
            else:
                clean["proposals"][key] = entry
    elif proposals is not None:
        apart.append(((part, {"part": "proposals"}), (malformed, {}), proposals))
    trades = reply.get("trades")
    if isinstance(trades, list):
        for t in trades:
            if isinstance(t, dict) and isinstance(t.get("give"), str) and isinstance(t.get("get"), str):
                clean["trades"].append(t)
            else:
                apart.append(((part, {"part": "trades"}), (malformed, {}), t))
    elif trades is not None:
        apart.append(((part, {"part": "trades"}), (malformed, {}), trades))
    approach = reply.get("approach")
    if _str_list(approach):
        clean["approach"] = approach
    elif approach is not None:
        apart.append(((part, {"part": "approach"}), (malformed, {}), approach))
    for name, ok in (("alignment", lambda a: isinstance(a, dict) and _str_list(a.get("aligned", []))
                      and _str_list(a.get("opposed", [])) and isinstance(a.get("basis_quote", ""), str)),
                     ("state", lambda s: isinstance(s, str))):
        value = reply.get(name)
        if isinstance(value, dict):
            for aid, v in value.items():
                if ok(v):
                    clean[name][str(aid)] = v
                else:
                    apart.append(((part, {"part": "%s %s" % (name, aid)}), (malformed, {}), v))
        elif value is not None:
            apart.append(((part, {"part": name}), (malformed, {}), value))
    return clean, apart


def _is_change(entry, checked):
    return bool(checked and entry and entry.get("stance") == "counter" and entry.get("wording"))


def _entry_lines(entry, row, pid, *, applied):
    """The lines that say one advice entry, in the render's language; `applied` says its wording is a tracked change."""
    lines = [_t("Stance: {stance}. Conflict with your position: {conflict}.",
                stance=localization.label(entry.get("stance") or "-"),
                conflict=localization.label(entry.get("conflict") or "-"))]
    if entry.get("wording"):
        lines.append(_t("Suggested wording: {wording}" if applied else "Suggested wording (not applied): {wording}",
                        wording=entry["wording"]))
    if entry.get("rationale"):
        lines.append(_t("Reasoning, as the model gave it: {text}", text=entry["rationale"]))
    if entry.get("changes"):
        lines.append(_t("What it changes, as the model gave it: {text}", text=entry["changes"]))
    if entry.get("basis_quote"):
        lines.append(_t("Quote: \"{quote}\"", quote=entry["basis_quote"]))
    if entry.get("basis"):
        lines.append(_t("Rests on: {basis}.", basis=localization.label(entry["basis"])))
    if entry.get("reasons"):
        lines.append(_t("Passages and positions cited: {ids}.", ids=", ".join(entry["reasons"])))
    audits = row.get("audit")
    audit = audits.get(pid) if isinstance(audits, dict) else None
    if isinstance(audit, str) and audit:
        lines.append(_t("Second model's audit of this advice: {label}.", label=localization.label(audit)))
    if isinstance(entry.get("from"), dict):
        lines.append(_t("Labels taken from: {sources}.",
                        sources=", ".join("%s %s" % (k, v) for k, v in sorted(entry["from"].items()))))
    return lines


def mark_lines(row, pid, loud_only=False):
    """Python's marks on one proposal as lines; none for a row of any form but neg_advisor_marked.py's."""
    if not isinstance(row.get("marks"), dict):
        return []
    import neg_advisor_marked
    return neg_advisor_marked.mark_lines(row["marks"].get(pid), loud_only)


def held_back(row, gates):
    """The quote gate's results, a marked answer's weak quote failing it: no tracked change rests on one."""
    if not isinstance(row.get("marks"), dict):
        return gates
    import neg_advisor_marked
    weak = {pid for pid, marks in row["marks"].items() for m in marks if m["code"] in neg_advisor_marked.WEAK_QUOTE}
    return {pid: dict(g, passed=False, reason="weak_quote") if pid in weak else g for pid, g in gates.items()}


def marked_heading(key, **values):
    import neg_advisor_marked
    return _t(neg_advisor_marked.HEADINGS[key], **values)


class NegAdviceDocxBuilder(docx_builder.AmendmentDocxBuilder):
    """docx_builder's page, revision marks and comments part, laid out on one advice item's document."""

    def __init__(self, *, config, prompt, row):
        self.config, self.prompt, self.row = config, prompt, row
        self.item = prompt["item"]
        super().__init__(title=self.item["item_id"], body_text="", amendments=[])
        self.counts = {"tracked_changes": 0, "comments": 0, "apart": 0, "no_entry": 0, "malformed": 0,
                       "unread": False}

    def _plain(self, text, italic=False):
        p = self.doc.add_paragraph()
        docx_builder._apply_para_direction(p, text)
        p._p.append(self._make_run(text, italic=italic))
        return p

    def _bold(self, lines):
        for line in lines:
            for run in self._plain(line).runs:
                run.bold = True

    def _loud_section(self):
        """The loud marks (a red-line accept), first thing in the draft; nothing for an answer without marks."""
        lines = [line for pid in self.row.get("marks") or {} for line in mark_lines(self.row, pid, loud_only=True)]
        if lines:
            self._add_header(marked_heading("loud"))
            self._bold(lines)

    def _whole_replies(self):
        """A marked answer's replies, each whole, last in the draft; nothing for an answer without marks."""
        if not isinstance(self.row.get("marks"), dict):
            return
        self._add_header(marked_heading("whole"))
        for pid, raw in self.row["raw"].items():
            self._bold([marked_heading("one", id=pid)])
            for line in mark_lines(self.row, pid) if raw is None else [_t(MODEL_MARK)] + raw.split("\n"):
                self._plain(line)

    def _proposal(self, proposal, entry, checked):
        """One proposal paragraph: its id, then its text, with a tracked change when the checked advice proposes one
        and a margin comment when the advice is checked; its plain text otherwise."""
        p = self.doc.add_paragraph()
        pe = p._p
        docx_builder._apply_para_direction(pe, proposal["text"])
        pe.append(self._make_run("%s: " % proposal["id"]))
        if not (checked and entry):
            pe.append(self._make_run(proposal["text"]))
            self._bold(mark_lines(self.row, proposal["id"], loud_only=True))
            return
        change = _is_change(entry, checked)
        mark = QUOTE_CHECKED_MARK if change else QUOTE_CHECKED_COMMENT_MARK
        body = "\n".join([_t(mark), _t("Proposal {id}", id=proposal["id"])]
                         + mark_lines(self.row, proposal["id"])
                         + _entry_lines(entry, self.row, proposal["id"], applied=change))
        cid = self._new_comment(body, PROVENANCE)
        self.counts["comments"] += 1
        pe.append(self._make_comment_range_start(cid))
        if change:
            pe.append(self._make_del_run(proposal["text"], PROVENANCE))
            pe.append(self._make_ins_run(entry["wording"], PROVENANCE))
            self.counts["tracked_changes"] += 1
        else:
            pe.append(self._make_run(proposal["text"]))
        pe.append(self._make_comment_range_end(cid))
        pe.append(self._make_comment_reference(cid))
        self._bold(mark_lines(self.row, proposal["id"], loud_only=True))

    def _apart(self, heading, lines):
        """One unchecked model item, apart: its heading, the mark on its own line, then what it says."""
        self.counts["apart"] += 1
        for run in self._plain(heading).runs:
            run.bold = True
        self._plain(_t(MODEL_MARK), italic=True)
        if isinstance(self.row.get("marks"), dict):   # free text of several lines, kept as written
            lines = [part for line in lines for part in line.split("\n")]
        for line in lines:
            self._plain(line)

    @localization.presentation
    def build(self, output_path):
        import neg_advisor as na
        item, reply = self.item, self.row.get("reply")
        # The title is made here, inside the render's language, not when the builder was made.
        self.title = _t("Negotiation advice draft: {item}", item=item["item_id"])
        self._add_title()
        persona = item.get("persona") or {}
        self._plain(_t("Advice for {persona}, round {round}.", persona=persona.get("id", "?"),
                       round=item.get("round", "?")))
        self._loud_section()
        self._ensure_comments_part()
        readable = isinstance(reply, dict)
        # Only the well-formed parts are laid on the text or gated; every other part is shown apart below.
        given = set(reply["proposals"]) if readable and isinstance(reply.get("proposals"), dict) else set()
        reply, malformed = sanitise(reply, set(na.proposal_ids_in_order(item))) if readable else (None, [])
        entries = reply["proposals"] if readable else {}
        gates = held_back(self.row, gate(self.config, self.prompt, reply)) if readable else {}
        self._add_header(_t("Draft text with the advice's tracked changes"))
        self._plain(_t("Only a counter-proposal with its own wording, whose quote Python found in the document, is a "
                       "tracked change. Every other piece of advice is a comment, or is listed apart below."),
                    italic=True)
        if not readable:
            self.counts["unread"] = True
            self._plain(_t("The advice reply could not be read, so no advice is shown."))
        for art in item.get("articles") or []:
            self._add_header(_t("Article {id}: {title}", id=art["id"], title=art.get("title", "")))
            for para in art.get("paragraphs") or []:
                self._plain("%s: %s" % (para["id"], para["text"]))
            if art.get("proposals"):
                self._plain(_t("Proposals"), italic=True)
            for proposal in art.get("proposals") or []:
                pid = proposal["id"]
                self._proposal(proposal, entries.get(pid), (gates.get(pid) or {}).get("passed"))
        # Apart: every entry the gate did not pass, then the rest of the reply.
        self._add_header(_t("Advice a model wrote that Python did not check"))
        self._plain(_t("Nothing here is applied to the text above."), italic=True)
        missing = []
        for pid in na.proposal_ids_in_order(item):
            entry, g = entries.get(pid), gates.get(pid) or {}
            if not readable:
                continue
            if entry is None:
                if pid not in given:   # an entry set apart as malformed was given, and is shown below
                    missing.append(pid)
                continue
            if g.get("passed"):
                continue
            lines = mark_lines(self.row, pid) + _entry_lines(entry, self.row, pid, applied=False)
            lines.append(_t("Why Python did not check it: {why}", why=_t(GATE_WORDS.get(g.get("reason"), "-"))))
            self._apart(_t("Proposal {id}", id=pid), lines)
        for (head, head_values), (why, why_values), raw in malformed:
            self.counts["malformed"] += 1
            self._apart(_t(head, **head_values),
                        [_t("Why it is set apart: {why}", why=_t(why, **why_values)),
                         _t("As the model gave it: {text}", text=_raw(raw))])
        self.counts["no_entry"] = len(missing)
        if missing:
            self._plain(_t("No advice was given on: {ids}.", ids=", ".join(missing)))
        if readable:
            trades = reply["trades"]
            if trades:
                self._apart(_t("Trades suggested"), [_t("Give {give} for {get}.", give=t["give"], get=t["get"])
                                                     for t in trades])
            if reply["approach"]:
                self._apart(_t("Parties to approach first: {ids}.", ids=", ".join(reply["approach"])), [])
            for aid, a in sorted(reply["alignment"].items()):
                lines = [_t("Aligned: {aligned}. Opposed: {opposed}.",
                            aligned=", ".join(a.get("aligned") or []) or _t("(none)"),
                            opposed=", ".join(a.get("opposed") or []) or _t("(none)"))]
                if a.get("basis_quote"):
                    lines.append(_t("Quote: \"{quote}\"", quote=a["basis_quote"]))
                self._apart(_t("Alignment on article {id}", id=aid), lines)
            for aid, state in sorted(reply["state"].items()):
                self._apart(_t("State of article {id}: {state}.", id=aid, state=localization.label(state)), [])
        self._whole_replies()
        self._flush_comments()
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(output_path))
        return output_path


def render(prompts_value, answers_value, item_id, out, *, group=DEFAULT_GROUP, output_language="en"):
    """Write the draft for one item; returns its counts (tracked changes, comments, items apart, proposals with no
    advice, whether the reply was unreadable)."""
    config, prompt, row = advice_inputs(prompts_value, answers_value, item_id, group)
    builder = NegAdviceDocxBuilder(config=config, prompt=prompt, row=row)
    builder.build(Path(out), output_language=output_language)
    return dict(builder.counts)


SIDECAR_SCHEMA = "neg-advice-docx-source-v1"
SIDECAR_SUFFIX = ".source.json"


def sidecar_path(docx_path):
    """The small record beside a draft: <name>.docx.source.json."""
    docx_path = Path(docx_path)
    return docx_path.with_name(docx_path.name + SIDECAR_SUFFIX)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_sidecar(docx_path):
    """The draft's source record, held to the draft's own bytes; Refused when missing, of another schema, or stale."""
    path = sidecar_path(docx_path)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Refused("refused: no readable source record %s beside the draft" % path.name)
    if not isinstance(value, dict) or value.get("schema") != SIDECAR_SCHEMA or not isinstance(value.get("item_id"), str):
        raise Refused("refused: %s is not a %s record" % (path.name, SIDECAR_SCHEMA))
    if value.get("docx_sha256") != _sha(docx_path):
        raise Refused("refused: the draft is not the one its source record describes")
    return value


def render_files(prompts_path, answers_path, item_id, out, *, group=DEFAULT_GROUP, output_language="en"):
    """Render, then write the source record beside the draft: the item id, the group and the SHA-256 of both
    inputs and of the draft (the demo reads it, tools/build_demo.py)."""
    out = Path(out).resolve()
    if out.suffix.lower() != ".docx":
        raise Refused("refused: the output must be a .docx file, not %s" % out.name)
    inputs = {Path(prompts_path).resolve(), Path(answers_path).resolve()}
    if out in inputs or sidecar_path(out) in inputs:
        raise Refused("refused: the output would overwrite an input")
    counts = render(_read(prompts_path), _read(answers_path), item_id, out, group=group,
                    output_language=output_language)
    sidecar_path(out).write_text(json.dumps({
        "schema": SIDECAR_SCHEMA, "item_id": item_id, "group": group, "output_language": output_language,
        "prompts_sha256": _sha(prompts_path), "answers_sha256": _sha(answers_path), "docx_sha256": _sha(out)},
        indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render one saved negotiation advice answer as a Word draft with "
                                                 "tracked changes and comments (no model, no score).")
    parser.add_argument("--prompts", required=True, type=Path, help="the prompts file the answer was made from")
    parser.add_argument("--answers", required=True, type=Path, help="the answers (or composed answers) file")
    parser.add_argument("--item", required=True, help="the item id to render")
    parser.add_argument("--out", required=True, type=Path, help="the .docx to write")
    parser.add_argument("--group", default=DEFAULT_GROUP, help="the answer group (default system_advice)")
    parser.add_argument("--output-language", default="en", choices=("en", "tr"))
    args = parser.parse_args(argv)
    try:
        counts = render_files(args.prompts, args.answers, args.item, args.out, group=args.group,
                              output_language=args.output_language)
    except Refused as e:
        print(str(e), file=sys.stderr)
        return 2
    print(json.dumps(dict(counts, out=args.out.name), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
