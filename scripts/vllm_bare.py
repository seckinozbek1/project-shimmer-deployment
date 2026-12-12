"""The vLLM route of the bare-model backend (issue #264, task A3): every free or constrained generation the
negotiation passes ask of a local model (neg_advisor.py, neg_advisor_marked.py, negotiation_b1.py), through the
one server and the one set of rules scripts/vllm_route.py has for an agent's call. The passes whose own files the
preregistration froze (B1, the document judge, the replay pass) stay on transformers (config/vllm_sites.json).

OFF as shipped: it serves only when SHIMMER_VLLM_AGENTS names SITE (scripts/vllm_link.py; on RunPod
tools/runpod/pod_model.py sets it from config/runpod_model.json `vllm.on`). Off, nothing here runs.

What it does not serve is declared in config/vllm_sites.json and stays on transformers by that declaration:
a choice decision (LocalBackend.choose) and a reader with a declared candidate adapter. Nothing falls
back: a server that is missing, broken or refused is ServerFailed, a named failure recorded by its caller."""
from __future__ import annotations

import gc
from pathlib import Path
from types import SimpleNamespace

import final_models
import vllm_link

SITE = "BARE_MODEL"


class ServerFailed(final_models.GenerationFailure):
    """The call could not be served by vLLM: one recorded failed call, never run on transformers instead."""
    kind = "vllm_route"


def on():
    """True when the switch routes the bare-model backend. A switch naming no Python is refused, never off."""
    return vllm_link.routed(SITE)


def serves(reader):
    """Whether this reader's generations go to vLLM: the switch is on and it declares no candidate adapter."""
    return on() and not reader.get("adapter")


def attention():
    """The attention a served call records (the engine in place of a kernel), or None when off."""
    if not on():
        return None
    return dict.fromkeys(("attention_implementation", "sdpa_backend", "attention_decision", "prefill",
                          "prefill_chunk_tokens", "prefill_decision")) | {
        "engine": "vllm", "engine_decision": vllm_link.sealed_job().get("producer_decision")}


def backend(base):
    """`base` (bare_model.LocalBackend) itself while the switch is off; on, `base` with its generations served."""
    if not on():
        return base

    class ServedBackend(base):
        _served = None

        def prepare(self):
            if not serves(self.reader):
                with vllm_link.card_for(self.reader["model_id"], vllm_link.SERVER_DEVICE):
                    return super().prepare()
            import bare_model
            self._served = Served(self.reader, self.run_context)
            self._tok, checkpoint = self._served.tok, self.reader.get("checkpoint") or bare_model.TUNED
            if self._served.target["tuned"]:
                record, digest = bare_model.checkpoint_record(checkpoint, final_models.specification("producer"))
            else:
                revision = Path(self._served.target["checkpoint"]).name
                digest = "snapshot:" + revision
                record = {"checkpoint": bare_model.BASE, "model_id": self.reader["model_id"], "revision": revision,
                          "model_safetensors_sha256": None, "adapter_sha256": None, "adapter_applied": False,
                          "adapter_checkpoint": None}
            return {"model_id": self.reader["model_id"], "digest": digest, "checkpoint": record,
                    "decoding": dict(self.reader["decoding"]["kwargs"]), "attention": attention()}

        def max_context(self):
            return super().max_context() if self._served is None else self._served.max_context

        def serve(self, system, user, max_new_tokens, request=None, constraint=None):
            """One generation on the server, after any model a choice decision loaded here is let go."""
            if self._mdl is not None:
                self._mdl = None
                gc.collect()
            return self._served.generate(self._render(system, user), max_new_tokens, request, constraint)

        def generate(self, system, user, max_new_tokens):
            if self._served is None:
                return super().generate(system, user, max_new_tokens)
            return self.serve(system, user, max_new_tokens)

        def choose(self, system, user, answers):
            if self._served is not None and self._mdl is None:
                # The declared exception: its thresholds were measured on transformers' logits. The server gives
                # the card back first.
                with vllm_link.card_for(self.reader["model_id"], vllm_link.SERVER_DEVICE):
                    super().prepare()
            return super().choose(system, user, answers)

    return ServedBackend


