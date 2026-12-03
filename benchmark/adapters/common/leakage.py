"""The leakage proof of D-S100 item 2 for an item set, before its read (D-S102 item 3).

Split so no one reads both sides, as `overlap.py` is: the side that holds the training,
tuning, calibration and development rows makes a digest of FINGERPRINTS only (hashes and
embedding vectors, never text); role B checks its candidate items against it in its own
folder and returns counts and source ids. Three tests, their thresholds written here before
any read:

  exact      the document's text, any one of its parts or any one of its rules, lower-cased
             words joined by one space, has the same SHA-256 as a row's (a row: every string
             value at any depth, joined by one space)
  shingle    the document shares an 8-word run with any row (`overlap.py`'s rule: one shared
             run is enough, stricter than any containment fraction)
  embedding  the cosine between the vector of the document's parts and a row's is at least
             EMBED_COSINE, vectors from the declared embedding model, unit-normalised

A document flagged by any test is excluded before the draw (`build --exclude` reads the file).

  leakage-digest --mix <name>=<file> [...] --out <digest.json.gz> [--embed]
  leakage --digest <digest.json.gz> --input <release file> [--sample <file>] --out <file> [--embed]

`--embed` loads the embedding model (`scripts/embedding_store.py`'s declared model, local files
only) on whichever machine runs the command; both sides must use it or neither. The near-duplicate
test by groups (a source document or group shared with a training, tuning, development or fresh
set) is the `source` record of the probe's plan: those sets' declared sources, compared by name.
"""
from __future__ import annotations

import base64
import gzip
import hashlib
import json
import math
from pathlib import Path

from . import overlap

EMBED_COSINE = 0.90          # written before any read (D-S100 item 2)
VECTOR_DIGITS = 4
SCHEMA = "leakage-digest-v1"


def normal_text(text) -> str:
    return " ".join(overlap.words(text))


def exact_hash(text) -> str:
    return hashlib.sha256(normal_text(text).encode("utf-8")).hexdigest()


def row_text(row) -> str:
    return " ".join(s for s in overlap._strings(row) if str(s).strip())


def _encode(vector) -> str:
    return base64.b64encode(json.dumps([round(float(v), VECTOR_DIGITS) for v in vector]).encode("ascii")).decode("ascii")


def _decode(text):
    return json.loads(base64.b64decode(text.encode("ascii")).decode("ascii"))


def _unit(vector):
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


def cosine(a, b) -> float:
    return sum(x * y for x, y in zip(_unit(a), _unit(b)))


def rows_of(path) -> list:
    """The rows of a row file. A JSON-lines file: one row per line. One JSON document: a list gives
    one row per element; an object gives one row per element of each of its lists (a mix file's
    `rows`, `held_out` and the like) and one row per top-level string of eight words or more, so a
    file holding twelve thousand rows is never read as one row (measured 9 November: the auditor's
    mix files are such objects)."""
    text = Path(path).read_text(encoding="utf-8")
    try:
        value = json.loads(text)
    except ValueError:
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    if isinstance(value, list):
        return list(value)
    if isinstance(value, dict):
        return _object_rows(value)
    return [value]


def _object_rows(value) -> list:
    """An object's rows: each element of each of its lists, at any depth of nested objects (a
    `{"data": {"train": [...]}}` file included), and each string of eight words or more held
    directly by an object; a list's elements are rows and are not opened further."""
    out = []
    for v in value.values():
        if isinstance(v, list):
            out.extend(v)
        elif isinstance(v, dict):
            out.extend(_object_rows(v))
        elif isinstance(v, str) and len(overlap.words(v)) >= overlap.SHINGLE:
            out.append(v)
    return out


def over_limit(text, max_tokens) -> bool:
    """An estimate (characters / 4) of whether a text runs past the embedding model's length limit,
    past which its embedding sees nothing; only the shingle test covers the rest."""
    return bool(max_tokens) and len(text) / 4 > max_tokens


def digest(mixes, embed=None) -> dict:
    """The fingerprints of `mixes` [(name, path)]: overlap's shingle digest, each row's exact
    hash, and with `embed` (texts -> vectors) each row's vector, with the mix names."""
    data = dict(overlap.digest(mixes), schema=SCHEMA, embed_cosine=EMBED_COSINE)
    exact, rows, per_file = {}, [], []
    for name, path in mixes:
        file_rows = rows_of(path)
        per_file.append({"mix": name, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                         "rows": len(file_rows)})
        for row in file_rows:
            text = row_text(row)
            if not normal_text(text):
                continue
            names = exact.setdefault(exact_hash(text), [])
            if name not in names:
                names.append(name)
            rows.append((name, text))
    data["exact"] = {h: sorted(n) for h, n in sorted(exact.items())}
    # per file, the rows read, for the vekil to compare with each file's own count
    data["rows_per_file"] = per_file
    if embed is not None:
        vectors = embed([t for _n, t in rows])
        data["vectors"] = [{"mix": n, "v": _encode(v)} for (n, _t), v in zip(rows, vectors)]
        data["embed_model"] = getattr(embed, "model_name", None)
        data["embed_device"] = getattr(embed, "device", None)
        data["gpu_idle_reading"] = getattr(embed, "gpu_reading", None)
        limit = getattr(embed, "max_tokens", None)
        data["rows_over_length_limit"] = {"estimate": "characters / 4 above the model's limit", "limit_tokens": limit,
                                          "rows": sum(1 for _n, t in rows if over_limit(t, limit)), "of": len(rows)}
    return data


