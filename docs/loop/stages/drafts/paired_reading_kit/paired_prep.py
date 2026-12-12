"""PREP of the paired reading (D-1377; design PAIRED_READING_DESIGN_20261209.md sections 2, 3, 4, 6.1 steps 0 and 1).
Python standard library only. No model, no network. Counts only on stdout and in hand-backs.

    survey  --config CFG --handback OUT
        Counts-only first step (design 6.1 step 0): the item set file's SHA-256 (raw and LF-folded), the SHA-256 of
        the sorted selected ids joined by LF, item counts, the item field NAMES with counts, per arm the items found
        and the counts of no-text, raw-text and object answers and of unknown keys or unclassified lines, and the
        cloud model id read from the cloud run's record (D-1406). Writes only OUT (exclusive create).

    build   --config CFG --run-root DIR --handback OUT [--rule FILE] --expect-rule-sha256 H [--salt HEX]
        The blind build (design 6.1 step 1): item set SHA-256 check, answers split and rendered through the
        whitelists, scrub and its fixed remedy, auto ties, pairing, counterbalanced sides, sessions of 3 or 4 items,
        swap sessions, the map (control only), the build id (first 16 hex of the map's SHA-256), every reader folder
        (PAIRS.md, the rule, the request) and every session's reader settings file. --salt is for fixtures only;
        without it the salt is 16 random bytes from the secrets module. Exclusive create: if any target exists,
        nothing is written.

Configuration: see kit_config.example.json."""
import argparse
import json
import re
import secrets
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paired_common import (ARMS, MODEL_ID_RE, NO_TEXT_LINE, SCRUB_TOKEN, UNPARSED_LINE, Refused, arm_pairs, dump_json,  # noqa: E402
                           item_hash, kit_commit, load_json, master_seed, run_main, sha_bytes, sha_file, stream,
                           write_all_exclusive)
import paired_sessions  # noqa: E402

RULE_DEFAULT = HERE / "PAIRED_READING_RULE.md"
SESSION_CAP = 4   # sessions hold 3 or 4 items (partition)


# ---------------------------------------------------------------- configuration and inputs

def load_config(path):
    cfg = load_json(path)
    if cfg.get("schema") != "paired-kit-config-v1":
        raise Refused("the configuration is not paired-kit-config-v1")
    arms = cfg.get("arms") or {}
    if sorted(arms) != sorted(ARMS):
        raise Refused("the configuration must name exactly the six arms")
    return cfg


def ids_sha(ids):
    """The records' id digest: SHA-256 over the sorted ids, each followed by LF (nd36c_build.py ids_sha)."""
    return sha_bytes("".join(i + "\n" for i in sorted(ids)).encode("utf-8"))


def set_dir_items(path):
    """{id: path of items/<id>/item.json} of an item-set folder (D-1414 (1))."""
    root = Path(path) / "items"
    if not root.is_dir():
        raise Refused("the item set folder holds no items folder")
    out = {}
    for d in sorted(root.iterdir()):
        if d.is_dir() and (d / "item.json").is_file():
            out[d.name] = d / "item.json"
    return out


def set_digest(icfg):
    """The SHA-256 the lead records from the survey: a file's SHA-256, or for a folder the SHA-256 over the sorted
    lines '<id> <SHA-256 of items/<id>/item.json>'."""
    path = Path(icfg["path"])
    if icfg.get("format") == "set_dir":
        files = set_dir_items(path)
        return sha_bytes("".join("%s %s\n" % (i, sha_file(f)) for i, f in sorted(files.items())).encode("utf-8"))
    return sha_file(path)


def load_items(icfg):
    path = Path(icfg["path"])
    fmt = icfg.get("format", "jsonl")
    idf = icfg.get("id_field", "item_id")
    if fmt == "set_dir":
        files = set_dir_items(path)
        want = icfg.get("expect_ids_sha256")
        if not want or ids_sha(files) != want.lower():
            raise Refused("the item set folder's ids are not the recorded set (count %d or digest)" % len(files))
        out = {}
        for i, f in files.items():
            r = json.loads(f.read_text(encoding="utf-8-sig"))
            if not isinstance(r, dict) or str(r.get(idf, i)) != i:
                raise Refused("an item.json names another item or is not an object")
            out[i] = r
        return out
    if not path.is_file():
        raise Refused("the item set file is missing")
    text = path.read_text(encoding="utf-8-sig")
    if fmt == "jsonl":
        records = [json.loads(x) for x in text.splitlines() if x.strip()]
    elif fmt == "json_list":
        records = json.loads(text)
        if isinstance(records, dict) and isinstance(icfg.get("list_key"), str):
            records = records[icfg["list_key"]]
    elif fmt == "json_map":
        records = [dict(v, **{idf: k}) for k, v in json.loads(text).items()]
    else:
        raise Refused("unknown item set format")
    out = {}
    for r in records:
        if not isinstance(r, dict) or idf not in r:
            raise Refused("an item record has no id field")
        key = str(r[idf])
        if key in out:
            raise Refused("an item id occurs twice in the set file")
        out[key] = r
    return out


