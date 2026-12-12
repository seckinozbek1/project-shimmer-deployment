"""Shared helpers of the paired reading kit (D-1377, design docs/loop/stages/drafts/PAIRED_READING_DESIGN_20261209.md).
Python standard library only. No model, no network.

Every tool of the kit prints counts only. An error prints its exception type name only (never its message, a path
holding an item id, or text): see run_main."""
import hashlib
import json
import os
import random
import sys
from pathlib import Path

ARMS = ("prefix", "c1", "c2", "c3", "bare", "cloud")          # canonical arm order, fixed (design 3.3)
CRITERIA = ("a", "b", "c", "d", "e")
VALUES = ("A", "B", "tie")
NO_TEXT_LINE = "[No answer text: the stored reply was empty.]"
UNPARSED_LINE = "[Reply did not parse; no text was kept.]"   # D-1414 (3)
SCRUB_TOKEN = "[name]"
STREAMS = ("items", "pairs", "sides", "swap", "third", "bootstrap", "pairids")


class Refused(Exception):
    """A checked refusal: its message is safe to print (counts and names of checks only)."""


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path, fold=False):
    data = Path(path).read_bytes()
    return sha_bytes(data.replace(b"\r\n", b"\n") if fold else data)


def master_seed(rule_path):
    """The first 16 hex digits of the SHA-256 of the rule file's LF bytes, as an integer (design 3.4)."""
    return int(sha_file(rule_path, fold=True)[:16], 16)


def stream(seed, name, salt):
    """One independent generator per named stream: Random(int(sha256(f"{salt}:{seed}:{name}"), 16)).
    The salt is secret (16 random bytes, held only in the map, which readers are denied): without it the rule file,
    which readers hold, does not reveal any order, side, pair id or third-seat layout (review HIGH 1)."""
    if not salt:
        raise Refused("a stream needs the secret salt")
    return random.Random(int(hashlib.sha256(("%s:%d:%s" % (salt, seed, name)).encode("utf-8")).hexdigest(), 16))


MODEL_ID_RE = __import__("re").compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@-]{2,80}$")


def kit_commit():
    """(commit, clean) of the git tree holding this kit; ("unknown", False) without git."""
    import subprocess
    here = str(Path(__file__).resolve().parent)
    try:
        c = subprocess.run(["git", "-C", here, "rev-parse", "HEAD"], capture_output=True, text=True)
        s = subprocess.run(["git", "-C", here, "status", "--porcelain", "--", "."], capture_output=True, text=True)
    except OSError:
        return "unknown", False
    if c.returncode != 0:
        return "unknown", False
    return c.stdout.strip(), s.returncode == 0 and not s.stdout.strip()


def item_hash(salt, item_id):
    return sha_bytes((salt + str(item_id)).encode("utf-8"))[:12]


def pair_key(x, y):
    """Arm pair in canonical order."""
    if ARMS.index(x) > ARMS.index(y):
        x, y = y, x
    return x, y


def arm_pairs():
    return [(ARMS[i], ARMS[j]) for i in range(len(ARMS)) for j in range(i + 1, len(ARMS))]


def is_link(p):
    p = str(p)
    return os.path.islink(p) or (hasattr(os.path, "isjunction") and os.path.isjunction(p))


def inside(child, parent):
    c, p = Path(child).resolve(), Path(parent).resolve()
    return c == p or p in c.parents


def write_all_exclusive(files):
    """files: {path: bytes|str}. If any target exists, nothing is written (Refused). Text is written with LF."""
    targets = [Path(t) for t in files]
    if any(t.exists() for t in targets):
        raise Refused("an output exists already; nothing is written")
    for t in targets:
        t.parent.mkdir(parents=True, exist_ok=True)
    for t, data in files.items():
        if isinstance(data, str):
            data = data.encode("utf-8")
        with open(t, "xb") as f:
            f.write(data)


def dump_json(value):
    return json.dumps(value, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def read_jsonl(path):
    out = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines()):
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            raise Refused("a line of a JSONL file is not JSON")
    return out


def run_main(fn, argv=None):
    """Run fn(argv) -> int; a Refused prints 'refused: <safe message>', any other error its type name only."""
    try:
        return fn(argv)
    except Refused as exc:
        print("refused: %s" % exc)
        return 2
    except Exception as exc:  # noqa: BLE001 - only the type name is printed, by design
        print("stopped: %s" % type(exc).__name__)
        return 3


def fold(text):
    return text.replace("\r\n", "\n")


if __name__ == "__main__":
    sys.exit(0)
