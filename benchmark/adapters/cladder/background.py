"""CLadder with background (D-1339): the dataset's background sentence as the document's first text.

The registered CLadder build (version label "graph withheld") reads `given_info` and `question` only
(adapter.py TEXT_FIELDS), so no document states the causal graph. D-1339 adds the dataset's own background
sentence, looked up by the record's `model_id` in the release's metadata file, as a new version labelled
"CLadder with background". adapter.py is frozen (CAUSAL_PROBE_PLAN.md freeze table, check 823) and is not
edited: this module writes a derived release file that the frozen adapter builds unchanged, and the same
file is what role B's pinned leakage check (tools/loop/causal_b_check.py) reads, so the text that is
fingerprinted is the text that is built.

The switch is `--background off|on`, off by default. Off writes nothing: the registered input is built as
it was, byte for byte. On, each record's `given_info` becomes the rendered sentence, one line feed, and the
record's own `given_info` (each stripped), so the frozen adapter's document text is
background, given information, question, in that order, in one part.

What reaches a bundle: the rendered sentence only (the metadata entry's `background` string, CRLF read as
LF, stripped). `model_id` is the lookup key and never enters the text; `graph_id`, `story_id`, `desc_id`,
`reasoning` and `groundtruth` stay where adapter.py's NEVER_IN_A_BUNDLE keeps them. A metadata entry with no
usable sentence (missing, empty, or two different sentences for one model id) is skipped and counted when no
record uses it; a record whose model id needs one refuses the whole file and writes a refusal record (counts and
the model ids, private to role B). A refusal record never overwrites an earlier one: it takes the next free
name.

Leakage review (role B, who may read the answer key): `review` writes a private table of every distinct
sentence (its text, item counts, answer counts overall and by query type, digit and percent marks, counts of
answer words and direction words, items whose own model or graph id is a word of it) and a verdict template;
role B reads each sentence against its items' answers and graphs and fills REVIEW_QUESTIONS. A sentence giving
only the graph's edges is allowed (D-1339). `review-count` refuses an unfilled verdict, writes counts only, and
exits EXIT_STOP when any sentence is flagged or holds its own model or graph id.

Usage (role B):
  py -3.12 -X utf8 benchmark/adapters/cladder/background.py derive --input <release.json> --metadata <meta.json>
      --background on --sample <draw file> --out <derived.json> --manifest <manifest.json> --refusal <refusal.json>
  py -3.12 -X utf8 benchmark/adapters/cladder/background.py review --input <release.json> --metadata <meta.json>
      --sample <draw file> --table <private table.json> --template <verdicts.json>
  py -3.12 -X utf8 benchmark/adapters/cladder/background.py review-count --table <private table.json>
      --verdicts <verdicts.json> --out <counts.json>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from cladder import adapter  # noqa: E402  the frozen adapter, unchanged
from common import compare, ids  # noqa: E402

SWITCH_VALUES = ("off", "on")
DEFAULT = "off"
VERSION_LABELS = {"off": "graph withheld", "on": "CLadder with background"}
DECISION = "D-1339"
METADATA_KEY = "model_id"          # the release's meta field the sentence is keyed by
METADATA_FIELD = "background"      # the metadata entry's sentence field
TARGET_FIELD = "given_info"        # adapter.TEXT_FIELDS[0]: the sentence goes before it
SCHEMA = "cladder-background-v1"
REVIEW_SCHEMA = "cladder-background-review-v2"
# The leakage review's questions: role B reads each sentence against its items' answers and graphs. A sentence that
# gives only the causal graph's edges is allowed (D-1339); any question answered true flags the sentence.
REVIEW_QUESTIONS = (
    "states_answer",          # says, or makes plain, the yes or no answer of any of its items
    "states_value",           # a probability, a number, or the value of a quantity an item asks about
    "states_direction",       # the direction or sign of an effect
    "states_effect_nonzero",  # whether the queried effect exists or is nonzero, beyond the edge list
    "graph_mismatch",         # does not match an item's own graph: an edge wrong, added or missing
    "values_or_wording",      # what the variable values mean, or commonsense or anti-commonsense wording implying an answer
    "beyond_graph",           # anything else answer-bearing beyond which variable has a direct effect on which
)
# Words counted beside the hand verdicts: a count for the reader, never a decision.
ANSWER_WORDS = ("yes", "no")
DIRECTION_WORDS = ("increase", "increases", "increased", "decrease", "decreases", "decreased", "more", "less",
                   "likely", "unlikely", "likelihood")
EXIT_REFUSED = 2
EXIT_STOP = 3     # review-count: the counts are written, and a flagged sentence or an own id word stops the line


class Refused(ValueError):
    """A refusal with its record (counts, and for a missing background the model ids, private to role B)."""

    def __init__(self, message, record=None):
        super().__init__(message)
        self.record = dict(record or {}, schema=SCHEMA, refused=True, reason=message)


def sha_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def render(value) -> str:
    """The sentence as it reaches a bundle: a string, CRLF read as LF, stripped, never empty."""
    if not isinstance(value, str):
        raise Refused("a background is not a string")
    text = value.replace("\r\n", "\n").strip()
    if not text:
        raise Refused("a background is empty")
    return text


def _render_or_none(value):
    """The rendered sentence, or None for an entry with no usable sentence (counted; refused only when used)."""
    if not isinstance(value, str) or not value.replace("\r\n", "\n").strip():
        return None
    return render(value)


def _key(value) -> str:
    return ids.key_string(value if isinstance(value, int) and not isinstance(value, bool) else str(value).strip())


class Backgrounds(dict):
    """{model id as ids.key_string: rendered sentence}, usable entries only. `empty` holds the model ids whose
    entries have no usable sentence and `conflicts` those with two different sentences (or one empty and one
    not); neither is in the mapping, so a record that needs one is refused, while an entry no record uses is only
    counted."""

    def __init__(self):
        super().__init__()
        self.entries, self.empty, self.conflicts = 0, set(), set()

    def unused(self, used_ids) -> dict:
        used_ids = set(used_ids)
        return {"metadata_entries": self.entries,
                "unused_empty_entries": len(self.empty - used_ids),
                "unused_conflict_entries": len(self.conflicts - used_ids),
                "unused_model_ids": len((set(self) | self.empty | self.conflicts) - used_ids)}


def read_metadata(path) -> Backgrounds:
    """A list of entries holding METADATA_KEY, or a mapping from model id to an entry (or to the sentence
    itself)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, list):
        if not all(isinstance(e, dict) and METADATA_KEY in e for e in data):
            raise Refused("a metadata entry lacks %s" % METADATA_KEY)
        pairs = [(e[METADATA_KEY], e.get(METADATA_FIELD)) for e in data]
    elif isinstance(data, dict):
        pairs = [(k, v.get(METADATA_FIELD) if isinstance(v, dict) else v) for k, v in data.items()]
    else:
        raise Refused("the metadata file is neither a list nor a mapping")
    out = Backgrounds()
    out.entries = len(pairs)
    texts = {}
    for key, value in pairs:
        texts.setdefault(_key(key), set()).add(_render_or_none(value))
    for mid, found in texts.items():
        if found == {None}:
            out.empty.add(mid)
        elif len(found) > 1:
            out.conflicts.add(mid)
        else:
            out[mid] = found.pop()
    return out