def ids_from_prompts(sel):
    """The selected ids from prompts files, each held to its SHA-256 first, read by item_id only; their sorted-id
    digest must equal expect_ids_sha256 (D-1414 (2))."""
    files, shas = sel.get("files") or [], sel.get("files_sha256") or []
    if not files or len(files) != len(shas):
        raise Refused("select_from_prompts needs one SHA-256 per file")
    ids = set()
    for f, want in zip(files, shas):
        p = Path(f)
        if not p.is_file() or sha_file(p) != want.lower():
            raise Refused("a prompts file is missing or not at its SHA-256")
        try:
            ids |= {str(x["item_id"]) for x in json.loads(p.read_text(encoding="utf-8-sig"))["prompts"]}
        except (ValueError, KeyError, TypeError):
            raise Refused("a prompts file is not a prompts file")
    if ids_sha(ids) != str(sel.get("expect_ids_sha256", "")).lower():
        raise Refused("the prompts files name %d ids whose digest is not the recorded one" % len(ids))
    return sorted(ids)


def selected_ids(icfg):
    if icfg.get("select_from_prompts"):
        return ids_from_prompts(icfg["select_from_prompts"])
    ids = [str(x) for x in icfg.get("select_ids") or []]
    if not ids or len(set(ids)) != len(ids):
        raise Refused("select_ids is empty or holds a duplicate")
    return ids


def is_glob(entry):
    return isinstance(entry, dict) and "glob" in entry


def expand(entry):
    """A stated root and a glob under it: the matched files, sorted (D-1414 (4))."""
    root = Path(entry["root"])
    if not root.is_absolute():
        raise Refused("a glob root is not absolute")
    return sorted(p for p in root.glob(entry["glob"]) if p.is_file())


def arm_files(acfg, allow_glob=False):
    """The arm's source files: 'path' (one file) or 'paths' (a list); any entry may be a glob only for SURVEY."""
    entries = acfg.get("paths") if "paths" in acfg else [acfg.get("path")]
    out = []
    for e in entries:
        if is_glob(e):
            if not allow_glob:
                raise Refused("an arm source is still a glob; pin its paths from the survey first")
            out += expand(e)
        elif isinstance(e, str) and e:
            out.append(Path(e))
        else:
            raise Refused("an arm source entry is empty")
    return out


def walk_path(value, parts):
    """Every value at a dotted path (lists traversed)."""
    if not parts:
        yield value
        return
    if isinstance(value, list):
        for v in value:
            yield from walk_path(v, parts)
    elif isinstance(value, dict) and parts[0] in value:
        yield from walk_path(value[parts[0]], parts[1:])


