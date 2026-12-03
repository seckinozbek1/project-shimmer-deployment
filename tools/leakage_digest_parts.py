"""The lead-side leakage digest in parts (lead, 9 November 2026, after the host stopped the
whole run for low memory): the same fingerprints as leakage.digest + leakage.write_digest, made
in parts small enough for the laptop and merged by streaming, so no step holds the whole digest.

  index  <mixes.txt> <work>             per mix file: its sha256, its rows, its non-empty rows
                                        (cpu, one file at a time)
  shingles <mixes.txt> <work> <i>       overlap.digest of mix file i alone -> sorted hash lines
  exact  <mixes.txt> <work> <i>         exact hashes of mix file i's rows -> sorted lines
  embed  <mixes.txt> <work> <k> <size>  vectors of global non-empty rows [k*size, (k+1)*size)
                                        on the GPU (idle by leakage.gpu_idle), one part a process
  merge  <mixes.txt> <work> <out> [--extra extra.json]   stream the parts into one digest

Every fingerprint is made by the frozen leakage.py and overlap.py functions; only the order of
work and the writing are new. The output's decompressed bytes equal write_digest's for the same
mixes (proof: tools/leakage_digest_parts_proof.py)."""
import gzip, hashlib, heapq, json, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = Path.cwd()  # mix paths in <mixes.txt> are read relative to the folder the command runs in
sys.path.insert(0, str(REPO / "benchmark" / "adapters"))
sys.path.insert(0, str(REPO / "scripts"))
from common import leakage, overlap  # noqa: E402

EMBED_MAX_TOKENS = 1024
BATCH = 16


def read_mixes(path):
    out = []
    for line in open(path, encoding="utf-8"):
        if line.strip():
            n, f = line.strip().split("=", 1)
            out.append((n, str(ROOT / f)))
    return out