def model_key(record) -> str:
    meta = record.get(adapter.META_FIELD)
    if not isinstance(meta, dict) or METADATA_KEY not in meta:
        raise Refused("a record lacks %s.%s" % (adapter.META_FIELD, METADATA_KEY))
    return _key(meta[METADATA_KEY])


def lookup(record, backgrounds):
    """The rendered sentence for a record, or None when its model id has no usable one."""
    return backgrounds.get(model_key(record))


def _join(sentence, given) -> str:
    return sentence + "\n" + given


def _off(records):
    return records


def apply(records, backgrounds, switch=DEFAULT):
    """(records, report). Off: the records themselves. On: each record's TARGET_FIELD holds the sentence
    first; a record with no usable background refuses all."""
    if switch not in SWITCH_VALUES:
        raise Refused("the background switch is %r, not one of %s" % (switch, "|".join(SWITCH_VALUES)))
    if switch == "off":
        return _off(records), {"background": "off", "version": VERSION_LABELS["off"], "records": len(records)}
    if adapter.TEXT_FIELDS[0] != TARGET_FIELD:
        raise Refused("the frozen adapter's first text field is not %s" % TARGET_FIELD)
    missing, out, used = [], [], set()
    for r in records:
        sentence = lookup(r, backgrounds)
        if not sentence:
            missing.append(model_key(r))
            continue
        given = str(r.get(TARGET_FIELD, "")).replace("\r\n", "\n").strip()
        if not given:
            raise Refused("a record's %s is empty" % TARGET_FIELD)
        used.add(sentence)
        out.append(dict(r, **{TARGET_FIELD: _join(sentence, given)}))
    empty, conflicts = getattr(backgrounds, "empty", set()), getattr(backgrounds, "conflicts", set())
    if missing:
        raise Refused("%d record(s) have no usable background for their model id" % len(missing),
                      {"records_missing": len(missing), "model_ids_missing": sorted(set(missing)),
                       "model_ids_empty_entry": sorted(set(missing) & empty),
                       "model_ids_conflicting_entries": sorted(set(missing) & conflicts),
                       "metadata_entries": getattr(backgrounds, "entries", None)})
    used_ids = {model_key(r) for r in records}
    report = {"background": "on", "version": VERSION_LABELS["on"], "records": len(out),
              "distinct_backgrounds": len(used), "model_ids": len(used_ids)}
    if isinstance(backgrounds, Backgrounds):
        report.update(backgrounds.unused(used_ids))
    return out, report


