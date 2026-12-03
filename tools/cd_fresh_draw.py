"""ContraDoc fresh draw (D-1179, docs/loop/stages/CONTRADOC_FRESH_PREREG_20261202.md): role B side, standard library.

Takes the ContraDoc pool, role B's list of every document any set or arm has used (read or drawn), and role B's tier
file for the documents never drawn, and draws one test set of documents never read.

Candidates: pool documents not in the used list, and whose text (lower-cased, whitespace collapsed, SHA-256, the
NEWPOOLS draw_sets.py rule) equals no used document's text. Each candidate gets a tier:
  0  in no tier list (a clean document: never drawn and never flagged),
  1  in tier file "group_siblings" (never drawn; shares a source group with a drawn document),
  2  in tier file "leakage_flagged" (never drawn; flagged near-copy by the D-S100 leakage check).
Order: ascending (tier, SHA-256 of "D-CDFRESH-<seed> contradoc <document id>").
Selection: walk the order once; with --one-per-group skip a document whose group (the id before its last "_") is
already taken; take a document while its label still has room (size // 2 pos, the rest neg); then, if one label ran
short, fill from the skipped documents in the same order (still one per group). A short pool gives a smaller set,
never an error.

Beside the draw (counts only, never an exclusion): for each candidate tier, how many candidates share a source group
with a used document, and how many reach 8-word shingle containment of at least 0.5 against some used document.

Refuses (exit 4, "REFUSED: ..." with no id): pool file SHA-256 not the --pool-sha256 value; a document id under both
labels; a tier id that is used, unknown to the pool, or in both tiers; a pinned set file whose ids are not all in the
used list; an output file that exists. Writes --out (set ids, no label, no text) and --counts (counts and digests).
Prints counts only.
"""
import argparse
import hashlib
import json
import os
import sys

SHINGLE = 8
NEAR = 0.5


class Refusal(Exception):
    pass


def sha(b):
    return hashlib.sha256(b).hexdigest()


def file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_text(t):
    return " ".join(t.lower().split())


def text_hash(t):
    return sha(norm_text(t).encode("utf-8"))


def shingles(t):
    w = norm_text(t).split()
    return {hashlib.blake2b(" ".join(w[i:i + SHINGLE]).encode("utf-8"), digest_size=8).digest()
            for i in range(len(w) - SHINGLE + 1)}


def group_of(doc_id):
    return doc_id.rsplit("_", 1)[0] if "_" in doc_id else doc_id


def order_key(seed, doc_id):
    return sha(("D-CDFRESH-%d contradoc %s" % (seed, doc_id)).encode("utf-8"))


