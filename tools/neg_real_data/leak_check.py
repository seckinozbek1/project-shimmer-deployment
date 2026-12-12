"""Does what the model reads give the label away? Counts, ids and rates only; no text of a bill is printed.

    py -3.12 -X utf8 tools/neg_real_data/leak_check.py --triplets <a/triplets.jsonl> <b/triplets.jsonl> --out report.json

The input is the advice item of benchmark/baselines/neg_advisor_bills.py: heading, clause, amendments with their
explanatory statements, speeches. The answer is any field of a row, named by --label (a dotted path; `label`, edit or
no-change, when not named); with more than two answers each is guessed against the rest. Rows read: `usable` (an
amendment allowed in training, with a settled answer), and for `label` also `advice_form` (what that converter would
put before the model). Guesses are learned on about four fifths
of the debates and scored on the rest, so rows of one debate never stand on both sides; with one document nothing here
can say how a guess carries over to another bill. Exit 1 when a leak is flagged.
"""
import argparse
import collections
import hashlib
import json
import math
import pathlib
import random
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
for _p in (ROOT / "tools" / "neg_real_data", ROOT / "benchmark" / "baselines", ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import build_triplets as bt  # noqa: E402
import neg_advisor_bills as bills  # noqa: E402

FOLDS, SHUFFLES, RUN, NEAR = 5, 100, 5, 0.8
RARE, LUCK = 10, 0.001   # fewer rows of a label teach no guess; a value tied to one label by luck is this unlikely
FLAG = 0.65        # mean share right per label from which a guess is flagged (0.5 is knowing nothing)

# An outcome told outright, and a side taken by those who hold the majority. bt.HEARD is the builder's wider filter.
STATED = re.compile(
    r"\bamendments?\b[^.?!]{0,60}\b(?:agreed to|negatived|disagreed|not moved|withdrawn)\b|"
    r"\bquestion (?:put and )?(?:agreed to|negatived)\b|\bleave to withdraw\b|\b(?:committee|house) divided\b|"
    r"\b(?:ayes|contents) \d+", re.I)
STANCE = re.compile(
    r"\bgovernment(?:'s|’s)? (?:amendments?|new clauses?)\b|\bthe government (?:will|do|does|cannot|can|are|is)\b[^.?!]{0,40}"
    r"\b(?:accept|resist|oppose|support|reject)\b|\b(?:accept|support|resist|oppose|reject) (?:the|this|these|his|her|their) "
    r"amendments?\b", re.I)


SUPPOSED = re.compile(r"\b(?:if|unless|were|ask|urge|hope|whether)\b", re.I)


def states_outcome(text):
    """A sentence tells the outcome as a fact, not as a wish or a condition."""
    return any(STATED.search(s) and not SUPPOSED.search(s) for s in re.split(r"(?<=[.?!])\s+", text))


def words(text):
    return re.findall(r"\w+", (text or "").lower())


def runs(text, n=RUN):
    w = words(text)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)} or ({" ".join(w)} if w else set())


def part_of(a, b):
    """Share of the smaller set of word runs that the other holds too."""
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def dataset(row):
    """The set a row id starts with, its stage aside."""
    return re.sub(r"(-committee|-report)?-\d+-\d+$", "", row["id"])


def answer(row, field="label"):
    """The field's value as a name, or None where the row has none."""
    for key in field.split("."):
        row = row.get(key) if isinstance(row, dict) else None
    if isinstance(row, (list, dict)):
        raise ValueError("refused: %s is no single value" % field)
    return None if row is None or row == "" else str(row)


def view(row, field="label"):
    """What the model would read of a row, part by part, beside the label and the record it does not read."""
    art = bills.item_of(row, {"bill": ""})["articles"][0]
    of = {k: [p["text"] for p in art["paragraphs"] if p["kind"] == k] for k in ("amendment", "speech")}
    return {"id": row["id"], "label": answer(row, field), "row": row, "title": art["title"],
            "before": art["proposals"][0]["text"], "after": row.get("after") or "", "amendments": of["amendment"],
            "speeches": of["speech"], "document": row["split_group"],
            "debate": "%s/%s/%s" % (dataset(row), row.get("stage"), row["debate_group"])}


def said_of(v):
    return [v["title"], *v["amendments"], *v["speeches"]]


# ---- told outright ------------------------------------------------------------