def index(mixes, work):
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, path in mixes:
        file_rows = leakage.rows_of(path)
        nonempty = sum(1 for r in file_rows if leakage.normal_text(leakage.row_text(r)))
        rows.append({"mix": name, "path": path, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                     "rows": len(file_rows), "nonempty": nonempty})
        del file_rows
    (work / "index.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return rows


def shingles(mixes, work, i):
    name, path = mixes[i]
    d = overlap.digest([(name, path)])
    with open(work / ("sh_%04d.txt" % i), "w", encoding="utf-8", newline="\n") as fh:
        for h in d["hashes"]:  # sorted by overlap.digest
            fh.write(h + "\n")
    return len(d["hashes"])


def exact(mixes, work, i, max_tokens):
    name, path = mixes[i]
    hashes, over, of = set(), 0, 0
    for row in leakage.rows_of(path):
        text = leakage.row_text(row)
        if not leakage.normal_text(text):
            continue
        hashes.add(leakage.exact_hash(text))
        of += 1
        over += leakage.over_limit(text, max_tokens)
    with open(work / ("ex_%04d.txt" % i), "w", encoding="utf-8", newline="\n") as fh:
        for h in sorted(hashes):
            fh.write(h + "\n")
    (work / ("ol_%04d.json" % i)).write_text(json.dumps({"rows": over, "of": of}), encoding="utf-8")


def part_rows(mixes, work, k, size):
    """(mix name, text) of the global non-empty rows [k*size, (k+1)*size), in digest order."""
    idx = json.loads((work / "index.json").read_text(encoding="utf-8"))
    lo, hi, start, out = k * size, (k + 1) * size, 0, []
    for (name, path), rec in zip(mixes, idx):
        end = start + rec["nonempty"]
        if end > lo and start < hi:
            texts = [t for t in (leakage.row_text(r) for r in leakage.rows_of(path)) if leakage.normal_text(t)]
            for j in range(max(lo, start), min(hi, end)):
                out.append((name, texts[j - start]))
            del texts
        start = end
    return out


def embed_part(mixes, work, k, size, embed):
    rows = part_rows(mixes, work, k, size)
    t0 = time.time()
    vectors = embed([t for _n, t in rows])
    seconds = time.time() - t0
    with open(work / ("ve_%04d.txt" % k), "w", encoding="utf-8", newline="\n") as fh:
        for (n, _t), v in zip(rows, vectors):
            fh.write(json.dumps({"mix": n, "v": leakage._encode(v)}, sort_keys=True) + "\n")
    rec = {"part": k, "rows": len(rows), "seconds": round(seconds, 1),
           "gpu_reading": getattr(embed, "gpu_reading", None)}
    (work / ("ve_%04d.json" % k)).write_text(json.dumps(rec), encoding="utf-8")
    return rec


def _merged_hashes(paths_names):
    """Stream (hash, sorted names) in hash order from sorted per-file hash lists."""
    def lines(path, name):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                yield line.rstrip("\n"), name
    cur, names = None, set()
    for h, name in heapq.merge(*(lines(p, n) for p, n in paths_names)):
        if h != cur:
            if cur is not None:
                yield cur, sorted(names)
            cur, names = h, set()
        names.add(name)
    if cur is not None:
        yield cur, sorted(names)


def _write_mapping(fh, items):
    fh.write("{")
    first = True
    for k, v in items:
        if not first:
            fh.write(", ")
        first = False
        fh.write(json.dumps(k) + ": " + json.dumps(v, sort_keys=True))
    fh.write("}")


def merge(mixes, work, out, embedded, meta, extra=None):
    """`meta`: embed_model, embed_device, gpu_idle_reading, limit_tokens (None when not embedded)."""
    idx = json.loads((work / "index.json").read_text(encoding="utf-8"))
    files = {}
    for name, rec in zip([m[0] for m in mixes], idx):
        files.setdefault(name, []).append(rec["sha256"])
    rows_per_file = [{"mix": r["mix"], "sha256": r["sha256"], "rows": r["rows"]} for r in idx]
    scalars = {"schema": leakage.SCHEMA, "embed_cosine": leakage.EMBED_COSINE,
               "shingle_words": overlap.SHINGLE, "hash_chars": overlap.HASH_CHARS,
               "files": files, "rows_per_file": rows_per_file}
    nparts = 0
    if embedded:
        over = [json.loads((work / ("ol_%04d.json" % i)).read_text()) for i in range(len(mixes))]
        scalars.update({"embed_model": meta["embed_model"], "embed_device": meta["embed_device"],
                        "gpu_idle_reading": meta["gpu_idle_reading"],
                        "rows_over_length_limit": {"estimate": "characters / 4 above the model's limit",
                                                   "limit_tokens": meta["limit_tokens"],
                                                   "rows": sum(o["rows"] for o in over),
                                                   "of": sum(o["of"] for o in over)}})
        total = sum(r["nonempty"] for r in idx)
        size = meta["part_size"]
        nparts = -(-total // size) if total else 0
    scalars.update(extra or {})
    streamed = {"hashes": lambda: _merged_hashes([(work / ("sh_%04d.txt" % i), m[0]) for i, m in enumerate(mixes)]),
                "exact": lambda: _merged_hashes([(work / ("ex_%04d.txt" % i), m[0]) for i, m in enumerate(mixes)])}
    if embedded:
        streamed["vectors"] = None
    keys = sorted(list(scalars) + list(streamed))
    counts = {}
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        fh.write("{")
        for n, key in enumerate(keys):
            if n:
                fh.write(", ")
            fh.write(json.dumps(key) + ": ")
            if key == "vectors":
                fh.write("[")
                c = 0
                for k in range(nparts):
                    with open(work / ("ve_%04d.txt" % k), encoding="utf-8") as vf:
                        for line in vf:
                            if c:
                                fh.write(", ")
                            fh.write(line.rstrip("\n"))
                            c += 1
                fh.write("]")
                counts[key] = c
            elif key in streamed:
                c = [0]

                def counted(it):
                    for x in it:
                        c[0] += 1
                        yield x
                _write_mapping(fh, counted(streamed[key]()))
                counts[key] = c[0]
            else:
                fh.write(json.dumps(scalars[key], sort_keys=True))
        fh.write("}")
    return counts


def gpu_embedder():
    idle, reading = leakage.gpu_idle()
    if not idle:
        sys.exit("GPU not idle: " + reading)
    import os
    import embedding_store
    import sentence_transformers as st
    os.environ.pop("SHIMMER_BACKEND_PROFILE", None)
    wanted = embedding_store.model_for_language("en")
    name, model = embedding_store._resolve_model(st, wanted)
    assert model is not None and name == wanted, "the declared model did not load"
    model.max_seq_length = EMBED_MAX_TOKENS

    def embed(texts):
        # float32 rows; leakage._encode takes float(v) of each, the same values as lists of floats
        return list(model.encode(list(texts), normalize_embeddings=True, batch_size=BATCH, convert_to_numpy=True))
    embed.model_name, embed.device, embed.gpu_reading, embed.max_tokens = name, "gpu", reading, EMBED_MAX_TOKENS
    return embed


if __name__ == "__main__":
    cmd, mixes, work = sys.argv[1], read_mixes(sys.argv[2]), Path(sys.argv[3])
    work.mkdir(parents=True, exist_ok=True)
    t = time.time()
    if cmd == "index":
        r = index(mixes, work)
        print(len(r), "files", sum(x["rows"] for x in r), "rows", sum(x["nonempty"] for x in r), "non-empty")
    elif cmd == "shingles":
        for i in [int(x) for x in sys.argv[4].split(",")]:
            print(i, shingles(mixes, work, i), flush=True)
    elif cmd == "exact":
        for i in [int(x) for x in sys.argv[4].split(",")]:
            exact(mixes, work, i, EMBED_MAX_TOKENS)
    elif cmd == "embed":
        embed = gpu_embedder()
        print(json.dumps(embed_part(mixes, work, int(sys.argv[4]), int(sys.argv[5]), embed)))
    elif cmd == "merge":
        out, embedded = sys.argv[4], sys.argv[5] == "embedded"
        extra = json.loads(Path(sys.argv[6]).read_text(encoding="utf-8")) if len(sys.argv) > 6 else None
        meta = json.loads((work / "meta.json").read_text(encoding="utf-8")) if embedded else None
        print(json.dumps(merge(mixes, work, out, embedded, meta, extra)))
    print("seconds", round(time.time() - t, 1))
