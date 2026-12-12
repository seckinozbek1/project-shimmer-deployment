"""Proofs of issue #264 (task A3): every site that reaches a local model is wired to vLLM or a declared exception
(config/vllm_sites.json), and the bare-model backend is served by the one server (scripts/vllm_bare.py). Fixtures
only: a stand-in link that builds its constraint as the real server does, no model, no vLLM.

    py -3.12 -X utf8 scripts/vllm_everywhere_checks.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import vllm_route_checks as vrc  # it puts scripts/ and benchmark/baselines on sys.path

import agent_wrapper
import bare_model
import decoding_policy
import envelope_decoding_checks as edc
import final_models
import neg_advisor
import negotiation_b1
import schema_decoding
import vllm_bare
import vllm_link
import vllm_replay  # noqa: F401  patched by machine()
import vllm_route
import vllm_sites

ON = dict(vrc.ON, **{vllm_link.AGENTS_ENV: vllm_bare.SITE})
SCHEMA = {"type": "object", "keys": [["stance", {"type": "enum", "values": ["accept", "reject"]}, True]]}
REPLY = '{"stance":"accept"}'


def reader(**over):
    return dict({"backend": "local_auditor", "model_id": "fixture", "model_mode": "base", "checkpoint": "base",
                 "agent": "VERIFIER", "decoding": decoding_policy.policy("local_auditor"), "max_new_tokens": 64,
                 "attention": bare_model.attention_record()}, **over)


@contextmanager
def machine(link=None, tmp=None, env=ON):
    """A rented machine with the switch as `env` sets it; loading any transformers model fails the proof."""
    start = ({} if link is None else
             {"start": patch.object(vllm_route, "start", lambda m, p, t, log_dir=None, target=None: vrc.started(link))})
    with patch.dict(os.environ, env), patch.object(agent_wrapper, "_load_qwen", vrc.no_transformers), \
            patch.object(bare_model.LocalBackend, "prepare", vrc.no_transformers), \
            patch.object(agent_wrapper, "_local_checkpoint_path", lambda m: "/models/fixture"), \
            patch("huggingface_hub.snapshot_download", lambda *a, **k: "/models/fixture"), \
            patch.object(vllm_route, "tokenizer", lambda m, p: (vrc.TOK, vrc.CONFIG)), \
            patch.object(vllm_route, "_replay", lambda: vrc.REPLAY), \
            patch.object(vllm_route, "card_bytes", lambda: vrc.CARD), \
            patch.object(vllm_route, "transformers_version", lambda: "4.51.3"), \
            patch.dict(vllm_link._FAILED, clear=True):
        with start.get("start") or patch.object(vllm_route, "job_for", lambda *a: dict.fromkeys(vllm_link.JOB_FIELDS) | {
                "protocol": vllm_link.PROTOCOL}), patch.object(vllm_route, "free_gpu", lambda: None), \
                patch.object(vllm_replay, "child_env", lambda *a: dict(os.environ)), \
                patch.object(vrc.REPLAY, "child_env", lambda *a: dict(os.environ), create=True):
            yield bare_model.RunContext(tmp or tempfile.gettempdir(), "fixture")


def prove_sites():
    value, sites, agents = vllm_sites.declared(), vllm_sites.found(), vllm_sites.local_agents()
    assert vllm_sites.problems(sites, agents, value) == [], vllm_sites.problems(sites, agents, value)
    new = vllm_sites.sites_in("def ask(model):\n    return model.generate(1)\n", "scripts/new.py")
    for what, args in {
            "not declared: scripts/new.py::ask": (sites | new, agents, value),
            "a local agent not declared: NEW": (sites, agents | {"NEW"}, value),
            "declared, not in the code: scripts/gone.py::f": (sites, agents, dict(value, wired=value["wired"] + ["scripts/gone.py::f"])),
            "an exception with no reason: scripts/gone.py::f": (sites, agents, dict(value, exceptions=value["exceptions"] + [
                {"sites": ["scripts/gone.py::f"], "reason": " "}]))}.items():
        assert what in vllm_sites.problems(*args), what


def prove_off():
    with patch.dict(os.environ):
        for name in (vllm_link.AGENTS_ENV, vllm_link.JOB_ENV, vllm_link.PYTHON_ENV):
            os.environ.pop(name, None)
        assert not vllm_bare.on() and vllm_bare.backend(bare_model.LocalBackend) is bare_model.LocalBackend
        assert type(negotiation_b1.make_backend(reader(), None)) is bare_model.LocalBackend
        assert type(neg_advisor.make_advisor_backend(reader(), None)).__bases__ == (bare_model.LocalBackend,)


def prove_served():
    link = vrc.StandInLink(edc.V_VALID)
    with tempfile.TemporaryDirectory() as tmp, machine(link, tmp) as context:
        declared = reader()
        backend = negotiation_b1.make_backend(declared, context)
        loaded = backend.prepare()
        assert loaded["model_id"] == "fixture" and loaded["attention"]["engine"] == "vllm"
        assert not link.requests and getattr(link, "starts", 0) == 0      # no server before the first generation
        got = backend.generate("the system", "the question", 400)
        rendered = vrc.TOK.apply_chat_template([{"role": "system", "content": "the system"},
                                                {"role": "user", "content": "the question"}])
        assert got["text"] == edc.V_VALID and got["payload"] == rendered
        assert got["attention"]["engine"] == "vllm" and got["prefill"]["vllm"]["engine"] == "vllm"
        (sent,) = link.requests
        assert sent["ids"] == vrc.TOK.encode(rendered) and sent["constraint"] is None
        assert sent["eos"] == declared["decoding"]["kwargs"]["eos_token_id"]
        assert backend.max_context() == vrc.JOB["max_model_len"]


def prove_constraints():
    link = vrc.StandInLink(REPLY)
    with tempfile.TemporaryDirectory() as tmp, machine(link, tmp) as context:
        advisor = neg_advisor.make_advisor_backend(reader(), context)
        advisor.prepare()
        got = advisor.generate_constrained(None, "q", 64, SCHEMA, "advice:1")
        assert got["text"] == REPLY and got["constraint"]["contract_sha256"] == schema_decoding.digest(SCHEMA), got
        assert link.requests[-1]["constraint"] == {"schema": SCHEMA, "source": "advice:1"}
        link.tamper = {"contract_sha256": "another"}
        try:
            advisor.generate_constrained(None, "q", 64, SCHEMA, "advice:1")
            raise AssertionError("another constraint was accepted")
        except vllm_bare.ServerFailed:
            pass


def prove_missing_server():
    """No server: each prompt is one recorded failed call and the pass goes on; nothing loads on transformers."""
    prompts = [dict(prompt_id="p%d" % n, group="g", form="f", user="q", case_id="c", max_new_tokens=8) for n in range(2)]
    value = {"prompts": prompts, "config": {"models": [dict(group="g", agent="VERIFIER", checkpoint="base")]},
             "config_sha256": "0"}
    env = dict(ON, **{vllm_link.PYTHON_ENV: "no-such-python"})
    with tempfile.TemporaryDirectory() as tmp, machine(None, tmp, env):
        out, source = Path(tmp) / "out", Path(tmp) / "prompts.json"
        source.write_text("{}", encoding="utf-8")
        with patch.object(negotiation_b1, "read_file", lambda p: value):
            result = negotiation_b1.run(source, out, reader_for=lambda group, n: reader(max_new_tokens=n))
        records = [json.loads(p.read_text(encoding="utf-8")) for p in (out / "audit" / "model_replies").glob("*.json")]
    assert [r["failure"] for r in result["rows"]] == ["vllm_route"] * 2, result["rows"]
    assert [(r["backend_ok"], r["error"]) for r in records] == [(False, "vllm_route")] * 2, records
    assert final_models.generation_failure_kind(vllm_bare.ServerFailed("x")) == "vllm_route"   # the other passes' rule


def prove_choice():
    """A choice decision is the declared exception: the transformers model, after the server gave the card back."""
    seen = []

    def load(self):
        seen.append("load")
        raise RuntimeError("loaded")
    with tempfile.TemporaryDirectory() as tmp, machine(vrc.StandInLink(REPLY), tmp) as context:
        backend = negotiation_b1.make_backend(reader(), context)
        backend.prepare()
        with patch.object(bare_model.LocalBackend, "prepare", load), \
                patch.object(vllm_link, "yield_card", lambda *a, **k: seen.append("hand back")):
            try:
                backend.choose(None, "q", [])
            except RuntimeError:
                pass
        assert seen == ["hand back", "load"], seen


PROOFS = (
    (prove_sites, (vllm_sites, "problems", lambda *a: [])),
    (prove_off, (vllm_bare, "on", lambda: True)),
    (prove_served, (vllm_bare, "serves", lambda r: False)),
    (prove_constraints, (vllm_route, "same_constraint", lambda *a: True)),
    (prove_missing_server, (vllm_bare.ServerFailed, "kind", None)),
    (prove_choice, (vllm_link, "on_server_card", lambda device: False)),
)


class Everywhere(unittest.TestCase):
    def test_each_proof_passes_and_fails_with_its_rule_neutralised(self):
        for prove, (owner, name, value) in PROOFS:
            with self.subTest(prove.__name__):
                prove()
                with patch.object(owner, name, value):
                    with self.assertRaises(Exception):
                        prove()


def main():
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromTestCase(Everywhere))
    return result.wasSuccessful()


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