def strings_in(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from strings_in(v)
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings_in(v)


def cut_path(value, parts):
    """A copy of value with the dotted path removed (lists traversed)."""
    if isinstance(value, list):
        return [cut_path(v, parts) for v in value]
    if not isinstance(value, dict) or not parts:
        return value
    out = {}
    for k, v in value.items():
        if k == parts[0]:
            if len(parts) == 1:
                continue
            out[k] = cut_path(v, parts[1:])
        else:
            out[k] = v
    return out


def plain(value, indent=0):
    pad = "  " * indent
    if value is None:
        return pad + "(none)"
    if isinstance(value, (str, int, float, bool)):
        return "\n".join(pad + line for line in str(value).splitlines()) if str(value) else pad + "(empty)"
    if isinstance(value, list):
        lines = []
        for v in value:
            body = plain(v, indent + 1).lstrip()
            lines.append(pad + "- " + body)
        return "\n".join(lines) if lines else pad + "(empty list)"
    if isinstance(value, dict):
        lines = []
        for k, v in value.items():
            if isinstance(v, (dict, list)):
                lines.append(pad + "%s:" % k)
                lines.append(plain(v, indent + 1))
            else:
                lines.append(pad + "%s: %s" % (k, "" if v is None else v))
        return "\n".join(lines)
    return pad + str(value)


def render_item(record, icfg):
    """Only whitelisted fields, declared key paths cut out; a missing whitelisted field refuses."""
    labels = icfg.get("field_labels") or {}
    key_paths = [p.split(".") for p in icfg.get("key_paths") or []]
    parts = []
    for field in icfg["render_fields"]:
        if field not in record:
            raise Refused("a whitelisted item field is missing on a selected item")
        value = record[field]
        for kp in key_paths:
            if kp[0] == field and len(kp) > 1:
                value = cut_path(value, kp[1:])
            elif kp[0] == field:
                raise Refused("a key path names a whitelisted field as a whole")
        parts.append("#### %s\n%s" % (labels.get(field, field), plain(value)))
    return "\n\n".join(parts)


def key_values(record, icfg):
    n = int(icfg.get("key_min_chars", 12))
    out = set()
    for kp in icfg.get("key_paths") or []:
        for v in walk_path(record, kp.split(".")):
            for s in strings_in(v):
                s2 = " ".join(s.split())
                if len(s2) >= n:
                    out.add(s2)
    return out


# ---------------------------------------------------------------- answers

ANSWERS_SCHEMA = "neg-advisor-answers-v1"
# v2: tools/reread_replies.py advisor (D-663), which wrote attempt 3's A_*.json and C_*.json (REQUEST_ROLE_S_NEGATT3_SCORE
# steps 4 and 5): the same rows and reply shape, each row with its drops, the file with read_by and models or
# subset_sha256. An arm names its schema; v1 when it names none.
ANSWERS_SCHEMAS = (ANSWERS_SCHEMA, "neg-advisor-answers-v2")


def load_arm(acfg, md_cfg, allow_glob=False):
    """{item id: ("reply"|"unparsed"|"md", payload)}. Formats: jsonl (one file of {item_id, reply}), md, and
    neg_answers (D-1414 (3)): answers files of schema neg-advisor-answers-v1, rows of the arm's group and form advice,
    keyed by item id; a row whose reply is None (it did not parse; no raw text is kept) is "unparsed"."""
    fmt = acfg.get("format", "jsonl")
    files = arm_files(acfg, allow_glob)
    for f in files:
        if not f.is_file():
            raise Refused("an arm source file is missing")
    out = {}
    if fmt == "neg_answers":
        group = acfg.get("group")
        if not group:
            raise Refused("a neg_answers arm names no group")
        want = acfg.get("schema", ANSWERS_SCHEMA)
        if want not in ANSWERS_SCHEMAS:
            raise Refused("a neg_answers arm names an unknown answers schema")
        missing = 0
        for f in files:
            value = json.loads(f.read_text(encoding="utf-8-sig"))
            if not isinstance(value, dict) or value.get("schema") != want:
                raise Refused("an answers file is not of schema %s" % want)
            for row in value.get("rows") or []:
                if not isinstance(row, dict) or row.get("group") != group or row.get("form") != "advice":
                    continue
                key = str(row.get("item_id"))
                if key in out:
                    raise Refused("an item occurs twice in an arm's answers files")
                if "reply" not in row:          # key missing is a broken file, not an unparsed reply (recheck 4)
                    missing += 1
                    continue
                reply = row["reply"]
                out[key] = ("unparsed", None) if reply is None else ("reply", reply)
        if missing:
            raise Refused("%d rows of the arm's group have no reply key" % missing)
        return out
    if len(files) != 1:
        raise Refused("a jsonl or md arm takes exactly one file")
    path = files[0]
    if fmt == "jsonl":
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict) or "item_id" not in row:
                raise Refused("an arm row has no item_id")
            key = str(row["item_id"])
            if key in out:
                raise Refused("an item occurs twice in an arm file")
            out[key] = ("reply", row.get("reply"))
    elif fmt == "md":
        head = re.compile(md_cfg["item_heading"])
        start = re.compile(md_cfg["answer_start"])
        end = re.compile(md_cfg["answer_end"]) if md_cfg.get("answer_end") else None
        cur, inside, lines = None, False, []
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = head.match(line)
            if m:
                if cur is not None:
                    out[cur] = ("md", lines)
                cur = m.group("id")
                if cur in out:
                    raise Refused("an item occurs twice in an arm file")
                inside, lines = False, []
                continue
            if cur is None:
                continue
            if not inside and start.match(line):
                inside = True
                continue
            if inside and end is not None and end.match(line):
                inside = False
                continue
            if inside:
                lines.append(line)
        if cur is not None:
            out[cur] = ("md", lines)
    else:
        raise Refused("unknown arm file format")
    return out


def sanitize(value, fcfg, tally):
    """A kept value with every nested key checked (recheck of 960498df, Medium 2): inside a kept field, at any depth,
    a dict key is kept if it is on keep, entry_keep or nested_keep, removed if it is on drop or entry_drop, and
    counted unknown (the build refuses) otherwise. Dicts inside mixed lists are checked the same way."""
    allowed = set(fcfg.get("keep") or []) | set(fcfg.get("entry_keep") or []) | set(fcfg.get("nested_keep") or [])
    dropped = set(fcfg.get("drop") or []) | set(fcfg.get("entry_drop") or [])
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if k in dropped:
                continue
            if k not in allowed:
                tally["unknown_entry_keys"] += 1
                continue
            out[k] = sanitize(v, fcfg, tally)
        return out
    if isinstance(value, list):
        return [sanitize(v, fcfg, tally) for v in value]
    if isinstance(value, str):
        # a string inside a kept field: JSON in it goes through the same checks, and its lines through the
        # metadata check (review of 35555507, low item)
        parsed = parse_json_text(value)
        if isinstance(parsed, (dict, list)):
            return sanitize(parsed, fcfg, tally)
        check_text(value, {"answer_fields": fcfg}, tally)
    return value


def sanitize_field(k, value, fcfg, tally):
    """A kept top-level field. A field on id_maps is a map keyed by item ids (neg_advisor.parse_advice: proposals by
    proposal id, alignment and state by article id): its keys are kept as written (each checked as text), its values
    go through sanitize; any other field goes through sanitize whole."""
    if k in (fcfg.get("id_maps") or []) and isinstance(value, dict):
        out = {}
        for kk, vv in value.items():
            check_text(str(kk), {"answer_fields": fcfg}, tally)
            out[kk] = sanitize(vv, fcfg, tally)
        return out
    return sanitize(value, fcfg, tally)