def write_digest(data, out):
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        json.dump(data, fh, sort_keys=True)


def read_digest(path) -> dict:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        data = json.load(fh)
    if data.get("schema") != SCHEMA or data.get("embed_cosine") != EMBED_COSINE:
        raise ValueError("the digest is not a leakage digest with this file's thresholds")
    if data.get("shingle_words") != overlap.SHINGLE or data.get("hash_chars") != overlap.HASH_CHARS:
        raise ValueError("the digest was made with another run length or hash length")
    return data


def doc_texts(doc) -> tuple:
    """(whole text, [part and rule texts], the parts joined) of one adapter document."""
    parts = [p["text"] for p in doc["parts"]]
    pieces = parts + [r["text"] for r in doc["rules"]]
    return " ".join(pieces), pieces, " ".join(parts)


def near_by_embedding(doc_vectors, vectors, chunk=512) -> list:
    """Per document vector, the sorted mixes of every row at cosine EMBED_COSINE or above. Every
    vector is unit-normalised once; with numpy the cosines are one matrix product per chunk of
    documents (10,000 documents against 10,000 rows is seconds), else plain Python."""
    if not vectors:
        return [[] for _ in doc_vectors]
    mixes = [m for m, _v in vectors]
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is None:
        rows = [_unit(v) for _m, v in vectors]
        return [sorted({mixes[j] for j, r in enumerate(rows) if sum(x * y for x, y in zip(_unit(d), r)) >= EMBED_COSINE})
                for d in doc_vectors]
    rows = np.asarray([v for _m, v in vectors], dtype=np.float32)
    rows /= np.maximum(np.linalg.norm(rows, axis=1, keepdims=True), 1e-12)
    out = []
    for start in range(0, len(doc_vectors), chunk):
        block = np.asarray(doc_vectors[start:start + chunk], dtype=np.float32)
        block /= np.maximum(np.linalg.norm(block, axis=1, keepdims=True), 1e-12)
        sims = block @ rows.T
        for row in sims:
            out.append(sorted({mixes[j] for j in np.nonzero(row >= EMBED_COSINE - 1e-6)[0]}))
    return out


def flagged(doc, data, vectors=None, doc_vector=None, near=None) -> dict:
    """Which tests flag one adapter document, and the mixes they name (`near`, the embedding
    test's mixes for this document, when computed for all documents at once)."""
    whole, pieces, _parts = doc_texts(doc)
    out = {}
    hit = sorted({n for t in [whole] + pieces for n in data["exact"].get(exact_hash(t), [])})
    if hit:
        out["exact"] = hit
    shared = set().union(*(overlap.shingle_hashes(t) for t in pieces)) & data["hashes"].keys()
    if shared:
        out["shingle"] = sorted({n for h in shared for n in data["hashes"][h]})
    if near is None and vectors is not None and doc_vector is not None:
        near = near_by_embedding([doc_vector], vectors)[0]
    if near:
        out["embedding"] = near
    return out


def embedding_sides_agree(data, embed):
    """Both sides embed with one declared model, or neither embeds."""
    if (embed is None) != ("vectors" not in data):
        raise ValueError("both sides embed or neither: the digest %s vectors" % ("holds" if "vectors" in data else "holds no"))
    if embed is not None and getattr(embed, "model_name", None) != data.get("embed_model"):
        raise ValueError("the two sides embedded with different models")
    if embed is not None and getattr(embed, "device", None) != data.get("embed_device"):
        raise ValueError("the two sides embedded on different devices: one device for both sides (D-400)")