def _read_release(path, sample=None) -> list:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise Refused("expected a list of question records")
    return compare.keep_sampled(rows, sample, adapter._id)


def _write_json(path, data):
    path = Path(path)
    if path.exists():
        raise Refused("will not overwrite " + path.name)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _free_name(path) -> Path:
    """The path itself or, when a file of that name exists already, the first `<stem>.<n><suffix>` that does not:
    a refusal record is never dropped and never overwrites an earlier one."""
    path = Path(path)
    stem, n, found = path.stem, 0, path
    while found.exists():
        n += 1
        found = path.with_name("%s.%d%s" % (stem, n, path.suffix))
    return found


def _write_refusal(path, record) -> Path:
    where = _free_name(path)
    with open(where, "x", encoding="utf-8") as fh:
        fh.write(json.dumps(record, indent=1) + "\n")
    return where


def derive(args) -> int:
    if args.background == "off":
        print(json.dumps({"background": "off", "version": VERSION_LABELS["off"],
                          "written": None, "note": "build from the registered input unchanged"}))
        return 0
    written = False
    try:
        rows = _read_release(args.input, args.sample)
        derived, report = apply(rows, read_metadata(args.metadata), "on")
        _write_json(args.out, derived)
        written = True
        flat = adapter.read_source(args.out)          # the frozen reader accepts the derived file
        if len(flat) != len(rows):
            raise Refused("the frozen reader read a different number of records")
    except (ValueError, KeyError, OSError) as exc:
        if written:
            Path(args.out).unlink()                   # only what this call created
        record = exc.record if isinstance(exc, Refused) else Refused(str(exc)).record
        print("refusal record: %s" % _write_refusal(args.refusal, record).name, file=sys.stderr)
        print("refused: %s" % exc, file=sys.stderr)
        return EXIT_REFUSED
    manifest = dict(report, schema=SCHEMA, decision=DECISION, input_sha256=sha_file(args.input),
                    metadata_sha256=sha_file(args.metadata),
                    sample_sha256=sha_file(args.sample) if args.sample else None,
                    out_sha256=sha_file(args.out))
    _write_json(args.manifest, manifest)
    print(json.dumps({k: manifest[k] for k in ("version", "records", "distinct_backgrounds", "out_sha256")}))
    return 0


_DIGIT = re.compile(r"\d")


def review_table(rows, backgrounds) -> dict:
    """The private table: one row per distinct sentence (text, items, answers overall and by query type, digit
    and percent marks, answer and direction word counts, items whose own model or graph id is a word of it)."""
    table = {}
    for r in rows:
        sentence = lookup(r, backgrounds)
        if not sentence:
            raise Refused("a record has no usable background for its model id", {"records_missing": 1})
        sid = hashlib.sha256(sentence.encode("utf-8")).hexdigest()[:12]
        words = re.findall(r"\w+", sentence.lower())
        row = table.setdefault(sid, {"sentence": sentence, "items": 0, "answers": {}, "by_query_type": {},
                                     "digits": bool(_DIGIT.search(sentence)), "percent": "%" in sentence,
                                     "answer_words": sum(1 for w in words if w in ANSWER_WORDS),
                                     "direction_words": sum(1 for w in words if w in DIRECTION_WORDS),
                                     "own_id_words": 0})
        answer = str(r.get(adapter.LABEL_FIELD, "")).strip().lower()
        qtype = str(r[adapter.META_FIELD].get(adapter.QUERY_FIELD, "")).strip()
        row["items"] += 1
        row["answers"][answer] = row["answers"].get(answer, 0) + 1
        per = row["by_query_type"].setdefault(qtype, {})
        per[answer] = per.get(answer, 0) + 1
        own = [str(r[adapter.META_FIELD].get(k, "")).lower() for k in ("model_id", "graph_id")]
        row["own_id_words"] += int(any(w and w in set(words) for w in own))
    return {"schema": REVIEW_SCHEMA, "sentences": dict(sorted(table.items()))}


