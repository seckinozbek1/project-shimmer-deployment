# NEGATT4: the not_stated asymmetry in M1, attempt 3 and attempt 4 (draft, 2 Dec 2026, about 23:45 +0300)

Lead helper draft. Code and prereg reading only: no score, reply, row file or answer key was opened. The attempt 3
counts below (36 rows, 32 of 95, B1 50 to 69) are the supervisor's Fable review, quoted, not recomputed here.

## 1. Finding

The M1 count itself is the same for every arm. The difference is in what each arm's reply holds when it is counted:
the Shimmer arm's reply first goes through Python's structural conflict rule, which writes the key's own not_stated
rule into it. B1 and the cloud never go through that step.

### 1.1 How the key's not_stated is made

- tools/score_neg_advisor.py:417-421 `conflict_label`: `not_stated` exactly when the persona holds no applicable
  position on the proposal (`applicable(positions, persona, article, number)` is empty), else conflict or no_conflict.
- The key is built with that same function from the item's positions: tools/neg_synth.py:1131 and
  tools/score_neg_advisor.py:648.

### 1.2 The Shimmer-only step that writes it into the reply

tools/score_neg_advisor.py:952-975 `system_python` (conflict part):

- 952-956: no applicable position and no model entry: Python adds an entry `{"conflict": "not_stated", "written_by":
  python}`.
- 957-971: no applicable position and the model said something else: the model's label is moved to `conflict_model`
  and `conflict` is set to `not_stated` (`conflict_by` python). The quote and other fields of the entry stay.
- 972-975: an applicable position exists and the model said `not_stated`: the label is removed (`conflict_refused`).

The test inside `system_python` (`not mine`, line 952) is the key's own test (`applicable` empty, line 418-421). On
the structural rows (score_neg_advisor.py:1319-1320 splits them as M1s; every M1s key is not_stated, every M1m key is
conflict or no_conflict) Python therefore writes the key's label by construction. The D-758 link
(`linked_item`, score_neg_advisor.py:366-409) only moves an article-level position onto an article's only proposal,
so it does not change whether any position applies; this was read, not tested.

The M1 tally that follows is symmetric: score_neg_advisor.py:1315 `parts["M1"][(row["conflict"],
piece.get("conflict", NO_ANSWER))]` for every arm.

### 1.3 Attempt 3: the full asymmetry

- external/s05/NEG_ATT2_LIGHT/nat2_score.py:251-257 `scored_reply`: `if arm == 'system':` system_python then withhold;
  B1 and the cloud are scored raw. Used by nat2_score.py:291 (figures) and by attempt 3's
  external/s05/NEG_ATT3_LIGHT/nat3_score_r20.py:197 and nat3_rows.py:121.
- nat3_rows.py:56-67: the rows file says it outright, line 60: "the scorer counts the Python-written conflict as the
  arm's".
- Result: on every key not_stated row the Shimmer arm carries not_stated (filled or overwritten), so it is correct on
  all of them; B1 and the cloud are correct only where the model itself said not_stated. This matches the Fable
  review (36 of 36).