def outcome_told(views):
    """Ids whose input states the outcome, names the government's side, or holds a phrase the builder filters on."""
    out = {"stated": states_outcome, "government_side_named": STANCE.search, "filter_phrase": bt.HEARD.search}
    return {name: [v["id"] for v in views if any(told(t) for t in said_of(v))] for name, told in out.items()}


def target_told(views):
    """`whole`: rows whose later text stands word for word in a speech or an amendment. `elsewhere`: rows whose new
    wording stands in the input of a row with other amendments. `new_words_given`: rows with half their new runs of
    words in their own amendments (the task itself; a run across the seam of an insertion stands in neither). Rows whose text never changed are passed over."""
    out = {"whole": [], "elsewhere": [], "new_words_given": []}
    read = {v["id"]: set().union(*map(runs, [v["before"], *said_of(v)])) for v in views}
    for v in views:
        target = " ".join(words(v["after"]))
        if target == " ".join(words(v["before"])):
            continue
        if len(target.split()) >= RUN and any(target in " ".join(words(t)) for t in v["speeches"] + v["amendments"]):
            out["whole"].append(v["id"])
        new = runs(v["after"]) - runs(v["before"])
        if len(new) >= 3:
            if any(len(new & read[o["id"]]) >= NEAR * len(new) for o in views
                   if o is not v and not set(o["amendments"]) & set(v["amendments"])):
                out["elsewhere"].append(v["id"])
            if len(new & set().union(*map(runs, v["amendments"]))) >= len(new) / 2:
                out["new_words_given"].append(v["id"])
    return out


def alike(views, others=None):
    """Pairs of rows with the same or nearly the same text: {part: [(id, id, same label)]}. With `others`, pairs run
    between the two lists only, as between train and test; there the target counts as text of its row too."""
    def parts(v):
        law = [runs(v["before"])] + ([runs(v["after"])] if others is not None else [])
        return {"clause": law, "amendments": [runs("\n".join(v["amendments"]))], "speeches": [runs("\n".join(v["speeches"]))]}
    left = [(v, parts(v)) for v in views]
    right = None if others is None else [(v, parts(v)) for v in others]
    out = {"clause": [], "amendments": [], "speeches": []}
    for n, (a, pa) in enumerate(left):
        for b, pb in (left[n + 1:] if right is None else right):
            for k in out:
                if any(part_of(x, y) >= NEAR for x in pa[k] for y in pb[k]):
                    out[k].append((a["id"], b["id"], a["label"] == b["label"]))
    return out


# ---- guesses ------------------------------------------------------------------

def number(text, rx):
    m = re.search(rx, text or "")
    return int(m.group(1)) if m else -1


BESIDE = "the provisions on either side of an insertion"     # the builder cuts a clause this way for agreed ones only

# name: (kind, whether the model can see it, how it is read). A "leak" is made by the outcome or by bookkeeping; a
# "shortcut" is true of the source but no reason for the answer; "signal" is what the task is about.
FEATURES = {
    "which_set": ("leak", False, lambda v: dataset(v["row"])),
    "stage": ("leak", False, lambda v: str(v["row"].get("stage"))),
    "row_number": ("leak", False, lambda v: number(v["id"], r"-(\d+)-\d+$")),
    "amendment_number": ("leak", False, lambda v: number(v["row"]["amendments"][0].get("number"), r"(\d+)")),
    "proposer": ("leak", False, lambda v: "+".join(sorted(set((v["row"]["provenance"].get("proposers") or {}).values())))),
    "how_the_clause_was_cut": ("leak", False, lambda v: str(v["row"]["clause"].get("unit"))),
    "two_provisions_shown": ("leak", True, lambda v: str(v["row"]["clause"].get("unit") == BESIDE)),
    "clause_text_length": ("shortcut", True, lambda v: len(v["before"])),
    "page_number": ("shortcut", True, lambda v: number(v["amendments"][0], r"page (\d+)")),
    "speech_count": ("shortcut", True, lambda v: len(v["speeches"])),
    "speeches_length": ("shortcut", True, lambda v: sum(map(len, v["speeches"]))),
    "amendment_count": ("shortcut", True, lambda v: len(v["amendments"])),
    "amendments_length": ("shortcut", True, lambda v: sum(map(len, v["amendments"]))),
    "explanatory_statement": ("shortcut", True, lambda v: str(any("Explanatory statement:" in a for a in v["amendments"]))),
    "house_by_its_words": ("shortcut", True, lambda v: str("noble" in words(" ".join(v["speeches"])))),
    "government_side_named": ("shortcut", True, lambda v: str(any(STANCE.search(t) for t in said_of(v)))),
}
WORDS = {
    "words_of_the_clause": ("shortcut", lambda v: v["title"] + " " + v["before"]),
    "words_of_the_amendments": ("signal", lambda v: " ".join(v["amendments"])),
    "words_of_the_speeches": ("signal", lambda v: " ".join(v["speeches"])),
}