def render_object(obj, fcfg, tally):
    keep, drop = list(fcfg.get("keep") or []), set(fcfg.get("drop") or [])
    for k in obj:
        if k not in keep and k not in drop:
            tally["unknown_keys"] += 1
    lines = []
    for k in keep:
        if k not in obj:
            continue
        v = sanitize_field(k, obj[k], fcfg, tally)
        if isinstance(v, list) and v and all(isinstance(e, dict) for e in v):
            lines.append("%s:" % k)
            for n, e in enumerate(v, 1):
                lines.append("  entry %d:" % n)
                lines.append(plain(e, 2))
        elif isinstance(v, (dict, list)):
            lines.append("%s:" % k)
            lines.append(plain(v, 1))
        else:
            lines.append("%s: %s" % (k, "" if v is None else v))
    return "\n".join(lines).strip()


def parse_json_text(text):
    """A string reply that is a JSON object or array, parsed; else None."""
    s = text.strip()
    if not s or s[0] not in "{[":
        return None
    try:
        return json.loads(s)
    except ValueError:
        return None


def metadata_patterns(cfg):
    """Lines of a text reply that look like a metadata field: every drop-list key as `key:` or `"key":`, plus the
    configured text_metadata_line patterns (review MEDIUM 3)."""
    fcfg = cfg.get("answer_fields") or {}
    pats = [re.compile(r'^\s*"?%s"?\s*[:=]' % re.escape(k), re.I) for k in fcfg.get("drop") or []]
    pats += [re.compile(p, re.I) for p in fcfg.get("text_metadata_line") or []]
    return pats


def check_text(text, cfg, tally):
    pats = metadata_patterns(cfg)
    for line in text.splitlines():
        if any(p.search(line) for p in pats):
            tally["metadata_lines"] += 1
    return text


def render_answer(entry, acfg, cfg, tally):
    """(kind, text): kind none, text or object; only no text at all gets the fixed line (design 2.1)."""
    if entry is None:
        tally["missing"] += 1
        return "none", NO_TEXT_LINE
    kind, payload = entry
    if kind == "unparsed":
        return "unparsed", UNPARSED_LINE
    if kind == "md":
        mcfg = cfg.get("md") or {}
        keep = [re.compile(p) for p in mcfg.get("keep_line") or []]
        drop = [re.compile(p) for p in mcfg.get("drop_line") or []]
        kept = []
        for line in payload:
            if any(d.search(line) for d in drop):
                continue
            if acfg.get("mode", "fields") == "raw" or not line.strip() or any(k.search(line) for k in keep):
                kept.append(line)
            else:
                tally["unclassified_lines"] += 1
        text = check_text("\n".join(kept).strip(), cfg, tally)
        return ("text", text) if text else ("none", NO_TEXT_LINE)
    reply = payload
    if reply is None or (isinstance(reply, str) and not reply.strip()):
        return "none", NO_TEXT_LINE
    if isinstance(reply, str):
        parsed = parse_json_text(reply)       # a string holding JSON goes through the whitelist (Medium 2a)
        if parsed is not None and not isinstance(parsed, (str, int, float, bool)):
            reply = parsed
        else:
            return "text", check_text(reply.strip(), cfg, tally)
    fcfg = cfg.get("answer_fields") or {}
    if isinstance(reply, dict):
        text = render_object(reply, fcfg, tally)
        if not text:
            tally["object_without_advice_fields"] += 1
            return "none", NO_TEXT_LINE
        return "object", text
    if isinstance(reply, list):
        parts = []
        for e in reply:
            if isinstance(e, dict):
                parts.append(render_object(e, fcfg, tally))
            elif isinstance(e, list):
                parts.append(plain(sanitize(e, fcfg, tally)))
            elif e is not None:
                parts.append(check_text(str(e), cfg, tally))
        text = "\n\n".join(x for x in parts if x).strip()
        return ("text", text) if text else ("none", NO_TEXT_LINE)
    return "text", check_text(str(reply), cfg, tally)


# ---------------------------------------------------------------- scrub (design 4)

def scrub_patterns(scfg):
    pats = []
    words = [w for w in scfg.get("words_ci") or [] if w]
    if words:
        pats.append(re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in words), re.I | re.U))
    stems = [s for s in scfg.get("stems") or [] if s]
    if stems:
        pats.append(re.compile(r"(?<![A-Za-z0-9_])(?:%s)[\w.]*" % "|".join(re.escape(s) for s in stems), re.I))
    for p in scfg.get("patterns") or []:
        pats.append(re.compile(p, re.I))
    return pats


def hex_hit(token, ids):
    """A hex token of 8 or more characters that is a prefix of a listed id, or that a listed id prefixes."""
    t = token.lower()
    return len(t) >= 8 and any(i.lower().startswith(t) or t.startswith(i.lower()) for i in ids)


