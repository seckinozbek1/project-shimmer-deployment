#!/usr/bin/env python3
"""One small LoRA training run, then every prompt of prompts.json once through the base with that adapter: inside the
pod's pinned environment. training.json lies beside prompts.json (tools/output_quality_train.py writes it).

Trained: the pinned 4-bit base that "before" ran on, with checkpoint 168's loader and recipe (benchmark/baselines/
producer_train.py), on one user turn alone, as tier0_ask.py asks it. The prompt, the document in it included, is masked:
the loss is on the corrected reply only. The recipe's `loss_weighting` says how a group's pairs add up: absent or
"per_row" (the trial tier0-train-2), each pair alike with its reply tokens averaged within it, so a short reply's
tokens weigh more, the first one that chooses between a change and "ANSWER: no change" above all; "per_token"
(recipe 2), each reply token of the group alike, the set-aside loss the same way. After each pass the loss on the training documents set aside is read; the
adapter of the best pass is kept, and training stops once it has not fallen for `patience` passes. Where no pass beats
the untrained base there is nothing to measure and the run ends. OUT/training holds config.json, losses.jsonl,
result.json and adapter/. Then tier0_ask.py does its work, unchanged, with the adapter held to its two SHA-256.
"""
from __future__ import annotations

import gc
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tier0_ask as ask  # noqa: E402

SCHEMA = "output-quality-training-v1"


class Refused(SystemExit):
    pass


def need(ok, why):
    if not ok:
        raise Refused("refused: " + why)


def digest(value):
    return ask.sha(json.dumps({k: v for k, v in value.items() if k != "sha256"}, ensure_ascii=False, sort_keys=True))


WEIGHTINGS = ("per_row", "per_token")
CODE_MADE = "code"      # a row with no free words: "ANSWER: no change" on a document where nothing was planted
# A row of a training document where a Claude reviewer's suggestion, approved by the operator item by item, changed his
# answer (D-1488): tagged so, with each item's batch and time, and counted apart (tools/output_quality_review.py).
# Note: this file is pod code (rp_train.py packs it at a named commit). The D-1488 change touches only rows tagged
# APPROVED; tier0-train-2 (11665e65) and tier0-train-r2-1 (b68bdf6a) ran from code packed at their own commits.
# The tag is the operator's, declared in config/tier0_review.json (packed beside this file).
APPROVED = json.loads((Path(__file__).resolve().parents[2] / "config" / "tier0_review.json").read_text(
    encoding="utf-8"))["approved_provenance"]
APPROVED_KINDS = ("missed", "verdict", "found_withdrawn", "reason_fix", "skipped_resolved")


def pinned_writer():
    """The one open model allowed to write rows: the reason model config/output_quality_ogl.json pins (D-1463)."""
    return json.loads((Path(__file__).resolve().parents[2] / "config" / "output_quality_ogl.json").read_text(
        encoding="utf-8"))["reason"]["model_id"]


def writer_of(declared):
    """Who wrote a source's rows: a human, or exactly the pinned reason model (D-1463); never Claude's text, never another."""
    writer = (declared or {}).get("written_by", "human")
    need(writer == "human" or writer == pinned_writer(), "a declared writer that is no human and not the pinned reason model")
    return writer


def written_right(row, writer):
    """A second source's row is its declared writer's; one that says nothing needs changing may be code-made instead."""
    return row["written_by"] == writer or (row["written_by"] == CODE_MADE and row["target"].strip() == "ANSWER: no change")


def sources_of(value):
    """The declared second sources of a config or a training file: `second_sources`, a list, or one `second_source`."""
    got = value.get("second_sources")
    if got is None:
        got = [value["second_source"]] if value.get("second_source") else []
    need(isinstance(got, list) and all(isinstance(d, dict) and d.get("tag") for d in got), "a second source without its tag")
    need(len({d["tag"] for d in got}) == len(got), "a second source declared twice")
    return list(got)


def weighting(recipe):
    """The recipe's loss_weighting: absent is "per_row", the trial's; a value not in WEIGHTINGS is refused."""
    how = recipe.get("loss_weighting", "per_row")
    need(how in WEIGHTINGS, "a loss_weighting that is not one of %s" % ", ".join(WEIGHTINGS))
    return how