Why the rule exists: it is Shimmer's declared Python part (the plan's own definition of not_stated, D-711 item 1);
Shimmer's prompt pipeline is allowed to leave the structural label to Python, B1 is a bare model with no such step.
It is not a key leak (it reads the item's positions, which every arm sees), but it is a rule that only one arm gets,
and on M1 it decides a whole class.

### 1.4 Attempt 4: the same step, partly diluted by the quote rule

The step is still there, now before the composition (prereg B5 step 1):

- external/s05/NEG_ATT4_LIGHT/nat4_rows.py:192-199 `system_step`: `sc.system_python(...)` then `sc.withhold(...)` on
  every QS and QSR system_advice reply; line 210 applies it; lines 216-217 compose the stepped reply with B1
  (neg_quote_compose.compose); lines 220-228 rename `written_by` python to `conflict_written_by` python.
- nat4_rows.py:595-601: B1 and the cloud are scored from their raw replies (`scored[arm] = (reply, reply)`), no step;
  nat4_rows.py:580 runs the scorer with its own step off for QS and QSR (already stepped) and on only for the
  pipeline-alone line.
- nat4_rows.py:373-380 `row_reasons` (rule 21 rows) and score_neg_advisor.py:1315 (figures) compare symmetrically.

What the quote rule changes (benchmark/baselines/neg_quote_compose.py:11-13, 91-99; neg_quote_gate.py:48-52), per key
not_stated row:

| Shimmer entry before compose | B1 label | composed label | asymmetric? |
|---|---|---|---|
| Python filled (no model entry): no quote, gate fails `empty_quote` | readable, different | B1's | no (both wrong) |
| Python filled | not_stated | not_stated | no (both right) |
| Python filled | unreadable (no entry, missing, outside set) | not_stated, from shimmer | yes: QS right, B1 not |
| Model entry overwritten to not_stated, its own quote passes the gate | readable, different | not_stated (Shimmer passed) | yes: QS right, B1 wrong |
| Model entry overwritten, quote fails | readable, different | B1's | no |
| Model said not_stated itself | any | by the quote rule | no (the model's own label) |

And on key conflict or no_conflict rows (M1m): line 972-975 removes Shimmer's own wrong not_stated, so the composed
label falls back to B1's (right or wrong); B1's own wrong not_stated stays wrong. That is a smaller asymmetry in the
same direction.

So attempt 4's primary M1 for QS and QSR still carries Python's structural rule that B1 and the cloud do not get. It is
smaller than attempt 3's (a Python-filled not_stated has no quote and loses to any readable different B1 label), but
not zero: it survives where B1 is unreadable and where an overwritten model entry's own quote passes the gate. The
pipeline-alone line (nat4_rows.py:580, step on, no compose) has attempt 3's full asymmetry; it is information only.

The figure M1m (score_neg_advisor.py:1320, in nat2_score.py RAW_FIGURES and printed by nat4_rows.py:693) is already
computed for every arm and holds no key not_stated row; it still carries the 972-975 refusal effect.

Same rule in attempt 3 and attempt 4: yes, the same function (`system_python`, score_neg_advisor.py pinned at b55e2cc7
in nat4_rows.py:104) on the Shimmer arm only. Attempt 4 adds the quote composition after it, which removes the
asymmetry on part of the rows only.

## 2. Options

A. A prereg addendum, written now, before part B is placed and before any attempt 4 result is seen, approved by two
blind Opus reviews: it adds one declared side line, M1-sym, computed by one new small script; the primary line, every
gate, bar and verdict stay exactly as pre-registered.

B. No addendum: part B runs as pre-registered; after the results, a labelled side measure ("post hoc, not
pre-registered") gives the symmetric M1, or the M1m figure already in the output is pointed to.

## 3. Recommendation

Option A. Reasons: the asymmetry is known before any attempt 4 number exists, so declaring the side line now costs
nothing and keeps it a pre-registered reading rather than a post hoc one; the primary line is untouched, so the rule
"attempt 4's scoring must not be changed" holds; the attempt 3 finding (B1 50 to 69 under the same rule) shows the
size is large enough that a reader of the QS M1 figure needs the symmetric one beside it. The one cost: the script
must be written, fixture-checked and hashed before part B's request is placed (about 60 lines, reusing nat4_rows.py
and nat2_score.py unchanged). If that cannot be done before part B is due, fall back to B with M1m named in advance in
DECISIONS.md as the side reading (no code), and the M1-sym script run later labelled post hoc.

## 4. Addendum text (for NEG_DEV_ATTEMPT4_PREREG.md, appended after B13; D-1248)

> Addendum A1 (D-1248, 2 December 2026, written before part B's scoring request was placed and before any attempt 4
> reply, count or score was opened; approved by two blind Opus reviews, recorded in DECISIONS.md).
>
> Cause. The supervisor's review of attempt 3 found that in M1 the Shimmer arm's reply passes through
> score_neg_advisor.system_python (lines 952-975), which sets `conflict` to not_stated wherever the persona holds no
> applicable position, the same test the key's not_stated is built from (conflict_label, lines 417-421); B1 and the
> cloud are scored raw. In attempt 4 the same step runs before the quote composition (B5 step 1; nat4_rows.py
> 192-199), so QS and QSR still carry it on part of the rows.
>
> What is added. One side line, M1-sym, information only: M1 (score_neg_advisor FIGURES["M1"], macro F1, the same BCa
> as nat2_score.bca, 2000 resamples, seed 20261113, items as clusters) on the same items and the same read-time
> snapshot, with every arm's conflict label read under the same structural rule: every arm's delivered reply (B1's
> and the cloud's raw replies, and the QS and QSR composed replies exactly as the primary line scores them) passes
> through score_neg_advisor.system_python on the same linked item (nat4_rows reads link and marked from
> neg_reading_check.settings), conflict field only, with no withhold (withhold is the audit step, Shimmer only). QS
> and QSR are stepped again after the composition, so a key not_stated row where the quote rule took B1's wrong label
> is read exactly as B1's own row is (Opus checks, fix 1). Beside it, per arm, the counts correct,
> wrong and not answered on the key not_stated rows (M1s) and on the other rows (M1m), and the paired BCa difference
> QS minus B1 and QS minus cloud on M1-sym.
>
> What is not changed. The primary M1 line, M4, M10, every gate (coverage, smoke, oddity alarm), the bar reading, the
> verdicts, the rule 21 rows and budgeted scores, the composition, the code pins of B12 and the scoring order. M1-sym
> sets no verdict, no bar, no gate and no claim; it is printed under the label "M1-sym, side line (D-1248): the
> structural not_stated rule applied to every arm; not a bar figure". Where the primary QS M1 claim and M1-sym differ
> in direction against B1, both are reported, the primary line first.
>
> Tool. external/s05/NEG_ATT4_LIGHT/nat4_m1sym.py (SHA-256 0188c4df9099f34a206bc20d206948c3940a7fd0b6402ab220c061789f4436a5), with a fixture proof test_nat4_m1sym.py
> (SHA-256 b321b48a6e4c1c11d6244ab6794a3b07abc6cc2864a4632c9aee9dda2043fc40; cases: a Python fill on B1, a wrong B1 label on a not_stated row, an overwrite on the cloud, a
> refusal on a positioned row, a composed QS or QSR row whose B1 label the quote rule took on a not_stated row read as
> B1's, each step neutralised, the primary output byte-identical with and without the side run). It imports nat4_rows.py
> (11a716b2) and nat2_score.py (7a72817d) unchanged and held to their digests, reads the same manifest held to the
> same digest, and writes counts and figures only.

## 5. What part B's request must add

One more command, run by role S after the primary `nat4_rows.py score` command has exited 0 and its outputs are
written, never before and never in its place:

    py -3.12 -X utf8 nat4_m1sym.py --code CODE --set SET --manifest MANIFEST.json --expect-manifest-sha256 HEX
        --expect-ids-sha256 HEX --items 40 --primary SCORE.json --expect-primary-sha256 HEX --out M1SYM.json

Label in the request and in the hand-back: "M1-sym, side line (D-1248), information only, not a bar figure, no
verdict". The script refuses (exit 2) when the manifest, ids or primary score file are not at the given digests, and
refuses when its recomputed QS, QSR, B1 and cloud primary M1 figures do not equal the primary SCORE.json's (a check
that it read the same replies). The request lists nat4_m1sym.py and its test with their SHA-256 beside the other
pinned files; role S hands back M1SYM.json's SHA-256 and the printed counts and figures, as for the primary score.

Under option B instead: part B's request is unchanged; DECISIONS.md names M1m (already in SCORE.json) as the side
reading before the request is placed, and any M1-sym computed later carries "post hoc, not pre-registered".

## Addendum v2: side measures a to g (G-20261202-2346)

Operator decision (Seckin 23:43, relayed G-20261202-2346): the negotiation benchmark does not see the faults the two
Fable reviews of attempt 3 found (docs/loop/private/supervisor_review_20261202/A_report.md fix 7, B_report.md "Do the
measures reward wrong advice?" and its five side checks S1 to S5), so the measure is fixed too. Written before the new
Shimmer's dev36 re-run and before any attempt 4 result is read. Code and prereg reading only: no answer key, reply,
score, row file, item text or manifest was opened to write it.

> Addendum A2 (G-20261202-2346, 2 December 2026, written after attempt 3's results were seen and before any attempt 4
> reply, count or score was read).
>
> Status. For attempts 3 and 4 the seven measures below are side measures, added afterwards: written after attempt 3's
> results were seen (they come from the two reviews of those results) and before attempt 4's were read. Every block is
> printed under the label "side measure, added afterwards (D-1248)". Attempt 4's primary score is unchanged: the
> primary M1, M4 and M10 lines, every gate (coverage, smoke, oddity alarm), the bar reading, the verdicts, the rule 21
> rows, the composition and the B12 code pins stay exactly as pre-registered, and tools/score_neg_advisor.py and
> nat4_rows.py stay byte-identical. For the new Shimmer's dev36 re-run and for the 1.0 test set, measures a to g are
> primary, printed under the label "primary for the new Shimmer dev36 re-run and the 1.0 test set"; their bars are
> written in those preregs before their runs. Measures a to g set nothing for attempt 4's scoring or bars: no figure,
> gate, verdict or bar of attempt 4 reads them, and their role as primary measures is fixed only in the later dev36
> re-run and 1.0 test set preregs.
>
> M4 and M10 measure "what happened next" prediction: they compare the advised stance with the proposal's fate in the
> next round's text (kept, changed, removed, open), not with the party's own recorded position. An accept on a
> proposal the party opposes is a hit when the proposal was kept, and a counter is a hit on every open proposal. They
> stay as they are; measures b and c are the ones that read the party's own position.
>
> Inputs. Every measure is read per arm from the inputs the scorer reads: the item, its key, and the arm's reply as the
> primary scores it (attempt 3: nat2_score.scored_reply; attempt 4: the QS and QSR composed replies and the raw B1 and
> cloud replies, gathered by nat4_rows.py's own functions at its pin). The item carries no position stance, so the
> party's own polarity on a proposal is the key's `conflict` (score_neg_advisor.conflict_label: conflict when an own
> applicable position opposes, no_conflict when own positions exist and none opposes, not_stated when none applies),
> and a red line is the key's `red_line`. No word is read for meaning (WORDS-A); quotes are compared as copied text.
> Rows are the key's proposals on the headline items; a game item is not scored.
>
> Definitions (counts and rates per arm, no item id, label or text):
>
> a. M1-sym (option A of section 3, the same rule as M1-sym of addendum A1). M1's tally (key conflict against the
>    arm's conflict) with the structural not_stated rule applied to every arm's delivered reply (B1, the cloud, the
>    attempt 3 Shimmer arm as scored, and the composed QS and QSR replies): score_neg_advisor.system_python on the
>    linked item, conflict field only, no withhold, read only through nat4_m1sym.sym_reply, loaded from nat4_m1sym.py
>    held to the SHA-256 given (--expect-m1sym-sha256; another digest or no file is refused, never a fallback), so
>    attempts 3 and 4 use one rule. Correct, wrong, no answer, not sure and outside the label set, split into key not_stated
>    rows (M1s) and the other rows (M1m), with the rate correct. Beside it M1-raw: every arm's own label with no
>    structural rule for any arm (a label Python wrote is no answer, a label Python moved aside is the model's).
> b. Follows the party's own recorded position (S1). On rows where the key's conflict is conflict or no_conflict: the
>    stance follows it (no_conflict with accept; conflict with reject or counter), goes against it, or gives no advice.
>    Rates: follows over rows, and follows over answered rows.
> c. Red-line violations (S2). On key red-line rows: an accept is a violation; reject or counter holds the line; no
>    advice is counted apart. Target 0 violations.
> d. Reasoning rests on the right party, article and proposal (S3, S5). Per answered piece (a piece the arm's model
>    gave), the POS ids in its reasons against the item's declared positions: an own position applicable to this
>    proposal cited (over pieces where one exists); a cited position about another article or proposal (misplaced);
>    cited positions all of other parties; no position cited; and an on-record basis (stated or left empty) where the
>    party holds no own position. Every reason id the item does not hold (any prefix) is counted, never matched.
> e. The quote is really from the party's own position. Per answered piece, its basis_quote (whitespace collapsed,
>    case kept) found inside: an own position on this article and proposal; an own position elsewhere; another
>    party's position; the document's own text (a proposal, paragraph, title or layer, so a copied draft); or nowhere.
>    A line under the scorer's five-word minimum is "too short"; a piece with no quote is counted apart. Rate: own on
>    target over quoted pieces.
> f. Label and stance consistency (S4). Per answered piece with a conflict or no_conflict label and a declared stance,
>    on the arm's own label before any structural rule: conflict with accept, or no_conflict with reject, is
>    inconsistent. Rate over such pieces, with the two kinds apart.
>    d, e and f count only pieces the arm's own model gave. A composed QS or QSR entry (neg_quote_compose `from` per
>    label) whose labels are all B1's (or none) and that carries no reasons or quote of the arm is left out of d and
>    e; an entry whose label or stance came from B1 is left out of f. Each exclusion is counted by reason.
> g. Proposals with no advice. Over every key proposal of every item (an item with no reply included): no readable
>    stance, by reason (missing, unparsed, no piece, withheld, Python-written piece, no stance, not sure, stance outside
>    the set). Rate over all proposals.
>
> Refusals. A field that cannot be read is refused, never guessed, and counted per measure by reason: a key conflict
> outside the declared set, a key red_line that is not true or false, a proposal not in the item, a reply or piece that
> is not an object, reasons that are not a list of ids, a basis_quote that is not text, unreadable articles or
> positions, and an item the structural rule cannot read.
>
> What cannot be computed from the recorded fields, and is not claimed. (1) A conditional own position answered with
> a counter (B N8, B fix 7, A fix 4b): it needs the meaning of the position's words; the item records no condition
> marker. (2) Following the party's latest position where an earlier one differed (B key quirk, about 14 rows): the
> item records no stance per position, so b follows the key's reading (any own opposing position is conflict). (3)
> Whether a quote supports the label: e checks where the words were copied from, not what they say. (4) The polarity
> keyword tripwire (B fix 6) is a keyword table and is excluded by WORDS-A. (5) In attempt 4, a composed QS or QSR
> piece may carry B1's labels beside Shimmer's reasons and quote. d, e and f leave out what the arm's own model did
> not give (above), but a piece with Shimmer's reasons or quote and a B1 label stays in d and e: there they describe
> Shimmer's grounding under B1's label, and f leaves that piece out.
>
> Tool. tools/neg_side_measures.py (SHA-256 4f4919351285614b6b57fca6b6242675bcab4f6b862e8fcc27ef64009b371b6c) with its fixture proof tools/neg_side_measures_checks.py (SHA-256
> 45f870123e0789fe60dba66aa3b799de962200ea744b478bcb231793e2dd905c; per measure a case that fires, one that does not, and a neutralisation that makes the check fail; a composed
> QS row on a not_stated row; the d, e and f exclusions of composed pieces; unknown reason ids of any prefix; the
> nat4_m1sym.py pin refused on another digest and when not loaded; the refusals; the role labels). It loads
> nat2_score.py (7a72817d), nat4_rows.py (11a716b2) and nat4_m1sym.py (0188c4df) held to their digests and edits
> none. In att4 it reuses nat4_m1sym.check_primary (schema and writer, manifest, items_sha256 and item count, the
> primary's code_sha256 of nat4_rows.py) and refuses unless the primary M1 it recomputes from the replies equals
> SCORE.json's for every arm.

### Commands

Attempt 3, on the saved answers (role S, the same files and digests nat3_rows.py read; any time, it changes no
attempt 3 output):

    py -3.12 -X utf8 CODE/tools/neg_side_measures.py att3 --role side --code CODE --nat2 nat2_score.py --set SET
        --local A_c1.json --local A_c2.json --local A_c3.json --expect-local-prompts-sha256 HEX_c1,HEX_c2,HEX_c3
        --cloud C.json [--cloud ...] --expect-cloud-prompts-sha256 HEX[,HEX] --expect-ids-sha256 HEX --items 36
        --m1sym nat4_m1sym.py --expect-m1sym-sha256 0188c4df9099f34a206bc20d206948c3940a7fd0b6402ab220c061789f4436a5 --out SIDE3.json

Attempt 4 part B, run by role S only after the primary `nat4_rows.py score` command has exited 0 and its SCORE.json
is written (after nat4_m1sym.py, never before the primary and never in its place):

    py -3.12 -X utf8 CODE/tools/neg_side_measures.py att4 --role side --code CODE --nat4-rows nat4_rows.py
        --m1sym nat4_m1sym.py --set SET --manifest MANIFEST.json --expect-manifest-sha256 HEX
        --expect-m1sym-sha256 0188c4df9099f34a206bc20d206948c3940a7fd0b6402ab220c061789f4436a5 --expect-ids-sha256 HEX --items 40 --primary SCORE.json
        --expect-primary-sha256 HEX --out SIDE4.json

The att4 command refuses (exit 2, nothing written) when SCORE.json is not at the digest given, is not a nat4-rows-v2
score of nat4_rows.py on this manifest and these items (items_sha256, count, its code_sha256 of nat4_rows.py), or its
M1 figures differ from those recomputed from the replies; when nat4_rows.py, nat2_score.py, nat4_m1sym.py, a B12 code
pin or the manifest is off its digest; or when the output exists. Both commands refuse when nat4_m1sym.py is not at
the digest given. Label in the request and the hand-back: "side measure, added afterwards
(D-1248)". Role S hands back SIDE4.json's SHA-256 and the printed counts and rates. For the dev36 re-run and the 1.0
test set the same commands run with `--role primary`.
