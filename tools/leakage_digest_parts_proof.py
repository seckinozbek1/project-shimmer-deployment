"""Proof that leakage_digest_parts' merge equals leakage.digest + leakage.write_digest byte for byte
(decompressed: gzip's header carries a time), on an invented fixture, with and without
embeddings, with parts of 3 rows; and that the comparison sees a wrong merge (neutralised)."""
import gzip, hashlib, json, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import leakage_digest_parts as dp  # noqa: E402
from common import leakage  # noqa: E402

W = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu".split()


def sentence(seed, n=14):
    return " ".join(W[(seed * 7 + i * 3) % len(W)] + str((seed + i) % 5) for i in range(n))


def stand_in(texts):
    out = []
    for t in texts:
        h = hashlib.sha256(t.encode()).digest()
        out.append([b / 255.0 for b in h[:8]])
    return out


stand_in.model_name, stand_in.device, stand_in.gpu_reading, stand_in.max_tokens = "stand-in", "gpu", "0 MiB", 5


def fixture(d):
    a = d / "a.json"
    a.write_text(json.dumps({"rows": [{"user": sentence(i), "answer": "yes"} for i in range(5)],
                             "held_out": [{"user": sentence(40 + i)} for i in range(2)] + [{"user": "  "}],
                             "note": sentence(99), "meta": {"inner": [sentence(3), sentence(77, 40)]}}),
                 encoding="utf-8")
    b = d / "b.json"
    b.write_text(json.dumps([sentence(3), sentence(50), "", sentence(51, 60), sentence(1)]), encoding="utf-8")
    c = d / "c.jsonl"
    c.write_text("\n".join(json.dumps({"t": sentence(60 + i)}) for i in range(4)) + "\n", encoding="utf-8")
    return [("mix_a", str(a)), ("mix_b", str(b)), ("mix_c", str(c)), ("mix_c", str(b))]


def whole(mixes, embed, extra, out):
    data = leakage.digest(mixes, embed)
    data.update(extra)
    leakage.write_digest(data, out)
    return gzip.open(out, "rb").read()


def parts(mixes, work, embed, extra, out, size=3, drop_part=None):
    dp.index(mixes, work)
    for i in range(len(mixes)):
        dp.shingles(mixes, work, i)
        dp.exact(mixes, work, i, embed.max_tokens if embed else None)
    meta = None
    if embed:
        total = sum(r["nonempty"] for r in json.loads((work / "index.json").read_text()))
        for k in range(-(-total // size)):
            dp.embed_part(mixes, work, k, size, embed)
        if drop_part is not None:
            (work / ("ve_%04d.txt" % drop_part)).write_text("", encoding="utf-8")
        meta = {"embed_model": embed.model_name, "embed_device": embed.device,
                "gpu_idle_reading": embed.gpu_reading, "limit_tokens": embed.max_tokens, "part_size": size}
    dp.merge(mixes, work, out, embed is not None, meta, extra)
    return gzip.open(out, "rb").read()


def main():
    results = []
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        mixes = fixture(d)
        extra = {"embedding_settings": {"max_seq_length_tokens": 5}, "judge_sources": {"note": "x"}}
        for name, embed, ex in (("embedded", stand_in, extra), ("not embedded", None, {})):
            w = whole(mixes, embed, ex, d / ("w_%s.gz" % name[:3]))
            p = parts(mixes, d / ("work_" + name[:3]), embed, ex, d / ("p_%s.gz" % name[:3]))
            results.append((name, w == p, len(w)))
            assert w == p, name + ": the merge differs from the whole run"
        # neutralised: a merge missing one part of vectors must differ
        w = whole(mixes, stand_in, extra, d / "w2.gz")
        bad = parts(mixes, d / "work_bad", stand_in, extra, d / "p_bad.gz", drop_part=1)
        assert w != bad, "the comparison did not see a missing part"
        # neutralised: a merge with another part size gives the same bytes (the parts do not leak in)
        p5 = parts(mixes, d / "work_5", stand_in, extra, d / "p5.gz", size=5)
        assert w == p5, "the part size changed the merge"
        data = json.loads(w)
        print(json.dumps({"cases": results, "vectors": len(data["vectors"]), "exact": len(data["exact"]),
                          "hashes": len(data["hashes"]), "rows_per_file": data["rows_per_file"],
                          "over_limit": data["rows_over_length_limit"],
                          "neutralised_missing_part_differs": True, "part_size_5_same": True}, indent=1))


main()