def scrub(text, pats, ids):
    """(text, hits). Answer text only; word boundaries; fixed token."""
    hits = 0
    for p in pats:
        text, n = p.subn(SCRUB_TOKEN, text)
        hits += n
    if ids:
        def rep(m):
            nonlocal hits
            if hex_hit(m.group(0), ids):
                hits += 1
                return SCRUB_TOKEN
            return m.group(0)
        text = re.sub(r"\b[0-9a-fA-F]{8,40}\b", rep, text)
    return text, hits


# ---------------------------------------------------------------- survey

NAME_REDACTED = "[name holds an item id]"
NAMES_SHOWN_MAX = 50


def safe_names(names, ids):
    """(names, redacted count, shown): a name holding any item id (case folded) is replaced by NAME_REDACTED; above
    NAMES_SHOWN_MAX names none is shown, counts only (recheck of bd8005fb, item 1)."""
    low = [i.lower() for i in ids if i]
    out, red = [], 0
    for n in names:
        if any(i in n.lower() for i in low):
            out.append(NAME_REDACTED)
            red += 1
        else:
            out.append(n)
    return out, red, len(names) <= NAMES_SHOWN_MAX


def matched(entry, ids=()):
    """{root, glob, count, names_redacted, files}: names relative to the stated root, never content (D-1414 (4)),
    a name holding an item id redacted, no names above NAMES_SHOWN_MAX."""
    files = expand(entry)
    root = Path(entry["root"])
    names, red, shown = safe_names([str(f.relative_to(root)) for f in files], ids)
    out = {"root": str(root), "glob": entry["glob"], "count": len(files), "names_redacted": red}
    if shown:
        out["files"] = names
    else:
        out["files_not_shown"] = "more than %d names: counts only" % NAMES_SHOWN_MAX
    return out


def survey(cfg):
    icfg = cfg["items"]
    path = Path(icfg["path"])
    out = {"schema": "paired-survey-v2"}
    ids, items, known = None, {}, set()
    try:
        if icfg.get("format") == "set_dir":
            out["item_set"] = "folder"
            folder = set_dir_items(path) if path.is_dir() else {}
            known |= set(folder)
            out["items_in_folder"] = len(folder)
            out["item_set_sha256"] = set_digest(icfg) if path.is_dir() else "missing"
            out["folder_ids_sha256"] = ids_sha(folder)   # digest, never the ids (recheck 3)
        elif path.is_file():
            raw = path.read_bytes()
            out["item_set"] = "file"
            out["item_set_sha256"] = sha_bytes(raw)
            out["item_file_sha256_lf"] = sha_bytes(raw.replace(b"\r\n", b"\n"))
        else:
            out["item_set"] = "missing"
        if out["item_set"] != "missing":
            items = load_items(icfg)
            out["item_ids_digest_ok"] = True
    except Refused as exc:
        out["item_set_refused"] = str(exc)
    try:
        ids = selected_ids(icfg)
        out["selected"] = len(ids)
        out["selected_ids_sha256"] = ids_sha(ids)
        out["selected_found_in_set"] = sum(1 for i in ids if i in items)
    except Refused as exc:
        out["selection_refused"] = str(exc)
    known |= set(items) | set(ids or [])
    names = Counter()
    for i in ids or []:
        if i in items:
            names.update(items[i].keys())
    out["item_field_names"] = dict(sorted(names.items()))
    wl = icfg.get("render_fields") or []
    if isinstance(wl, list):
        out["whitelisted_fields_missing"] = sum(1 for i in ids or [] if i in items for f in wl if f not in items[i])
    arms = {}
    for arm in ARMS:
        acfg = cfg["arms"][arm]
        entries = acfg.get("paths") if "paths" in acfg else [acfg.get("path")]
        globs = [matched(e, known) for e in entries if is_glob(e)]
        tally = Counter()
        try:
            data = load_arm(acfg, cfg.get("md") or {}, allow_glob=True)
        except (Refused, ValueError, OSError) as exc:
            arms[arm] = {"refused": str(exc) if isinstance(exc, Refused) else type(exc).__name__, "globs": globs}
            continue
        kinds = Counter()
        for i in ids or []:
            kind, _ = render_answer(data.get(i), acfg, cfg, tally)
            kinds[kind] += 1
        arms[arm] = {"globs": globs, "source_files": len(arm_files(acfg, allow_glob=True)),
                     "items_in_sources": len(data), "selected_found": sum(1 for i in ids or [] if i in data),
                     "no_text": kinds["none"], "unparsed": kinds["unparsed"], "raw_text": kinds["text"],
                     "object": kinds["object"], "unknown_keys": tally["unknown_keys"],
                     "unknown_entry_keys": tally["unknown_entry_keys"],
                     "unclassified_lines": tally["unclassified_lines"], "metadata_lines": tally["metadata_lines"],
                     "object_without_advice_fields": tally["object_without_advice_fields"]}
    out["arms"] = arms
    out["old_readings"] = [matched(e, known) for e in (cfg.get("old_readings") or {}).get("globs") or []]
    out["cloud_model_id"] = cloud_model(cfg, known)
    out["kit_commit"], out["kit_clean"] = kit_commit()
    return out


