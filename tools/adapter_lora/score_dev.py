"""Scorer for the layer-role adapter's development slice (issue #347). Standard library only.

One reply per item in the B1 form: a JSON object with item_id, evidence, reason, label. Full-coverage scoring:
an abstention (the undecided label), an empty, unreadable or out-of-set answer counts wrong. Table claims
(semtab, scitab): two-class macro-F1 over supports and refutes. ContraDoc: accuracy per document. Also counted:
coverage, abstentions, unreadable, and evidence copied verbatim from the document (whitespace-normalised).

    python score_dev.py --eval eval.jsonl --replies replies.jsonl [--base base_replies.jsonl] --out score.json
"""
import argparse
import json
import re


def parse(text):
    """-> (obj or None, extra_objects). Reads the first JSON object in the reply."""
    if not isinstance(text, str):
        return None, 0
    objs = []
    dec = json.JSONDecoder()
    i = 0
    while True:
        j = text.find('{', i)
        if j < 0:
            break
        try:
            obj, end = dec.raw_decode(text, j)
        except ValueError:
            i = j + 1
            continue
        if isinstance(obj, dict):
            objs.append(obj)
        i = end
    if not objs:
        m = re.search(r'"label"\s*:\s*"([^"]+)"', text)
        return ({'label': m.group(1)} if m else None), 0
    return objs[0], len(objs) - 1


def norm(t):
    return ' '.join(str(t).split())


def judge(row, reply):
    obj, extra = parse(reply)
    label = obj.get('label') if isinstance(obj, dict) else None
    label = label.strip() if isinstance(label, str) else None
    readable = label in row['labels']
    abstain = readable and label == row['undecided']
    decided = readable and not abstain
    ev = obj.get('evidence') if isinstance(obj, dict) else None
    ev_ok = bool(isinstance(ev, str) and ev.strip() and norm(ev.strip(' "|')) in norm(row['document']))
    return dict(label=label if readable else None, readable=readable, abstain=abstain, decided=decided,
                correct=decided and label == row['gold'], evidence_verbatim=ev_ok, extra_objects=extra)


def macro_f1(pairs, classes):
    f = []
    for c in classes:
        tp = sum(1 for g, p in pairs if g == c and p == c)
        fp = sum(1 for g, p in pairs if g != c and p == c)
        fn = sum(1 for g, p in pairs if g == c and p != c)
        f.append(0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return sum(f) / len(f)


def score(rows, replies, base=None):
    by_src = {}
    out_items = []
    for r in rows:
        j = judge(r, replies.get(r['item_id']))
        j['item_id'] = r['item_id']
        j['source'] = r['source']
        j['gold'] = r['gold']
        if base is not None:
            b = judge(r, base.get(r['item_id']))
            j['base_correct'] = b['correct']
        out_items.append(j)
        by_src.setdefault(r['source'], []).append(j)
    summary = {}
    for src, js in sorted(by_src.items()):
        n = len(js)
        s = dict(n=n, coverage=round(sum(x['decided'] for x in js) / n, 4),
                 accuracy=round(sum(x['correct'] for x in js) / n, 4),
                 abstentions=sum(x['abstain'] for x in js), unreadable=sum(not x['readable'] for x in js),
                 evidence_verbatim=round(sum(x['evidence_verbatim'] for x in js) / n, 4))
        if src in ('semtab', 'scitab'):
            s['macro_f1'] = round(macro_f1([(x['gold'], x['label'] if x['decided'] else 'WRONG') for x in js],
                                           ('supports', 'refutes')), 4)
        if base is not None:
            s['overturned_right_base'] = sum(1 for x in js if x['base_correct'] and not x['correct'])
            s['fixed_wrong_base'] = sum(1 for x in js if not x['base_correct'] and x['correct'])
        summary[src] = s
    alln = len(out_items)
    summary['all'] = dict(n=alln, accuracy=round(sum(x['correct'] for x in out_items) / alln, 4),
                          coverage=round(sum(x['decided'] for x in out_items) / alln, 4),
                          abstentions=sum(x['abstain'] for x in out_items),
                          unreadable=sum(not x['readable'] for x in out_items))
    return summary, out_items


def cluster_of(row):
    m = re.search(r'# D-([0-9a-f]{12})', row['user'])
    return m.group(1) if m else row['item_id']


def bootstrap(rows, judged, metric, n=2000, seed=20261109):
    """95 percent percentile interval of `metric` over documents resampled with replacement (cluster = document)."""
    import random
    by = {}
    for r, j in zip(rows, judged):
        by.setdefault(cluster_of(r), []).append(j)
    keys = sorted(by)
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [x for _k in range(len(keys)) for x in by[keys[rng.randrange(len(keys))]]]
        vals.append(metric(pick))
    vals.sort()
    return [round(vals[int(0.025 * n)], 4), round(vals[int(0.975 * n) - 1], 4)]


def intervals(rows, items):
    """Per source: interval of accuracy, of macro-F1 (tables), and of the paired difference to base when known."""
    out = {}
    by_src = {}
    for r, j in zip(rows, items):
        by_src.setdefault(r['source'], ([], []))
        by_src[r['source']][0].append(r)
        by_src[r['source']][1].append(j)
    for src, (rs, js) in sorted(by_src.items()):
        acc = lambda p: sum(x['correct'] for x in p) / max(len(p), 1)
        e = dict(accuracy_ci95=bootstrap(rs, js, acc))
        if src in ('semtab', 'scitab'):
            e['macro_f1_ci95'] = bootstrap(rs, js, lambda p: macro_f1(
                [(x['gold'], x['label'] if x['decided'] else 'WRONG') for x in p], ('supports', 'refutes')))
        if js and 'base_correct' in js[0]:
            e['accuracy_minus_base_ci95'] = bootstrap(rs, js, lambda p: (sum(x['correct'] for x in p)
                                                                         - sum(x['base_correct'] for x in p)) / max(len(p), 1))
        out[src] = e
    return out


def load_rows(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def load_replies(path):
    return {r['item_id']: r['reply'] for r in load_rows(path)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--eval', required=True)
    ap.add_argument('--replies', required=True)
    ap.add_argument('--base')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    summary, items = score(load_rows(a.eval), load_replies(a.replies), load_replies(a.base) if a.base else None)
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(dict(summary=summary, items=items), f, indent=1, sort_keys=True)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main()
