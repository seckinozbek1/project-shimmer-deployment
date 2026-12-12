"""Refuse any row whose origin is missing or not allowed. One bad row fails the file."""
import argparse
import json
import pathlib
import re
import urllib.parse

# The allowed origins live under benchmark/: each license is named there by its official title and its
# attribution line verbatim, which the license requires word for word. Code names a license by its source key.
ALLOWED_FILE = pathlib.Path(__file__).resolve().parents[2] / "benchmark" / "neg_real_data" / "allowed_origins.json"
ALLOWED = json.loads(ALLOWED_FILE.read_text(encoding="utf-8"))
TEXT_FIELDS = ("before", "after", "speeches", "amendments")


def license_of(source):
    """The official title of the one allowed license whose source key is `source`."""
    names = [name for name, rule in ALLOWED["licenses"].items() if rule.get("source") == source]
    if len(names) != 1:
        raise KeyError(f"no single allowed license for source {source!r}")
    return names[0]


def license_line(name):
    """The attribution line the license `name` requires, verbatim."""
    return ALLOWED["licenses"][name]["line"]


def reasons(row):
    """Why this row is refused; an empty list means it may be used."""
    bad = []
    p = row.get("provenance")
    if not isinstance(p, dict):
        return ["no provenance"]
    if p.get("author_kind") not in ALLOWED["author_kinds"]:
        bad.append(f"author kind not allowed: {p.get('author_kind')!r}")
    if p.get("model_written") is not False:
        bad.append("the row does not say that no model wrote its text")
    rule = ALLOWED["licenses"].get(p.get("license"))
    if rule is None:
        bad.append(f"license not allowed: {p.get('license')!r}")
    else:
        if p.get("license_line") != rule["line"]:
            bad.append("the license line is missing or altered")
        urls = p.get("source_urls")
        if not isinstance(urls, list) or not urls:
            bad.append("no source URL")
        else:
            for url in urls:
                part = urllib.parse.urlsplit(str(url))
                if part.scheme != "https" or part.hostname not in rule["hosts"]:
                    bad.append(f"source not allowed: {url}")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(p.get("date_read") or "")):
        bad.append("no date read")
    if not p.get("document_id"):
        bad.append("no document id")
    elif row.get("split_group") != p["document_id"]:
        bad.append("the split group is not the whole document")
    origins = p.get("field_origins") or {}
    for field in TEXT_FIELDS:
        if origins.get(field) not in ALLOWED["field_origins"]:
            bad.append(f"origin of {field} missing or not allowed: {origins.get(field)!r}")
    if origins.get("label") not in ALLOWED["label_origins"]:
        bad.append(f"origin of label missing or not allowed: {origins.get('label')!r}")
    return bad


def training_reasons(row):
    """Why this row is kept out of training, beside its origin."""
    mark = row.get("training")
    if not isinstance(mark, dict) or mark.get("allowed") not in (True, False):
        return ["the row does not say whether it may be trained on"]
    return [] if mark["allowed"] else ["marked not for training"]


def check_file(path, for_training=False):
    refused, count, groups = [], 0, set()
    for n, line in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        count += 1
        try:
            row = json.loads(line)
        except ValueError:
            refused.append((n, ["not valid JSON"]))
            continue
        why = reasons(row) if isinstance(row, dict) else ["not an object"]
        if for_training and isinstance(row, dict):
            why += training_reasons(row)
        if why:
            refused.append((n, why))
        else:
            groups.add(row["split_group"])
    if not count:
        refused.append((0, ["no rows"]))
    return count, refused, groups


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--for-training", action="store_true", help="also refuse rows marked not for training")
    args = parser.parse_args(argv)
    count, refused, groups = check_file(args.file, args.for_training)
    for n, why in refused:
        print(f"REFUSED line {n}: {'; '.join(why)}")
    print(f"{count} rows, {len(refused)} refused, documents: {', '.join(sorted(groups)) or 'none'}")
    return 1 if refused else 0


if __name__ == "__main__":
    raise SystemExit(main())