def weigh(data, how):
    """Each pair's weight in its group's loss and in the set-aside loss: 1, or its reply's token count."""
    for d in data:
        d["weight"] = 1 if how == "per_row" else d["reply_tokens"]
    return data


def check_file(value, prompts, dry=False):
    """The training file, held to its own SHA-256 and to the prompts that will be asked after it. A file made from a
    made-up set (`dummy`) passes in a dry run alone (output_quality_train.py dry-run), never here on the pod. The pairs
    of every declared source count together; his own post-edits may be none."""
    need(value.get("schema") == SCHEMA and value.get("sha256") == digest(value), "not the training file, or not whole")
    need(not value.get("dummy") or dry, "a made-up training file: a dry run's alone, never trained on")
    need(value["form_sha256"] == prompts["form_sha256"], "the prompts are of another form than the training pairs")
    weighting(value["recipe"])  # an unknown loss_weighting is refused before anything is trained
    held = [p for p in prompts["prompts"] if p["split"] != "training"]
    mine = {"operator", APPROVED} | ({"dummy"} if dry and value.get("dummy") else set())
    writers = {d["tag"]: writer_of(d) for d in sources_of(value)}
    need(not mine & set(writers), "a second source that calls itself the operator")
    rows = value["rows"]
    need(len({r["id"] for r in rows}) == len(rows), "a pair twice")
    for r in rows:
        need(r["id"] not in {p["id"] for p in held} and r["user"] not in {p["user"] for p in held}, "%s: a held-out document" % r["id"])
        need(r["provenance"] in mine or r["provenance"] in writers, "%s: its provenance is not declared" % r["id"])
        if r["provenance"] == APPROVED:
            approved_items(r)
        else:
            need(not {"items", "approved", "approved_fixes"} & set(r) and APPROVED not in json.dumps(r, ensure_ascii=False),
                 "%s: a row not tagged approved that carries approved items" % r["id"])
            need(r["written_by"] == "human" if r["provenance"] in mine else written_right(r, writers[r["provenance"]]),
                 "%s: not written by a human" % r["id"])
        need(r["target"].strip() and r["user"].strip(), "%s: an empty side" % r["id"])
        also = r.get("accepted", [])
        need(isinstance(also, list) and all(isinstance(x, str) and x.strip() and x != r["target"] for x in also),
             "%s: an accepted reply that is empty or the target itself" % r["id"])
    need(len(rows) >= value["min_pairs"], "fewer than %d pairs" % value["min_pairs"])
    need(any(r["held_aside"] for r in rows) and not all(r["held_aside"] for r in rows), "nothing set aside, or nothing left")
    return value


def approved_items(r):
    """A row an approved Claude suggestion changed (D-1488): each of its items carries its own provenance, his first
    pass ("operator", written by a human) or APPROVED with its batch and time; at least one is approved, the approved
    fixes are counted apart, and a fix whose target is a public source sentence was found in that source."""
    items = r.get("items")
    need(r["written_by"] == APPROVED and isinstance(items, list) and items and all(
        isinstance(x, dict) and isinstance(x.get("key"), str) and x.get("provenance") in ("operator", APPROVED) for x in items),
        "%s: an approved row without its items' provenance" % r["id"])
    mine = [x for x in items if x["provenance"] == APPROVED]
    need(mine and all(isinstance(x.get("batch"), int) and x.get("at") not in (None, "") and x.get("kind") in APPROVED_KINDS for x in mine),
         "%s: an approved row without its batch and time" % r["id"])
    need(all(x.get("written_by") == "human" for x in items if x["provenance"] == "operator"), "%s: not written by a human" % r["id"])
    need(r.get("approved_fixes") == sum(x["kind"] == "missed" for x in mine), "%s: the approved fixes not counted apart" % r["id"])
    need(all(x.get("source_match") is True and x.get("source_url") and x.get("fetched") for x in mine if x.get("target_from") == "source sentence"),
         "%s: a source sentence not found in its source" % r["id"])