def model_field(p, field):
    try:
        value = load_json(p)
    except (ValueError, OSError):
        return "not readable"
    for part in str(field or "model").split("."):
        if isinstance(value, dict) and part in value:
            value = value[part]
        else:
            return "field not found"
    if not isinstance(value, str) or not MODEL_ID_RE.match(value):
        return "not a model id"
    return value


def cloud_model(cfg, ids=()):
    """The model id from the cloud run's record ('path'), or from each file a glob matches (D-1414 (4)); printed only
    when it matches the model-id pattern. Glob file names go through safe_names; above NAMES_SHOWN_MAX only the
    count of each value is given."""
    rc = cfg.get("cloud_record") or {}
    if is_glob(rc):
        files = expand(rc)
        if not files:
            return "no file matched"
        values = [model_field(f, rc.get("field")) for f in files]
        names, red, shown = safe_names([str(f.relative_to(Path(rc["root"]))) for f in files], ids)
        out = {"count": len(files), "names_redacted": red, "values": dict(Counter(values))}
        if shown:
            out["files"] = [{"file": n, "model": v} for n, v in zip(names, values)]
        return out
    p = Path(rc.get("path") or "")
    if not rc.get("path") or not p.is_file():
        return "not found"
    return model_field(p, rc.get("field"))


# ---------------------------------------------------------------- build

def partition(item_chars, max_chars):
    """Session sizes over consecutive items: 3 or 4 items each (26 = 4 x 5 + 3 x 2), fewest sessions, each within
    max_chars. Fewer than 3 items make one session; 5 items make 3 + 2. An item over the limit alone refuses
    (review LOW 11)."""
    n = len(item_chars)
    if any(c > max_chars for c in item_chars):
        raise Refused("one item alone exceeds the session character limit")
    if n == 0:
        return []
    if n <= 2:
        if sum(item_chars) > max_chars:
            raise Refused("a session would exceed the character limit")
        return [n]
    sizes = (2, 3) if n == 5 else (3, 4)
    best = {0: []}
    for i in range(1, n + 1):
        for s in sizes:
            j = i - s
            if j in best and sum(item_chars[j:i]) <= max_chars:
                cand = best[j] + [s]
                if i not in best or len(cand) < len(best[i]) or (len(cand) == len(best[i]) and cand > best[i]):
                    best[i] = cand
    if n not in best:
        raise Refused("no split into sessions of 3 or 4 items stays within the character limit")
    return best[n]


def split(items, sizes):
    out, k = [], 0
    for s in sizes:
        out.append(items[k:k + s])
        k += s
    return out


def balanced_first(rng, items):
    """The set of items in which the earlier arm is shown as A (half; an odd count decided by the stream)."""
    order = list(items)
    rng.shuffle(order)
    half = len(order) // 2 + (1 if len(order) % 2 and rng.random() < 0.5 else 0)
    return set(order[:half])


def render_pair(pid, ihash, a_text, b_text):
    return ("### Pair %s (item %s)\n\n<<<ANSWER A\n%s\nANSWER A>>>\n\n<<<ANSWER B\n%s\nANSWER B>>>\n"
            % (pid, ihash, a_text, b_text))


def render_session(name, build_id, blocks):
    head = ("# Paired reading, session %s\n\nbuild: %s\n\nRead PAIRED_READING_RULE.md in this folder first. Each "
            "item below is followed by its pairs. Each answer sits between <<<ANSWER and ANSWER>>> lines.\n\n"
            % (name, build_id))
    return head + "\n".join(blocks)


