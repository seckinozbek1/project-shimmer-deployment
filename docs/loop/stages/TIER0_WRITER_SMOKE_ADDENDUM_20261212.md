# Tier 0 addendum, 12 December 2026 (written before the paid runs it governs)

Binds to: docs/loop/stages/TIER0_PREREG_20261212.md. Decisions: D-1553 (smoke allowance), D-1555 (comparison rule). Operator source: Seckin, 12 December 2026 20:30, G-20261212-2033 items 1 and 3; G-20261212-2031.

## 1. Writer smoke allowance (rule 32, writer measurements only)

- A smoke run of the Tier 0 writer (reply form `tier0`) passes with unreadable replies up to 1 in 10 (floor of replies times 1 over 10). In scoring, an unreadable reply counts as wrong: not right, fault not fixed, clean document not left alone.
- Empty, cut, missing-field, refused and incomplete replies stay at zero. Every other reply form (meaning, rules, reason, json) stays at zero for every category.
- Held in code by `smoke_limits_by_form` in config/runpod_limits.json, read by tools/runpod/rp_smoke.py. No paid writer run starts on this allowance before that code is merged after a separate check.

## 2. Development comparison, rules against training (D-1537)

- Set: development set v2, 143 documents; choose half 72, report half 71. Decisions are read on the report half only. The locked test set is not touched.
- Arms, all on the same card type as tier0-form3-1 (A40), greedy:
  - `op8`: form 3 plus the 8 frozen operator rules (642e42c7). Replies already exist (tier0-prune-1).
  - `op10`: form 3 plus the 10 frozen operator rules (6c8dc83f).
  - `trained`: the best existing trained writer adapter from the development probe (D-1505), form 3.
  - Baseline: form 3 (tier0-dev-v2-form4-1, @form3).
- Primary measure: `right` on the report half, paired against the form 3 baseline, exact two-sided sign test.
- Winner: the arm with the highest report-half `right`. A tie in `right` is broken by `left_alone`, then by the lower severity score per document (tools/tier0_severity.py). An arm whose report-half `right` is below the form 3 baseline cannot win.
- A meaning-check filter is applied only if an aligned checker (G-20261212-2031) has first shown agreement with Seckin's test-side labels at or above the threshold written in its own record before it is measured; otherwise the comparison runs without any filter.
- The winner goes once to the locked test set. Its thresholds are written in a further dated addendum before that run.
- This is a small development set: differences of a few documents are not significant, and are reported as such.

## 3. Second addendum, 2026-12-12 20:53 +03:00 (D-1558), before any comparison run

- Source: G-20261212-2105 (Seckin 20:32 and 21:03), D-1557. The `op10` arm is withdrawn before it ran (its smoke only); the `principles` arm takes its place: form 3 plus the writer-role principles of config/tier0_principles.json (SHA-256 recorded in the prompts meta), rendered by tools/tier0_principles.py, ids `<doc>@principles`.
- Arms now: `op8` (existing replies), `principles`, `trained`; baseline form 3. Every rule of section 2 stands unchanged (report half decides, primary right paired against form 3, ties by left_alone then severity, below form 3 cannot win).
- The principles were drawn from documents t01 to t20 and l01 to l20. Those 40 documents can therefore not serve as the locked test of the winner; the locked run uses only documents that informed no principle, named with their thresholds in the further addendum before that run.
- Role steering (checker, judge, jury on and off) is measured on development documents only, against Seckin's labels where they exist; no role result enters the writer comparison unless its own pre-written agreement threshold is met (D-1552).