def check(adapter, records, data, options=None, embed=None) -> dict:
    """Counts per test and per mix, and the source ids of every flagged document (never text)."""
    docs = adapter.documents(records, dict(options or {}, development=True))
    embedding_sides_agree(data, embed)
    vectors = [(r["mix"], _decode(r["v"])) for r in data.get("vectors", [])] if embed is not None else None
    near = (near_by_embedding(embed([doc_texts(d)[2] for d in docs]), vectors) if embed is not None
            else [None] * len(docs))
    by_test, by_mix, ids = {}, {}, []
    for doc, close in zip(docs, near):
        found = flagged(doc, data, near=close)
        if not found:
            continue
        ids.append(str(doc["source_document_id"]))
        for test, mixes in found.items():
            by_test[test] = by_test.get(test, 0) + 1
            for m in mixes:
                by_mix[m] = by_mix.get(m, 0) + 1
    return {"benchmark": adapter.BENCHMARK, "schema": "leakage-check-v1",
            "thresholds": {"exact": "equal normalised text", "shingle_words": overlap.SHINGLE,
                           "embed_cosine": EMBED_COSINE if embed is not None else None},
            "embed_model": data.get("embed_model") if embed is not None else None,
            "embed_device": getattr(embed, "device", None), "gpu_idle_reading": getattr(embed, "gpu_reading", None),
            "digest_files": data["files"], "documents_checked": len(docs), "documents_flagged": len(ids),
            "flagged_by_test": dict(sorted(by_test.items())), "flagged_by_mix": dict(sorted(by_mix.items())),
            "source_document_ids": sorted(ids)}


GPU_IDLE_MEMORY_MIB = 1024     # a gate, a seal or a model load holds more than this
GPU_IDLE_UTILISATION = 10      # percent


def gpu_idle(run=None):
    """(idle, reading): the GPU runs no gate, seal or other GPU job (D-399), read from nvidia-smi
    and recorded: memory in use at most GPU_IDLE_MEMORY_MIB and utilisation at most
    GPU_IDLE_UTILISATION percent. A desktop application nvidia-smi lists as a compute process with
    no memory in use does not count as a job (measured 9 November: one such process at 0 MiB, 0
    percent), so the reading names the processes listed but the test reads the load."""
    import subprocess
    run = run or subprocess.run
    try:
        done = run(["nvidia-smi", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
                   capture_output=True, text=True, timeout=30,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, "nvidia-smi could not be read: %s" % type(exc).__name__
    if done.returncode != 0:
        return False, "nvidia-smi exit %s" % done.returncode
    try:
        used, util = (int(float(x)) for x in done.stdout.strip().splitlines()[0].split(","))
    except (ValueError, IndexError):
        return False, "nvidia-smi gave no memory and utilisation reading"
    idle = used <= GPU_IDLE_MEMORY_MIB and util <= GPU_IDLE_UTILISATION
    return idle, "%d MiB in use, %d percent utilisation" % (used, util)


def declared_embedder(device="cpu"):
    """The embedding model scripts/embedding_store.py declares, local files only: texts -> vectors.
    `device` cpu (the default and the fallback) or gpu, the laptop's GPU only when `gpu_idle` reads it
    idle (D-399: no gate, seal or other GPU job; at most GPU_IDLE_MEMORY_MIB in use and
    GPU_IDLE_UTILISATION percent, a listed process under both counting as no job), the reading taken
    once, before the load, and recorded on the embedder.
    Measured 9 November 2026: 0.90 seconds per 80-word text on the laptop's CPU (200 invented texts,
    180 seconds; the load 22.5 seconds), 4.6 seconds for the same 200 on its GPU."""
    import sys
    root = Path(__file__).resolve().parents[3]
    if str(root / "scripts") not in sys.path:
        sys.path.insert(0, str(root / "scripts"))
    import embedding_store
    import sentence_transformers as st
    import os
    wanted = embedding_store.model_for_language("en")
    if device not in ("cpu", "gpu"):
        raise ValueError("the embedding device is cpu or gpu")
    reading = None
    if device == "gpu":
        idle, reading = gpu_idle()
        if not idle:
            raise ValueError("the GPU is not idle (%s); run on the cpu" % reading)
    # embedding_store chooses the GPU when one is present unless the local profile is set, so the
    # profile is set for a CPU load (D-388) and put back after.
    before = os.environ.get("SHIMMER_BACKEND_PROFILE")
    if device == "cpu":
        os.environ["SHIMMER_BACKEND_PROFILE"] = "local"
    else:
        os.environ.pop("SHIMMER_BACKEND_PROFILE", None)
    try:
        name, model = embedding_store._resolve_model(st, wanted)
    finally:
        if before is None:
            os.environ.pop("SHIMMER_BACKEND_PROFILE", None)
        else:
            os.environ["SHIMMER_BACKEND_PROFILE"] = before
    if model is None or name != wanted:
        raise ValueError("the declared embedding model %s did not load; no fallback is used" % wanted)
    embed = lambda texts: [list(map(float, v)) for v in model.encode(list(texts), normalize_embeddings=True)]  # noqa: E731
    embed.model_name = name
    embed.device = device
    embed.gpu_reading = reading
    embed.max_tokens = getattr(model, "max_seq_length", None)
    return embed