def build(cfg, run_root, rule_path, want_rule, salt=None, handback=None):
    run_root = Path(run_root)
    if sha_file(rule_path, fold=True) != want_rule.lower():
        raise Refused("the rule file is not at the SHA-256 given")
    seed = master_seed(rule_path)
    icfg = cfg["items"]
    if not icfg.get("expect_sha256"):
        raise Refused("expect_sha256 of the item set file is not set (record it from the survey first)")
    if set_digest(icfg) != icfg["expect_sha256"].lower():
        raise Refused("the item set is not at the recorded SHA-256")
    items = load_items(icfg)
    ids = selected_ids(icfg)
    if any(i not in items for i in ids):
        raise Refused("a selected item is not in the set file")
    expect_n = icfg.get("expect_items")
    if expect_n is not None and len(ids) != int(expect_n):
        raise Refused("the selected item count is not the expected count")
    salt = salt or secrets.token_hex(16)
    contexts = {i: render_item(items[i], icfg) for i in ids}
    keys = {i: key_values(items[i], icfg) for i in ids}
    all_keys = set().union(*keys.values()) if keys else set()

    # answers
    scfg = cfg.get("scrub") or {}
    pats, hex_ids = scrub_patterns(scfg), [h for h in scfg.get("hex_ids") or []]
    answers, kinds, hits_by_arm, tally = {}, {}, {}, Counter()
    for arm in ARMS:
        data = load_arm(cfg["arms"][arm], cfg.get("md") or {})
        if any(i not in data for i in ids):
            raise Refused("an arm file does not hold every selected item")
        hits_by_arm[arm] = set()
        for i in ids:
            kind, text = render_answer(data[i], cfg["arms"][arm], cfg, tally)
            if kind not in ("none", "unparsed"):
                text, n = scrub(text, pats, hex_ids)
                if n:
                    hits_by_arm[arm].add(i)
            answers[(arm, i)] = text
            kinds[(arm, i)] = kind
    if tally["unknown_keys"] or tally["unknown_entry_keys"] or tally["unclassified_lines"] or tally["metadata_lines"]:
        raise Refused("an answer holds %d unknown keys, %d unknown entry keys, %d unclassified lines and %d "
                      "metadata lines" % (tally["unknown_keys"], tally["unknown_entry_keys"],
                                          tally["unclassified_lines"], tally["metadata_lines"]))
    limit = int(scfg.get("max_answers_per_arm", 2))
    dropped = set()
    for arm in ARMS:
        if len(hits_by_arm[arm]) > limit:
            dropped |= hits_by_arm[arm]
    used = [i for i in ids if i not in dropped]
    if len(used) < 2:
        raise Refused("fewer than two items left after the scrub remedy")
    hashes = {i: item_hash(salt, i) for i in used}

    # pairs
    plist = [(i, x, y) for i in used for (x, y) in arm_pairs()]
    rng = stream(seed, "pairids", salt)
    order = list(range(len(plist)))
    rng.shuffle(order)
    pairs = {}
    for n, idx in enumerate(order, 1):
        i, x, y = plist[idx]
        pid = "P%04d" % n
        pairs[pid] = {"item": i, "x": x, "y": y,
                      "auto_tie": answers[(x, i)] == answers[(y, i)],
                      "len_x": len(answers[(x, i)]), "len_y": len(answers[(y, i)])}
    by_item_pair = {(p["item"], p["x"], p["y"]): pid for pid, p in pairs.items()}
    rs = stream(seed, "sides", salt)
    x_first = {}
    for (x, y) in arm_pairs():
        shown_items = [i for i in used if not pairs[by_item_pair[(i, x, y)]]["auto_tie"]]
        firsts = balanced_first(rs, shown_items)          # balanced over shown pairs (review LOW 12)
        for i in used:
            x_first[by_item_pair[(i, x, y)]] = i in firsts

    def a_arm(pid, seat_flip):
        p = pairs[pid]
        xf = x_first[pid] != seat_flip
        return p["x"] if xf else p["y"]

    shown = {i: [pid for pid, p in pairs.items() if p["item"] == i and not p["auto_tie"]] for i in used}
    item_chars = {i: len(contexts[i]) + sum(pairs[pid]["len_x"] + pairs[pid]["len_y"] + 120 for pid in shown[i])
                  for i in used}
    scfg2 = cfg.get("session") or {}
    max_chars = int(scfg2.get("max_session_chars", 480000))

    sessions = {}
    for seat, flip in (("S1", False), ("S2", True)):
        ri = stream(seed, "items:%s" % seat, salt)
        rp = stream(seed, "pairs:%s" % seat, salt)
        order_items = [i for i in used if shown[i]]
        ri.shuffle(order_items)
        chunks = split(order_items, partition([item_chars[i] for i in order_items], max_chars))
        for k, its in enumerate(chunks):
            name = "%s_K%02d" % (seat, k + 1)
            plist2 = []
            for i in its:
                ps = sorted(shown[i])
                rp.shuffle(ps)
                plist2 += ps
            sessions[name] = {"seat": seat, "kind": "main", "items": its, "pairs": plist2,
                              "a_arm": {pid: a_arm(pid, flip) for pid in plist2}}
        rw = stream(seed, "swap:%s" % seat, salt)
        pool = [i for i in used if shown[i]]
        n_swap = min(int(cfg.get("swap_items", 3)), len(pool))
        sw = sorted(pool)
        rw.shuffle(sw)
        sw = sw[:n_swap]
        plist3 = []
        for i in sw:
            ps = sorted(shown[i])
            rp.shuffle(ps)
            plist3 += ps
        sessions["%s_SW" % seat] = {"seat": seat, "kind": "swap", "items": sw, "pairs": plist3,
                                    "a_arm": {pid: a_arm(pid, not flip) for pid in plist3}}

    mapping = {"schema": "paired-map-v1", "master_seed": seed, "salt": salt, "streams": "sha256(salt:seed:name)",
               "rule_sha256": want_rule.lower(), "item_set_sha256": icfg["expect_sha256"].lower(),
               "sources_sha256": {a: sha_bytes("".join(sha_file(f) + "\n" for f in arm_files(cfg["arms"][a]))
                                               .encode("utf-8")) for a in ARMS},
               "items_selected": ids, "items_used": used, "items_dropped_by_scrub": sorted(dropped),
               "item_hash": hashes, "pairs": pairs, "sessions": sessions,
               "kinds": {"%s|%s" % (a, i): kinds[(a, i)] for a in ARMS for i in ids},
               "scrub_replaced_answers": {a: len(hits_by_arm[a]) for a in ARMS}}
    map_bytes = dump_json(mapping).encode("utf-8")
    build_id = sha_bytes(map_bytes)[:16]

    files = {}
    control = run_root / "control"
    files[control / "PAIRED_MAP.json"] = map_bytes
    files[control / "BUILD_ID.txt"] = build_id + "\n"
    files[control / "RENDERED.json"] = dump_json({"contexts": {hashes[i]: contexts[i] for i in used},
                                                  "answers": {"%s|%s" % (a, hashes[i]): answers[(a, i)]
                                                              for a in ARMS for i in used}})
    files[control / "RULE.md"] = Path(rule_path).read_bytes()
    files[control / "CONFIG.json"] = dump_json(cfg)
    files[control / "exit" / "README.txt"] = "Exit records of the reader sessions, written by their start files.\n"
    files[control / "sessions" / "README.txt"] = "Session results of reader and EXAMPLES sessions; not for the lead.\n"
    files[control / "READER_SYSTEM.md"] = paired_sessions.READER_SYSTEM
    files[control / "EMPTY_MCP.json"] = '{"mcpServers": {}}\n'
    rule_bytes = Path(rule_path).read_bytes()
    readers = run_root / "readers"
    all_session_dirs = [readers / s for s in sessions]
    session_chars = {}
    for name, s in sessions.items():
        blocks = []
        for i in s["items"]:
            blocks.append("## Item %s\n\n%s\n" % (hashes[i], contexts[i]))
            for pid in s["pairs"]:
                p = pairs[pid]
                if p["item"] != i:
                    continue
                aa = s["a_arm"][pid]
                bb = p["y"] if aa == p["x"] else p["x"]
                blocks.append(render_pair(pid, hashes[i], answers[(aa, i)], answers[(bb, i)]))
        text = render_session(name, build_id, blocks)
        flat = " ".join(text.split())
        for kv in all_keys:
            if kv in flat:
                raise Refused("a key value appears in a rendered reader file")
        session_chars[name] = len(text)
        d = readers / name
        files[d / "PAIRS.md"] = text
        files[d / "PAIRED_READING_RULE.md"] = rule_bytes
        files[d / ("REQUEST_ROLE_S_PAIRED_%s.md" % name)] = paired_sessions.reader_request(name, d, build_id)
        settings = paired_sessions.reader_settings(d, run_root, cfg, [x for x in all_session_dirs if x != d])
        files[control / "settings" / ("role_settings_S_reader_%s.json" % name)] = dump_json(settings)
    paired_sessions.check_sources_outside(cfg, run_root)
    commit, clean = kit_commit()
    hb = {"schema": "paired-prep-handback-v1", "build": build_id, "kit_commit": commit, "kit_clean": clean,
          "items_selected": len(ids),
          "items_used": len(used), "items_dropped_by_scrub": len(dropped), "pairs": len(pairs),
          "auto_tie": sum(1 for p in pairs.values() if p["auto_tie"]),
          "no_text_answers": {a: sum(1 for i in ids if kinds[(a, i)] == "none") for a in ARMS},
          "unparsed_answers": {a: sum(1 for i in ids if kinds[(a, i)] == "unparsed") for a in ARMS},
          "raw_text_answers": {a: sum(1 for i in ids if kinds[(a, i)] == "text") for a in ARMS},
          "object_answers": {a: sum(1 for i in ids if kinds[(a, i)] == "object") for a in ARMS},
          "object_without_advice_fields": tally["object_without_advice_fields"],
          "scrub_replaced_answers": {a: len(hits_by_arm[a]) for a in ARMS},
          "sessions": {n: {"items": len(s["items"]), "pairs": len(s["pairs"]), "chars": session_chars[n]}
                       for n, s in sorted(sessions.items())}}
    if handback is not None:
        files[Path(handback)] = dump_json(hb)
    write_all_exclusive(files)
    return build_id, hb


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("survey")
    s.add_argument("--config", required=True)
    s.add_argument("--handback", required=True)
    b = sub.add_parser("build")
    b.add_argument("--config", required=True)
    b.add_argument("--run-root", required=True)
    b.add_argument("--handback", required=True)
    b.add_argument("--rule", default=str(RULE_DEFAULT))
    b.add_argument("--expect-rule-sha256", required=True)
    b.add_argument("--salt")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.cmd == "survey":
        out = survey(cfg)
        write_all_exclusive({a.handback: dump_json(out)})
        cm = out["cloud_model_id"]
        cm = ("%d files, values %s" % (cm["count"], cm["values"])) if isinstance(cm, dict) else cm
        print("survey written: item set %s, folder ids digest %s; selected %s, found in set %s; arms %d; "
              "cloud model id %s" % (out.get("item_set"), out.get("folder_ids_sha256", "n/a"), out.get("selected"),
                                     out.get("selected_found_in_set"), len(out["arms"]), cm))
        return 0
    build_id, hb = build(cfg, a.run_root, a.rule, a.expect_rule_sha256, a.salt, a.handback)
    print("build %s written: items used %d, pairs %d, auto ties %d, sessions %d"
          % (build_id, hb["items_used"], hb["pairs"], hb["auto_tie"], len(hb["sessions"])))
    return 0


if __name__ == "__main__":
    sys.exit(run_main(main))