def encode(tok, row, most):
    """The prompt as the model is asked it and the reply as its turn; the prompt masked, the loss on the reply alone."""
    said = [{"role": "user", "content": row["user"]}]
    prompt = list(tok.apply_chat_template(said, tokenize=True, add_generation_prompt=True))
    ids = list(tok.apply_chat_template([*said, {"role": "assistant", "content": row["target"]}], tokenize=True,
                                       add_generation_prompt=False))
    need(ids[:len(prompt)] == prompt, "%s: the reply does not begin where the prompt ends" % row["id"])
    need(ids[len(prompt):].count(tok.eos_token_id) == 1, "%s: the reply does not end on one end-of-turn token" % row["id"])
    need(len(ids) <= most, "%s: %d tokens, over %d (never cut)" % (row["id"], len(ids), most))
    labels = [-100] * len(prompt) + ids[len(prompt):]
    return {"id": row["id"], "input_ids": ids, "labels": labels, "prompt_tokens": len(prompt),
            "reply_tokens": sum(x != -100 for x in labels[1:])}


def loss_of(torch, model, datum):
    ids = torch.tensor([datum["input_ids"]], dtype=torch.long, device=model.device)
    labels = torch.tensor([datum["labels"]], dtype=torch.long, device=model.device)
    with torch.autocast("cuda" if torch.cuda.is_available() else "cpu", dtype=torch.bfloat16):
        loss = model(input_ids=ids, attention_mask=torch.ones_like(ids), labels=labels).loss
    need(bool(torch.isfinite(loss).item()), "a loss is not finite")
    return loss