def fold_of(group):
    return int(hashlib.sha256(group.encode()).hexdigest(), 16) % FOLDS


def mean_right(truth, said):
    """Mean over the two labels of the share of its rows guessed right."""
    got = [sum(s == t for t, s in zip(truth, said) if t is lab) / truth.count(lab)
           for lab in (True, False) if lab in truth]
    return sum(got) / len(got)


def learn_value(xs, ys):
    """One cut (numbers) or one answer per value (names), the better on these rows."""
    if not all(isinstance(x, int) for x in xs):
        base, seen = sum(ys) / len(ys), collections.defaultdict(list)
        for x, y in zip(xs, ys):
            seen[x].append(y)
        return lambda x: (sum(seen[x]) / len(seen[x]) if x in seen else base) >= base
    best = None
    for cut in sorted(set(xs)):
        for above in (True, False):
            score = mean_right(ys, [(x >= cut) == above for x in xs])
            if best is None or score > best[0]:
                best = (score, cut, above)
    return lambda x: (x >= best[1]) == best[2]


def learn_words(xs, ys):
    """Naive Bayes on which words occur, both labels equally likely beforehand."""
    n = {y: ys.count(y) for y in (True, False)}
    count = {y: collections.Counter(w for x, t in zip(xs, ys) if t is y for w in x) for y in n}
    weight = {w: math.log((count[True][w] + 1) / (n[True] + 2)) - math.log((count[False][w] + 1) / (n[False] + 2))
              for w in set(count[True]) | set(count[False])}
    return lambda x: sum(weight.get(w, 0.0) for w in x) >= 0


def crossed(xs, ys, groups, learn):
    """A guess for every row, learned on the rows of the other folds only."""
    said = [None] * len(xs)
    for f in {fold_of(g) for g in groups}:
        train = [i for i, g in enumerate(groups) if fold_of(g) != f]
        rule = learn([xs[i] for i in train], [ys[i] for i in train])
        for i, g in enumerate(groups):
            if fold_of(g) == f:
                said[i] = rule(xs[i])
    return said


def guess(xs, ys, groups, learn, shuffles):
    said, rng, chance = crossed(xs, ys, groups, learn), random.Random(3737), []
    for _ in range(shuffles):
        mixed = ys[:]
        rng.shuffle(mixed)
        chance.append(mean_right(mixed, crossed(xs, mixed, groups, learn)))
    got, right = mean_right(ys, said), sum(a == b for a, b in zip(ys, said))
    by_chance = sorted(chance)[int(0.95 * len(chance)) - 1]
    return {"right": right, "share_right": round(right / len(ys), 3), "mean_share_right_per_label": round(got, 3),
            "shuffled_95th": round(by_chance, 3), "flagged": got >= FLAG and got > by_chance}


def kin(views):
    """One name per row, shared by rows of one debate or with nearly the same clause, amendments or speeches."""
    top = {}

    def find(x):
        while top.setdefault(x, x) != x:
            x = top[x]
        return x
    debate = {v["id"]: v["debate"] for v in views}
    for found in alike(views).values():
        for a, b, _ in found:
            lo, hi = sorted((find(debate[a]), find(debate[b])))
            top[hi] = lo
    return [find(v["debate"]) for v in views]


def always(views):
    """{feature: {value: rows}} of the values that stand under one label alone, too often for luck."""
    ys, out = collections.Counter(v["label"] for v in views), {}
    for name, (_, _, read) in FEATURES.items():
        under = collections.defaultdict(list)
        for v in views:
            under[read(v)].append(v["label"])
        hit = {str(x): {"rows": len(got), "label": got[0]} for x, got in under.items()
               if len(set(got)) == 1 and (ys[got[0]] / len(views)) ** len(got) < LUCK}
        if hit:
            out[name] = hit
    return out