def _flagged(verdict) -> bool:
    return any(verdict[q] for q in REVIEW_QUESTIONS)


def _stop_reasons(flagged, own) -> list:
    return (["flagged sentences"] if flagged else []) + (["own id words"] if own else [])


def review_counts(table, verdicts) -> dict:
    """Counts only: sentences, items, flagged sentences and items, the structural marks, and `stop` (the reasons
    the line stops: a flagged sentence, a sentence holding its own model or graph id)."""
    rows, given = table["sentences"], verdicts.get("verdicts", {})
    if set(given) != set(rows):
        raise Refused("the verdicts do not cover exactly the table's sentences")
    for sid, v in given.items():
        if not isinstance(v, dict) or any(not isinstance(v.get(q), bool) for q in REVIEW_QUESTIONS):
            raise Refused("a verdict is not filled: every question needs true or false")
    flagged = [sid for sid in rows if _flagged(given[sid])]
    own = sum(r["own_id_words"] for r in rows.values())
    stop = _stop_reasons(len(flagged), own)
    return {"schema": REVIEW_SCHEMA, "decision": DECISION, "sentences": len(rows),
            "items": sum(r["items"] for r in rows.values()),
            "flagged_sentences": len(flagged), "flagged_items": sum(rows[s]["items"] for s in flagged),
            "flagged_by_question": {q: sum(1 for s in rows if given[s][q]) for q in REVIEW_QUESTIONS},
            "sentences_with_digits": sum(1 for r in rows.values() if r["digits"]),
            "sentences_with_percent": sum(1 for r in rows.values() if r["percent"]),
            "sentences_with_answer_words": sum(1 for r in rows.values() if r["answer_words"]),
            "sentences_with_direction_words": sum(1 for r in rows.values() if r["direction_words"]),
            "sentences_one_answer_only": sum(1 for r in rows.values() if r["items"] > 1 and len(r["answers"]) == 1),
            "items_own_id_word": own, "stop": stop}


def review(args) -> int:
    try:
        table = review_table(_read_release(args.input, args.sample), read_metadata(args.metadata))
        _write_json(args.table, table)
        _write_json(args.template, {"schema": REVIEW_SCHEMA, "questions": list(REVIEW_QUESTIONS),
                                    "verdicts": {sid: dict({q: None for q in REVIEW_QUESTIONS}, note="")
                                                 for sid in table["sentences"]}})
    except (ValueError, KeyError, OSError) as exc:
        print("refused: %s" % exc, file=sys.stderr)
        return EXIT_REFUSED
    print(json.dumps({"sentences": len(table["sentences"])}))
    return 0


def review_count(args) -> int:
    try:
        read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
        counts = review_counts(read(args.table), read(args.verdicts))
        _write_json(args.out, counts)
    except (ValueError, KeyError, OSError) as exc:
        print("refused: %s" % exc, file=sys.stderr)
        return EXIT_REFUSED
    print(json.dumps(counts))
    return EXIT_STOP if counts["stop"] else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="cladder background")
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("derive")
    d.add_argument("--input", required=True)
    d.add_argument("--metadata")
    d.add_argument("--background", choices=SWITCH_VALUES, default=DEFAULT)
    d.add_argument("--sample")
    d.add_argument("--out")
    d.add_argument("--manifest")
    d.add_argument("--refusal")
    r = sub.add_parser("review")
    for name in ("--input", "--metadata", "--table", "--template"):
        r.add_argument(name, required=True)
    r.add_argument("--sample")
    c = sub.add_parser("review-count")
    for name in ("--table", "--verdicts", "--out"):
        c.add_argument(name, required=True)
    args = parser.parse_args(argv)
    if args.command == "derive":
        if args.background == "on" and not all((args.metadata, args.out, args.manifest, args.refusal)):
            parser.error("--background on needs --metadata, --out, --manifest and --refusal")
        return derive(args)
    return review(args) if args.command == "review" else review_count(args)


if __name__ == "__main__":
    sys.exit(main())