def load_pool(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    labels, texts = {}, {}
    for lab in ("pos", "neg"):
        for did, rec in (d.get(lab) or {}).items():
            did = str(did)
            if did in labels:
                raise Refusal("a document id appears under both labels")
            labels[did] = lab
            texts[did] = rec["text"]
    return labels, texts


def pinned_ids(obj):
    """Document ids in a set file: gate_score set_ids shape ({"contradoc": [{"document_id"...}]}), a list of ids or
    of rows with document_id or item_id, or {"doc_ids": [...]}."""
    if isinstance(obj, dict):
        if "doc_ids" in obj:
            return {str(x) for x in obj["doc_ids"]}
        rows = []
        for v in obj.values():
            if isinstance(v, list):
                rows.extend(v)
        obj = rows
    out = set()
    for r in obj:
        if isinstance(r, dict):
            out.add(str(r.get("document_id") or r.get("item_id")))
        else:
            out.add(str(r))
    return out


def select(order, labels, size, one_per_group):
    half = {"pos": size // 2, "neg": size - size // 2}
    cnt = {"pos": 0, "neg": 0}
    chosen, groups, skipped = [], set(), []
    for d in order:
        if len(chosen) == size:
            break
        g = group_of(d)
        if one_per_group and g in groups:
            continue
        if cnt[labels[d]] < half[labels[d]]:
            chosen.append(d)
            groups.add(g)
            cnt[labels[d]] += 1
        else:
            skipped.append(d)
    for d in skipped:
        if len(chosen) >= size:
            break
        g = group_of(d)
        if one_per_group and g in groups:
            continue
        chosen.append(d)
        groups.add(g)
    return chosen


def draw(labels, texts, used, tiers, size, seed, one_per_group, pinned=None):
    used = {str(u) for u in used}
    t1 = {str(x) for x in tiers.get("group_siblings", [])}
    t2 = {str(x) for x in tiers.get("leakage_flagged", [])}
    if t1 & t2:
        raise Refusal("a document is in both tiers")
    if (t1 | t2) & used:
        raise Refusal("a tier document is in the used list")
    if (t1 | t2) - set(labels):
        raise Refusal("a tier document is not in the pool")
    for name, ids in (pinned or {}).items():
        if not ids <= used:
            raise Refusal("pinned set %s has %d document(s) outside the used list" % (name, len(ids - used)))
    hashes = {d: text_hash(t) for d, t in texts.items()}
    used_in_pool = used & set(labels)
    used_hashes = {hashes[d] for d in used_in_pool}
    cand = [d for d in labels if d not in used and hashes[d] not in used_hashes]
    dropped_by_hash = sum(1 for d in labels if d not in used and hashes[d] in used_hashes)
    tier = {d: (1 if d in t1 else 2 if d in t2 else 0) for d in cand}
    order = sorted(cand, key=lambda d: (tier[d], order_key(seed, d)))
    chosen = select(order, labels, size, one_per_group)
    cs = set(chosen)
    if cs & used or any(hashes[d] in used_hashes for d in chosen):
        raise Refusal("the drawn set overlaps the used list")

    used_groups = {group_of(d) for d in used_in_pool}
    index, used_sh = {}, {}
    for d in used_in_pool:
        s = shingles(texts[d])
        used_sh[d] = s
        for h in s:
            index.setdefault(h, []).append(d)

    def near(d):
        s = shingles(texts[d])
        if not s:
            return False
        shared = {}
        for h in s:
            for e in index.get(h, ()):
                shared[e] = shared.get(e, 0) + 1
        return any(c / min(len(s), len(used_sh[e])) >= NEAR for e, c in shared.items() if used_sh[e])

    per_tier = {}
    for t in (0, 1, 2):
        ds = [d for d in cand if tier[d] == t]
        lab = {}
        for d in ds:
            lab[labels[d]] = lab.get(labels[d], 0) + 1
        per_tier[str(t)] = {
            "candidates": len(ds), "groups": len({group_of(d) for d in ds}),
            "share_group_with_used": sum(1 for d in ds if group_of(d) in used_groups),
            "near_copy_of_used": sum(1 for d in ds if near(d)),
            "drawn": sum(1 for d in chosen if tier[d] == t), "labels": dict(sorted(lab.items())),
        }
    dl = {}
    for d in chosen:
        dl[labels[d]] = dl.get(labels[d], 0) + 1
    ids = sorted(chosen)
    counts = {
        "seed": seed, "size_asked": size, "one_per_group": bool(one_per_group),
        "pool_documents": len(labels), "used_given": len(used), "used_in_pool": len(used_in_pool),
        "dropped_by_text_hash": dropped_by_hash, "candidates": len(cand),
        "tiers_given": {"group_siblings": len(t1), "leakage_flagged": len(t2)},
        "per_tier": per_tier, "drawn": len(ids), "drawn_labels": dict(sorted(dl.items())),
        "drawn_groups": len({group_of(d) for d in ids}),
        "drawn_ids_sha256": sha("\n".join(ids).encode("utf-8")),
    }
    return {"seed": seed, "rule": "D-CDFRESH-%d" % seed, "doc_ids": ids, "order": chosen}, counts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--contradoc", required=True)
    ap.add_argument("--pool-sha256", required=True)
    ap.add_argument("--used", required=True, help='JSON {"doc_ids": [...]}: every document any set or arm used')
    ap.add_argument("--tiers", required=True, help='JSON {"group_siblings": [...], "leakage_flagged": [...]}')
    ap.add_argument("--pinned-file", action="append", default=[], help="name=path of a set file that must be used")
    ap.add_argument("--size", type=int, default=60)
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--one-per-group", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--counts", required=True)
    a = ap.parse_args(argv)
    try:
        for p in (a.out, a.counts):
            if os.path.exists(p):
                raise Refusal("an output file exists already, not overwritten")
        if file_sha(a.contradoc) != a.pool_sha256.lower():
            raise Refusal("pool file SHA-256 differs")
        labels, texts = load_pool(a.contradoc)
        with open(a.used, encoding="utf-8-sig") as f:
            used = json.load(f)["doc_ids"]
        with open(a.tiers, encoding="utf-8-sig") as f:
            tiers = json.load(f)
        pinned = {}
        for spec in a.pinned_file:
            name, _, path = spec.partition("=")
            with open(path, encoding="utf-8-sig") as f:
                pinned[name] = pinned_ids(json.load(f))
        out, counts = draw(labels, texts, used, tiers, a.size, a.seed, a.one_per_group, pinned)
    except Refusal as e:
        print("REFUSED: %s" % e)
        return 4
    counts["pool_sha256"] = a.pool_sha256.lower()
    counts["pinned_files"] = {k: len(v) for k, v in pinned.items()}
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    with open(a.counts, "w", encoding="utf-8", newline="\n") as f:
        json.dump(counts, f, indent=1, sort_keys=True)
    print(json.dumps({k: counts[k] for k in ("pool_documents", "used_in_pool", "dropped_by_text_hash", "candidates",
                                              "per_tier", "drawn", "drawn_labels", "drawn_groups",
                                              "drawn_ids_sha256")}, sort_keys=True))
    print("set SHA-256 %s" % file_sha(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