class Served:
    """One reader's model on its vLLM server. No weights are loaded here and no server is started before the
    first generate()."""

    def __init__(self, reader, run_context):
        import vllm_route
        self.model_id, self.run_context, self.decoding = reader["model_id"], run_context, reader["decoding"]
        sealed = vllm_link.sealed_job()
        if reader["backend"] not in vllm_route.backends(sealed):
            raise vllm_route.RouteRefused("the vLLM switch does not admit %s" % reader["backend"])
        if reader["backend"] == vllm_route.PRODUCER_BACKEND and final_models.mode() == "final" \
                and reader.get("checkpoint") == "base":
            # The producer's pinned base without its adapter (bare_model.load_base_checkpoint): the same
            # checked files, in the dtype that load gives them.
            self.target = {"checkpoint": final_models.base_path("producer", final_models.specification("producer")),
                           "adapter": None, "lora_rank": None, "adapter_bytes": 0, "dtype": sealed["producer_dtype"],
                           "tuned": True, "backend": reader["backend"], "identity": {}}
        else:
            self.target = vllm_route.target_of(SimpleNamespace(backend=reader["backend"]), self.model_id, sealed)
        self.tok, self.config = vllm_route.tokenizer(self.model_id, self.target["checkpoint"])
        self.max_context = min(int(self.config.max_position_embeddings), int(sealed["max_model_len"]))

    def generate(self, prompt, max_new_tokens, request=None, constraint=None):
        """One rendered prompt. `request` is the constraint the server builds (vllm_link.request_error) and
        `constraint(tok, prompt_tokens, eos)` the runner's own, whose digests must be equal. Returns what
        bare_model.LocalBackend.generate returns, `truncated` and the constraint's record beside."""
        import vllm_route
        try:
            return self._generate(vllm_route, prompt, int(max_new_tokens), request, constraint)
        except final_models.GenerationFailure:
            raise
        except vllm_link.RequestFailed as exc:
            raise (final_models.named_generation_failure(RuntimeError(exc.server_error)) or ServerFailed(exc)) from exc
        except Exception as exc:
            raise ServerFailed(exc) from exc

    def _generate(self, route, prompt, allowance, request, constraint):
        sealed, target, path = vllm_link.sealed_job(), self.target, self.target["checkpoint"]
        eos = route.policy_stops(self.decoding)
        quant, why = route.quant_of(path), route.generation_refusal(path)
        if why:
            raise route.RouteRefused(why)
        dtypes = (route.tuned_dtype_plan(target["dtype"], quant) if target["tuned"]
                  else route.dtype_plan(sealed["dtype"], quant))
        plan, why = route.memory_plan(self.config, path, sealed["max_model_len"],
                                      float(sealed["gpu_memory_utilization"]), route.card_bytes(), target["adapter_bytes"])
        if why:
            raise route.RouteRefused(why)
        ids = self.tok(prompt, return_tensors="pt", add_special_tokens=False)["input_ids"][0].tolist()
        local = constraint(self.tok, len(ids), eos).summary() if constraint is not None else None
        log_dir, sent = Path(self.run_context.run_dir) / "logs" / "vllm_server", {}
        for attempt in range(route.YIELD_RESTARTS + 1):
            link = route.live_link(self.model_id, path, self.tok, log_dir, sealed, int(sealed["max_model_len"]), plan,
                                   dtypes, self.config, sent, self.run_context, target)
            try:
                reply = link.generate(ids, allowance, eos, request, seconds=int(sealed["request_seconds"]))
                break
            except vllm_link.Yielded:      # shut down for a load before this was sent: started again, then a failure
                if attempt == route.YIELD_RESTARTS:
                    raise
        if not route.same_constraint(local, reply["constraint"]):
            raise route.RouteRefused("the server's constraint is not the runner's (declaration or contract digest)")
        out = list(reply["token_ids"])
        _, truncated = route.stop_of(out[-1] if out else None, eos, len(out), allowance, reply["finish_reason"])
        result = {"text": self.tok.decode(out, skip_special_tokens=True), "payload": prompt, "form": "rendered_prompt",
                  "output_tokens": len(out), "truncated": truncated, "attention": attention(),
                  "prefill": {"prompt_tokens": len(ids), "chunks": 0, "chunked_tokens": 0, "tail_tokens": len(ids),
                              "prefill_seconds": None,
                              "vllm": dict(sent["attention"], request_seconds=reply["seconds"],
                                           finish_reason=reply["finish_reason"])}}
        if local is not None:
            result["constraint"] = dict(reply["constraint"], runner_source=local.get("source"))
        return result
