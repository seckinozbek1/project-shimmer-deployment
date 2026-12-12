"""Where Shimmer's code reaches a local model (issue #264): the sites found in the code, and what
config/vllm_sites.json declares of each. Reads source text only, imports no model library.

    py -3.12 -X utf8 scripts/vllm_sites.py        prints every site with what is declared of it

A site is `file::function` holding a call that loads a local model, generates on one or reads its logits.
Each is declared once: `wired` (under the vLLM switch it is never reached for the wired agents and readers) or an
exception with its reason. A `file::*` entry covers a whole file of retired or training tooling."""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECLARED = ROOT / "config" / "vllm_sites.json"
FOLDERS = ("scripts", "tools", "benchmark/baselines", "benchmark/adapters", "tuning", "corpus_ingest")
# The ways a local model is loaded, asked or read in this repository.
CALLS = {"generate_with_prefill", "next_token_logits", "_load_qwen", "load_base_checkpoint", "SentenceTransformer", "LLM"}
LOADED = {"AutoModel", "AutoModelForCausalLM", "AutoModelForSequenceClassification", "PeftModel"}
MODELS = {"model", "mdl", "llm", "base", "wrapped"}


def _last(node):
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else None


def _reaches(call):
    name, owner = _last(call.func), _last(getattr(call.func, "value", None))
    return (name in CALLS or (name == "from_pretrained" and owner in LOADED) or (name == "generate" and owner in MODELS)
            or (name in ("resident", "load") and owner == "final_models"))


def sites_in(source, name):
    """{`name::function`} of every call in `source` that reaches a local model."""
    found = set()

    def walk(node, where):
        for child in ast.iter_child_nodes(node):
            inner = where
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                inner = where + [child.name]
            elif isinstance(child, ast.Call) and _reaches(child):
                found.add("%s::%s" % (name, ".".join(where) or "module"))
            walk(child, inner)
    walk(ast.parse(source), [])
    return found


def _scanned(path):
    """Not a check, a fixture or archived code: none of those runs in a review or a measurement."""
    return not (path.name.endswith("_checks.py") or path.name in ("verify_session1.py", "vllm_sites.py")
                or {"archived", "fixtures", "__pycache__"} & set(path.parts))


def found(root=ROOT):
    out = set()
    for folder in FOLDERS:
        for path in sorted((root / folder).rglob("*.py")):
            if _scanned(path.relative_to(root)):
                out |= sites_in(path.read_text(encoding="utf-8-sig"), path.relative_to(root).as_posix())
    return out


def declared(path=DECLARED):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def problems(sites, agents, value):
    """Every way the declaration fails the code, one line each; empty when each site and each local agent is
    either wired or an exception with a reason, and nothing declared is gone from the code."""
    wired, out = set(value["wired"]), []
    excepted = {s: e.get("reason") for e in value["exceptions"] for s in e["sites"]}
    for s, reason in excepted.items():
        if not (isinstance(reason, str) and reason.strip()):
            out.append("an exception with no reason: " + s)
    out += ["wired and an exception: " + s for s in sorted(wired & set(excepted))]
    whole = {s[:-3] for s in excepted if s.endswith("::*")}
    out += ["not declared: " + s for s in sorted(sites - wired - set(excepted)) if s.split("::")[0] not in whole]
    files = {s.split("::")[0] for s in sites}
    out += ["declared, not in the code: " + s for s in sorted((wired | set(excepted)) - sites)
            if s[:-3] not in files or not s.endswith("::*")]
    named = set(value["agents"]) | set(value["agents_not_wired"])
    out += ["a local agent not declared: " + a for a in sorted(set(agents) - named)]
    out += ["declared, not a local agent: " + a for a in sorted(named - set(agents))]
    out += ["an agent both ways: " + a for a in sorted(set(value["agents"]) & set(value["agents_not_wired"]))]
    out += ["an agent not wired for no reason: " + a for a, why in value["agents_not_wired"].items() if not why.strip()]
    return out


def local_agents(root=ROOT):
    """The registered agents a run can put on a local model."""
    import decoding_policy
    agents = json.loads((root / "config" / "agent_registry.json").read_text(encoding="utf-8"))["agents"]
    return {n for n, a in agents.items()
            if {a.get("backend"), (a.get("local") or {}).get("backend")} & set(decoding_policy.LOCAL_BACKENDS)}


if __name__ == "__main__":
    try:
        told = declared()
    except OSError:
        told = {"wired": [], "exceptions": []}
    for line in sorted(found()):
        print(line, "WIRED" if line in told["wired"] else "")
    sys.exit(0)