def aside_loss(torch, model, data):
    model.eval()
    with torch.no_grad():
        got = [(float(loss_of(torch, model, d)), d.get("weight", 1)) for d in data]
    model.train()
    return sum(x * w for x, w in got) / sum(w for _x, w in got)


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def train(value, folder, tok, model, torch, evaluate=aside_loss, clock=time.monotonic, emit=print, encoder=None):
    """Train, keep the best pass by the documents set aside, save its adapter; returns result.json's value. `encoder`: a row's
    encoding (roles_train.py: with a system turn where a row has one); absent, encode() above, the writer run's own."""
    encoder = encoder or encode
    folder, r = Path(folder), value["recipe"]
    how = weighting(r)
    # refit_passes (roles training only, D-1622): every row is learned, none set aside, exactly that many passes, the last kept;
    # the learning-rate schedule stays the one of r["epochs"], as in the run whose best pass chose the number
    refit = r.get("refit_passes")
    need(refit is None or (isinstance(refit, int) and not isinstance(refit, bool) and 1 <= refit <= r["epochs"]), "refit_passes is not a pass count")
    folder.mkdir(parents=True)
    data = {False: [], True: []}
    for row in value["rows"]:
        data[row["held_aside"]].append(encoder(tok, row, r["max_tokens"]))
    weigh(data[False] + data[True], how)
    learn, aside = data[False], data[True]
    params = {n: p for n, p in model.named_parameters() if p.requires_grad}
    need(params, "the model has nothing to train")
    size, warm = r["gradient_accumulation"], r["warmup_updates"]
    total = -(-len(learn) // size) * r["epochs"]
    save(folder / "config.json", dict(
        recipe=r, loss_weighting=how, base=value["base"], training_file_sha256=value["sha256"], learn=[d["id"] for d in learn],
        held_aside=[d["id"] for d in aside], trainable_parameters=sum(p.numel() for p in params.values()),
        tokens={d["id"]: {"prompt": d["prompt_tokens"], "reply": len(d["input_ids"]) - d["prompt_tokens"]} for d in learn + aside}))
    opt = torch.optim.AdamW(params.values(), lr=r["learning_rate"], betas=(r["adam_beta1"], r["adam_beta2"]),
                            eps=r["adam_epsilon"], weight_decay=r["weight_decay"])
    rate = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min((s + 1) / warm, max(0.0, (total - s) / max(1, total - warm))))
    began, update, stopped, kept = clock(), 0, "every pass done", None
    if refit is not None:
        need(not aside and learn, "a refit sets nothing aside and learns every row")
    passes = [{"pass": 0, "loss": None if refit else evaluate(torch, model, aside)}]
    best = passes[0]
    model.train()
    with open(folder / "losses.jsonl", "w", encoding="utf-8", newline="\n") as log:
        for n in range(1, (refit or r["epochs"]) + 1):
            order = sorted(learn, key=lambda d: ask.sha("%s:%d:%s" % (r["seed"], n, d["id"])))
            for i in range(0, len(order), size):
                group, said = order[i:i + size], 0.0
                whole = sum(d["weight"] for d in group)
                opt.zero_grad(set_to_none=True)
                for d in group:
                    loss = loss_of(torch, model, d)
                    (loss * d["weight"] / whole).backward()
                    said += float(loss.detach()) * d["weight"] / whole
                norm = torch.nn.utils.clip_grad_norm_(list(params.values()), r["max_grad_norm"])
                opt.step()
                rate.step()
                update += 1
                log.write(json.dumps({"pass": n, "update": update, "loss": said, "grad_norm": float(norm),
                                      "rows": [d["id"] for d in group], "seconds": round(clock() - began, 1)}) + "\n")
                log.flush()
            if refit:
                passes.append({"pass": n, "loss": None})
                best, kept = passes[-1], {k: p.detach().cpu().clone() for k, p in params.items()}
                emit("pass %d of %d: every row learned (refit, nothing set aside)" % (n, refit), flush=True)
                if n < refit and clock() - began > r["max_train_seconds"]:
                    stopped = "the training time ran out"
                    break
                continue
            passes.append({"pass": n, "loss": evaluate(torch, model, aside)})
            emit("pass %d: loss on the documents set aside %.4f (untrained %.4f)" % (n, passes[-1]["loss"], passes[0]["loss"]), flush=True)
            if passes[-1]["loss"] < best["loss"]:
                best, kept = passes[-1], {k: p.detach().cpu().clone() for k, p in params.items()}
            elif n - best["pass"] >= r["patience"]:
                stopped = "the loss on the documents set aside stopped falling"
                break
            if clock() - began > r["max_train_seconds"]:
                stopped = "the training time ran out"
                break
    result = {"schema": "output-quality-training-result-v1", "training_file_sha256": value["sha256"], "loss_weighting": how, "passes": passes,
              "best_pass": best["pass"], "updates": update, "stopped": stopped, "seconds": round(clock() - began, 1),
              "adapter": None, "note": "a practice run on few pairs: a loss on so few documents is itself noisy"}
    if kept is not None:
        with torch.no_grad():
            for k, p in params.items():
                p.copy_(kept[k])
        home = folder / "adapter"
        model.save_pretrained(str(home), safe_serialization=True)
        result["adapter"] = dict(path=str(home.resolve()), weights_sha256=sha_file(home / "adapter_model.safetensors"),
                                 config_sha256=sha_file(home / "adapter_config.json"))
    save(folder / "result.json", result)
    return result


def sha_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def adapter_of(result):
    need(result["adapter"], "no pass beat the untrained base on the documents set aside: no adapter, no second measurement")
    return result["adapter"]


def trained(a, pin, reader):
    """tier0_ask.py's reader with the adapter this run trains."""
    value = check_file(json.loads(a.prompts.with_name("training.json").read_text(encoding="utf-8")), ask.read_prompts(a.prompts))
    import final_models
    import producer_train
    spec = final_models.specification("producer")
    need(value["base"] == {k: spec[k] for k in ("model_id", "revision", "base_hashes")}, "the base is not the pinned one")
    final_models.base_path("producer", spec)        # every base file against its SHA-256
    tok, model, torch = producer_train.load_model(dict(value["recipe"], model_id=spec["model_id"], revision=spec["revision"]))
    model.config.use_cache = False
    result = train(value, a.out / "training", tok, model, torch)
    del model
    gc.collect()
    torch.cuda.empty_cache()
    return dict(reader, adapter=adapter_of(result))


if __name__ == "__main__":
    sys.exit(ask.main(reader_of=trained))