def guesses(views):
    """{answer: {feature: how well it is guessed}}; of two answers one is enough, of more each against the rest."""
    names, groups = sorted({v["label"] for v in views}), kin(views)
    found = {n: _guesses(views, [v["label"] == n for v in views], groups) for n in (names[:1] if len(names) == 2 else names)}
    return {n: g for n, g in found.items() if g}


def _guesses(views, ys, groups):
    out = {}
    if min(ys.count(True), ys.count(False)) < RARE or len({fold_of(g) for g in groups}) < 2:
        return out
    for name, (kind, seen, read) in FEATURES.items():
        out[name] = {"kind": kind, "in_the_input": seen, **guess([read(v) for v in views], ys, groups, learn_value, SHUFFLES)}
    for name, (kind, read) in WORDS.items():
        out[name] = {"kind": kind, "in_the_input": True,
                     **guess([set(words(read(v))) for v in views], ys, groups, learn_words, SHUFFLES // 5)}
    return out


# ---- the report ---------------------------------------------------------------

def report(views):
    if not views:
        return {"rows": 0, "flags": ["no rows"]}
    ys, by = collections.Counter(v["label"] for v in views), {v["id"]: v["label"] for v in views}
    told, target, pairs, guessed = outcome_told(views), target_told(views), alike(views), guesses(views)

    def split(ids):
        return {"rows": len(ids), "by_label": dict(collections.Counter(by[i] for i in ids)), "ids": ids}
    flags = [name for name, hit in (
        ("the input states the outcome", told["stated"]),
        ("a target stands whole in its own input", target["whole"]),
        ("a target's new wording stands in another row's input", target["elsewhere"]),
        ("nearly the same amendments under different labels", any(not s for *_, s in pairs["amendments"])),
        ("a label is all but missing", len(ys) < 2 or min(ys.values()) < RARE),
        ("one document only", len({v["document"] for v in views}) < 2)) if hit]
    flags += ["%s is guessed from %s" % (x, n) for x, of in guessed.items() for n, g in of.items()
              if g["flagged"] and g["kind"] != "signal"]
    fixed = always(views)
    flags += ["%s stands under one label alone" % n for n in fixed]
    return {"rows": len(views), "labels": dict(ys), "under_one_label_alone": fixed, "documents": len({v["document"] for v in views}),
            "debates": len({v["debate"] for v in views}), "always_the_commoner_label": round(max(ys.values()) / len(views), 3),
            "outcome_told": {k: split(x) for k, x in told.items()},
            "target_told": {k: split(x) for k, x in target.items()},
            "alike": {k: {"pairs": len(p), "under_different_labels": sum(not s for *_, s in p),
                          "rows": len({i for a, b, _ in p for i in (a, b)})} for k, p in pairs.items()},
            "guesses": guessed, "flags": flags}


def proposal(row):
    """A row on an amendment that training may use, whatever is asked of it."""
    return bool(row["question"] == "amendment" and row["before"] and (row.get("training") or {}).get("allowed") is True)


def usable(row, field="label"):
    return proposal(row) and (bt.is_proposal(row) if field == "label" else answer(row, field) is not None)


def load(paths):
    rows = [json.loads(x) for p in paths for x in pathlib.Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("refused: an id repeats")
    return rows


def check(rows, field="label"):
    use = [view(r, field) for r in rows if usable(r, field)]
    out, last = {"usable": report(use)}, "usable"
    if field == "label":
        use, last = [v for v in use if not bills.refusals(v["row"])], "advice_form"
        out[last] = report(use)
    for name in sorted({dataset(v["row"]) for v in use}):
        out[last + "/" + name] = report([v for v in use if dataset(v["row"]) == name])
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--triplets", nargs="+", required=True)
    parser.add_argument("--label", default="label", help="the field that holds the answer, as a dotted path")
    parser.add_argument("--out", required=True, help="the report, outside the repository")
    args = parser.parse_args(argv)
    target = bills.na.outside_repository(args.out)
    out = check(load(args.triplets), args.label)
    target.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, r in out.items():
        print("%s: %d rows, %s" % (name, r["rows"], r.get("labels")))
        for f in r["flags"]:
            print("  LEAK " + f)
    return 1 if any(r["flags"] for r in out.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
