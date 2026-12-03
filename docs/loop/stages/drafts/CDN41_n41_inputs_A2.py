import hashlib
import json
import shutil
import sys
from pathlib import Path

wt, work, set14, staged, selected, bmap, keys_file, tiers_file = (Path(a) for a in sys.argv[1:9])
sys.path[:0] = [str(wt / "tools"), str(wt / "scripts"), str(wt / "benchmark" / "baselines"),
                str(wt / "benchmark" / "adapters")]
import beta_read
import gate_score
import judge_read
import miss_diagnosis

B1_FORM = "06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31"
sel = json.loads(selected.read_text(encoding="utf-8"))
ids = json.loads(bmap.read_text(encoding="utf-8"))
listed = gate_score.set_items(str(set14), "contradoc")[1]
if not (len(listed) == 14 and sorted(sel) == sorted(ids)
        and sorted(v["item_id"] for v in ids.values()) == sorted(listed)
        and all(listed[v["item_id"]] == v["document_id"] for v in ids.values())):
    sys.exit("STOP: the set file, the bundle map and the 14 bundles disagree")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(name, value):
    with open(work / name, "x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=1, sort_keys=True)


runs_root, unpack, texts = work / "B3_RUN_DIRS", work / "b3_unpack", work / "doc_text_n41"
texts.mkdir()
b3_runs, b1_pass, left_out = {}, [], 0
for b in sorted(sel):
    doc = ids[b]["document_id"]
    (runs_root / doc).mkdir(parents=True)
    if sel[b]["B3"]:
        b3 = Path(sel[b]["B3"]) / "results" / "evidence" / b / "B3"
        if (b3 / "run").is_dir():
            b3 = b3 / "run"
        got = miss_diagnosis.resolve_run(str(b3), str(unpack / b))
        if got["run_dir"]:
            shutil.copytree(got["run_dir"], runs_root / doc, dirs_exist_ok=True)
            b3_runs[doc] = str(runs_root / doc)
    if sel[b]["B1"]:
        run = Path(sel[b]["B1"]) / "results" / "evidence" / b / "B1" / "b1" / "groups"
        prompts = staged / b / "b1" / "replay_prompts.json"
        meas = run / "replay_measurement.json"
        value = json.loads(meas.read_text(encoding="utf-8")) if meas.is_file() else {}
        if value.get("complete") is True and value.get("prompts_sha256") == sha(prompts):
            b1_pass.append([str(prompts), str(run)])
        else:
            left_out += 1
    context = sorted((staged / b / "workload" / "context").glob("*.md"))
    if len(context) != 1:
        sys.exit("STOP: a staged bundle does not hold exactly one context file")
    shutil.copyfile(context[0], texts / (doc + ".md"))
wanted = sum(1 for b in sel if sel[b]["B3"])
if len(b3_runs) != wanted:
    sys.exit("STOP: B3 runs resolved %d of %d selected" % (len(b3_runs), wanted))
keys = json.loads(keys_file.read_text(encoding="utf-8"))
write("B3_RUNS_N41.json", b3_runs)
write("PLAN_N41.json", {"sets": [{"reading": "np_cd_n41_14", "set_file": str(set14), "keys": keys,
                                  "b3_runs": str(work / "B3_RUNS_N41.json"), "b1_pass": b1_pass,
                                  "doc_text_dir": str(texts)}]})
scratch = work / "gold_scratch"
scratch.mkdir()
kmap = beta_read._keys_of(listed, beta_read.keys_by_document(keys))
scored = judge_read.label_rows([{"document_id": listed[i], "item_id": i, "label": None} for i in sorted(listed)],
                               kmap, str(scratch), set(), "budgeted_gold")
spec = gate_score._adapter("contradoc").SPEC
tiers = json.loads(tiers_file.read_text(encoding="utf-8"))
gold = {}
for r in scored:
    if r["item_id"] in gold:
        sys.exit("STOP: a set item got two gold labels")
    gold[r["item_id"]] = {"gold": spec.label(r["gold"]), "tier": int(tiers[r["item_id"]])}
if sorted(gold) != sorted(listed):
    sys.exit("STOP: a set item got no gold label")
write("GOLD_N41.json", gold)
write("CLASSES_N41.json", {listed[i]: g["gold"] for i, g in gold.items()})
write("NOT_SURE_FORMS.json", {"B3": {"present": False, "option_sha256": None},
                              "B1": {"present": True, "option_sha256": B1_FORM},
                              "cloud": {"present": True, "option_sha256": B1_FORM}})
per_class = {}
for g in gold.values():
    per_class[g["gold"]] = per_class.get(g["gold"], 0) + 1
print("documents 14; B3 runs %d; B1 passes %d, left out %d; class counts %s"
      % (len(b3_runs), len(b1_pass), left_out, sorted(per_class.values(), reverse=True)))
