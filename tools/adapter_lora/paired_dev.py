"""Paired scorer of the adapter step 1 measurement (ADAPTER_IN_SHIMMER_PREREG_20261202 section 5): arm (a) plain
Shimmer against arm (L) Shimmer+LoRA on the same statements. Standard library only. Prints counts and figures
only; never a label, a reply or a text.

    py -3.12 -X utf8 tools/adapter_lora/paired_dev.py --arm-a A_SCORE.json --arm-l L_SCORE.json
        (--articles MAP.json | --articles-from-eval eval.jsonl) [--eval eval.jsonl]
        [--seed 20261202] [--resamples 10000] --out PAIRED.json

Each arm file holds score_dev's judged rows (item_id, gold, label, decided): the score file headline_rows.py
--score-out or b3_read.py --out writes (a JSON object with "items"), or a JSONL of such rows. The two arms must
cover exactly the same statement ids with the same gold, else the scorer refuses (exit 2). Full coverage: a row
is correct only when decided and its label equals gold, so an abstention, an empty, unreadable or failed answer
counts wrong. Macro-F1 is score_dev.macro_f1 over supports and refutes, an undecided row predicted as WRONG.

Article of a statement: --articles is a JSON object mapping a statement id or a table id (score_dev.cluster_of of
its eval row, needs --eval) to an article id; --articles-from-eval takes field `unit` of eval.jsonl.

Paired difference (L) minus (a), accuracy and macro-F1: cluster bootstrap over articles, each draw the same
resampled articles for both arms, 95 percent percentile interval (score_dev's percentile convention).
"""
import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_dev  # noqa: E402

CLASSES = ('supports', 'refutes')


class Refused(Exception):
    pass


def load_arm(path):
    text = Path(path).read_text(encoding='utf-8')
    try:
        obj = json.loads(text)
    except ValueError:
        obj = None
    rows = obj['items'] if isinstance(obj, dict) and 'items' in obj else score_dev.load_rows(path)
    by = {}
    for r in rows:
        if r['item_id'] in by:
            raise Refused('duplicate statement id in %s' % path)
        by[r['item_id']] = r
    return by


def same_ids(a, l):
    """Refuses unless both arms hold exactly the same statement ids with the same gold."""
    only_a, only_l = set(a) - set(l), set(l) - set(a)
    if only_a or only_l:
        raise Refused('the arms differ: %d ids only in (a), %d only in (L)' % (len(only_a), len(only_l)))
    if any(a[i]['gold'] != l[i]['gold'] for i in a):
        raise Refused('the arms differ in gold on %d ids' % sum(a[i]['gold'] != l[i]['gold'] for i in a))


def article_map(ids, articles=None, eval_rows=None, from_eval=None):
    if from_eval is not None:
        unit = {r['item_id']: r['unit'] for r in from_eval}
        out = {i: unit.get(i) for i in ids}
    else:
        table = {r['item_id']: score_dev.cluster_of(r) for r in (eval_rows or [])}
        out = {i: articles.get(i, articles.get(table.get(i))) for i in ids}
    missing = [i for i in ids if out[i] is None]
    if missing:
        raise Refused('%d statements have no article' % len(missing))
    return out


def outcome(r):
    decided = bool(r.get('decided'))
    label = r.get('label') if decided else None
    return dict(gold=r['gold'], decided=decided, correct=decided and label == r['gold'],
                pred=label if decided else 'WRONG')


def measures(rows):
    n = max(len(rows), 1)
    return dict(accuracy=sum(x['correct'] for x in rows) / n,
                macro_f1=score_dev.macro_f1([(x['gold'], x['pred']) for x in rows], CLASSES),
                coverage=sum(x['decided'] for x in rows) / n)


def draw(keys, rng):
    return [keys[rng.randrange(len(keys))] for _ in range(len(keys))]


def l_pick(pick, keys, rng):
    """The (L) arm's resample: the very articles drawn for (a) (paired)."""
    return pick


def pct(vals):
    vals = sorted(vals)
    n = len(vals)
    return [round(vals[int(0.025 * n)], 4), round(vals[int(0.975 * n) - 1], 4)]


def paired(a, l, art, seed=20261202, resamples=10000):
    same_ids(a, l)
    ids = sorted(a)
    oa = {i: outcome(a[i]) for i in ids}
    ol = {i: outcome(l[i]) for i in ids}
    by_art = {}
    for i in ids:
        by_art.setdefault(art[i], []).append(i)
    keys = sorted(by_art)
    ma = measures([oa[i] for i in ids])
    ml = measures([ol[i] for i in ids])
    rng = random.Random(seed)
    d_acc, d_f1 = [], []
    for _ in range(resamples):
        pick = draw(keys, rng)
        pick_l = l_pick(pick, keys, rng)
        sa = measures([oa[i] for k in pick for i in by_art[k]])
        sl = measures([ol[i] for k in pick_l for i in by_art[k]])
        d_acc.append(sl['accuracy'] - sa['accuracy'])
        d_f1.append(sl['macro_f1'] - sa['macro_f1'])
    r4 = lambda m: {k: round(v, 4) for k, v in m.items()}
    return dict(statements=len(ids), articles=len(keys),
                arm_a=dict(r4(ma), correct=sum(oa[i]['correct'] for i in ids)),
                arm_l=dict(r4(ml), correct=sum(ol[i]['correct'] for i in ids)),
                difference_l_minus_a=dict(
                    accuracy=round(ml['accuracy'] - ma['accuracy'], 4), accuracy_ci95=pct(d_acc),
                    macro_f1=round(ml['macro_f1'] - ma['macro_f1'], 4), macro_f1_ci95=pct(d_f1)),
                bootstrap=dict(cluster='article', paired=True, resamples=resamples, seed=seed,
                               interval='95 percent percentile'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arm-a', required=True)
    ap.add_argument('--arm-l', required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--articles')
    g.add_argument('--articles-from-eval')
    ap.add_argument('--eval')
    ap.add_argument('--seed', type=int, default=20261202)
    ap.add_argument('--resamples', type=int, default=10000)
    ap.add_argument('--out', required=True)
    x = ap.parse_args()
    if Path(x.out).exists():
        sys.exit('refused: %s exists' % x.out)
    try:
        a, l = load_arm(x.arm_a), load_arm(x.arm_l)
        same_ids(a, l)
        if x.articles_from_eval:
            art = article_map(a, from_eval=score_dev.load_rows(x.articles_from_eval))
        else:
            art = article_map(a, articles=json.loads(Path(x.articles).read_text(encoding='utf-8')),
                              eval_rows=score_dev.load_rows(x.eval) if x.eval else None)
        res = paired(a, l, art, seed=x.seed, resamples=x.resamples)
    except Refused as e:
        print('refused: %s' % e)
        sys.exit(2)
    Path(x.out).write_text(json.dumps(res, indent=1, sort_keys=True), encoding='utf-8')
    d = res['difference_l_minus_a']
    print('statements %d, articles %d' % (res['statements'], res['articles']))
    for name in ('arm_a', 'arm_l'):
        m = res[name]
        print('%s: accuracy %.4f (%d of %d), macro-F1 %.4f, coverage %.4f'
              % (name, m['accuracy'], m['correct'], res['statements'], m['macro_f1'], m['coverage']))
    print('L minus a: accuracy %+.4f %s, macro-F1 %+.4f %s (paired article bootstrap, %d draws, seed %d)'
          % (d['accuracy'], d['accuracy_ci95'], d['macro_f1'], d['macro_f1_ci95'], x.resamples, x.seed))


if __name__ == '__main__':
    main()
