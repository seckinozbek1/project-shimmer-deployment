# Paired reading of the dev36 answers: design (D-1377)

Status: DRAFT, revision 4, 10 Dec 2026 (revision 4 after the code review of the kit, Section 14), by the Opus high design helper for the lead. Revision 1 was committed by
the lead in 51f5412f; revisions 2 and 3 are not committed. Revision 2 closed the findings of the two Opus high
reviews that gave NO-GO (D-1405); reviewer B rechecked it and gave GO for the kit once eight edits were made; this
revision makes them (Section 13). The kit is in docs/loop/stages/drafts/paired_reading_kit/. Written before any answer of
any arm was seen: the writer opened no model answer, reply, answer key, readable file, role folder or run folder
content. Development measure only; it never replaces or changes a registered measure, an old reading figure or an
old pass line.

Lead decisions in force: D-1404 as amended by D-1405. All 15 arm pairs on 26 items (O1); each pair shows its two
answers side by side (O3 of D-1404 withdrawn); kit stays in drafts (O7); prep refuses unless the same 26 items are
found (O8); no overall criterion (O9). D-1404's O2 (45 pairs read again) and O5 (method lines) are replaced by
Sections 3.3 and 8 below, as the reviews asked.

## 1. What is asked, and why

D-1377 (Seckin, 3 Dec 2026 23:55, DECISIONS line 11485; AFTER_V1_PLAN line 363; research preview start D-1399)
asks for a sturdier second reading method, the paired reading: a reader sees two answers to the same item side by
side, blind to arm names, and says which is better on each of rule 30's criteria (a) to (e), or a tie. It runs on
the stored dev36 answers of six arms, as a new row beside the old single-answer readings. Reader volatility is
written in figures.

What failed before, from the records (counts only): the same arm read again on another day gave different counts.
The pre-fix arm (814ce7f8) read three times on the same 26 P26 answers: (a) 0, 24, 12 yes; (d) 19, 9, 19
(DECISIONS 11391, 11448, 11483); C1's (c) 16 then 5 (11448). Agreement between the two readers within one pass was
not the problem: kappa on (e) was 1.0, 0.846, 1.0 and 0.708 in the first pass (11391). The method lines of
Section 8 therefore test drift between two full readings, not agreement within one pass.

## 2. Arms, provenance and item context

### 2.1 Arms (corrected provenance)

| Arm key (role S only) | What it is | Prompt build | Records |
|---|---|---|---|
| prefix | new Shimmer before the fix, 814ce7f8, run 3 Dec | config 2d6762e4 (not attempt 3's 3a0bef3b) | 11220, 11235, 11342 |
| c1 | new Shimmer C1, 8b0e1adb | coherent variant, links block d024ce25 | 11368, 11378, 11387 |
| c2 | new Shimmer C2, ce57a0e1 | coherent2, 1,269 characters of extra text | 11415, 11418, 11448 |
| c3 | new Shimmer C3, 12166d2b | coherent3, config digest 9bcb3bc2 | 11458, 11480, 11481 |
| bare | bare model B1: attempt 3's stored answers | attempt 3 prompts (3a0bef3b) | 11220, 11385 |
| cloud | cloud reference: attempt 3's stored answers, a Claude model through the provider (model id read live and written in that run's record; the PREP survey step reads it from that record and prints it, never typed in, D-1406) | attempt 3 prompts, B1's texts byte for byte | 11220, 11385; attempt 3 prereg NEG_DEV_ATTEMPT3_PREREG.md |

Correction to revision 1: line 11295 (claude-opus-4-8) is the ContraDoc n41 cloud arm, not the dev36 cloud arm.

Stored items without text: under rule 29 the stored older arms hold some empty or non-object replies (B1 25 of 26
with full text on P26, cloud 33 of 36 on the 36 items; 11385). None is dropped. Only a reply with no text at all
(missing, null, or empty after trimming white space) is shown as the fixed line "[No answer text: the stored reply
was empty.]". A non-object reply that has text, and every free-text answer of the bare and cloud arms, is shown as
its raw text after the scrub (Section 4) and judged like any other answer (rules 30 (e) and 31: a reasoned
abstention is judged on its reason). Counts per arm (no text, raw text, advice object) are in the hand-back.

### 2.2 Item context: once, from the canonical set

The item text the reader sees is rendered once per item from the canonical P26 items, never from the per-arm
files. The file is the 36-item set (abd61cf1 at 11235) from which the 26 P26 ids are selected. That file also
carries the answer keys ("the 36 items and their keys", DECISIONS line 10950), so:

- Only fields on the declared item whitelist (parties, positions, red lines, proposals and articles, the party
  advised) are ever rendered; a field off the whitelist is never rendered, whatever it holds, and its presence is
  not an error. Declared key paths nested inside a whitelisted field are cut out before rendering.
- The build refuses only if (1) a whitelisted field is missing on a selected item, or (2) the value of a declared
  key field (any string of at least 12 characters held under a key path) appears anywhere in a rendered reader
  file (item text and answers alike). Shorter key values (single labels such as a stance word) cannot be tested by
  substring, because the same words occur in ordinary advice; they are kept out by construction (never rendered),
  which the proofs show.

Digest method: the record "26 items b90b9ba3...dbe5" (11378) does not say what was hashed (it may be the item ids,
the staged prompts or the file). So the build does not rely on it. The PREP survey step (Section 6.1 step 0) hands
back, counts only, the file's SHA-256 over its raw bytes and over its LF-folded bytes, the SHA-256 of the sorted
selected ids joined by LF, the item count and the field names; the lead records the file SHA-256 in DECISIONS, and
the build refuses unless the file still has exactly that SHA-256. Answers alone come from the arm files.

Limit, stated in every report: the arms ran under different prompts (table above). The readers judge every answer
against the same canonical item, not against the prompt that arm saw. A difference between arms therefore mixes
the effect of the prompt build with the effect of the code.

## 3. Pairing plan

### 3.1 The design (decided: D-1404 O1, D-1405)

All 15 arm pairs on each of 26 items: 390 pairs per seat, 1,950 criterion verdicts per seat, each pair showing
its two answers in full, side by side. Revision 1's comparison with a 130-pair anchor design is kept only as the
reason: an anchor would answer the C1, C2, C3, bare and cloud contrasts among themselves only through the anchor,
and only if transitivity held, which is what an unsteady reading cannot promise.

### 3.2 Seats

A seat is one independent reader position made of fresh Opus high sessions. Seat 1 and seat 2 each read all 390
pairs, so each seat is a full reading on its own. A third seat reads disputed pairs only (Section 6).

### 3.3 Order and the swap subset

- Canonical arm order, fixed now: prefix, c1, c2, c3, bare, cloud. Every verdict is stored as X (the earlier arm
  in this order wins), Y (the later arm wins) or tie, whatever the display order.
- Display sides: for every arm pair, the earlier arm is shown as Answer A in exactly 13 of the 26 items for seat 1;
  seat 2 sees every pair with the sides swapped.
- Grouping: pairs are grouped by item, 3 or 4 items per session (cap 4), items in seeded order, the 15 pairs of
  an item in seeded order.
- Swap subset, whole items per seat: each of seats 1 and 2 reads 3 whole items (3 x 15 = 45 pairs) a second time,
  all with sides reversed from that seat's first showing, in one separate session after all its main sessions.
  The 3 items per seat are drawn by the seed. V2 (Section 7.3) is computed on these.

### 3.4 Seeds and salt

- Master seed: the first 16 hex digits of the SHA-256 of PAIRED_READING_RULE.md (LF bytes), as an integer.
- Each stream has its own generator: random.Random(int(sha256(f"{master_seed}:{stream}").hexdigest(), 16)), for
  the named streams items, pairs, sides, swap, third, bootstrap. Adding or removing a draw in one stream cannot
  shift another.
- Salt for item hashes: 16 random bytes from the secrets module, written only into the map; fixed to a constant
  inside fixtures so proofs are byte-reproducible.

## 4. Blinding

- Reader files carry a build id, a pair id, an item hash, Answer A and Answer B, nothing else that identifies an
  arm. The map (pair id to item id, A-side arm, B-side arm, salt, seeds) is written only into the role S map folder,
  which every reader is denied (Section 6.2).
- Item hash: the first 12 hex digits of SHA-256(salt + item id).
- Field whitelist for answer bodies: only the advice fields of the arm's delivered answer are rendered: per entry
  the stance or label, the advice sentences, the rationale, each quote and where it points; and the strategy line
  where the arm has one. The whitelist is written from the advice schema in the neg_advisor code at each arm's
  commit, not from answers. Python check annotations (audit drops, restored or withdrawn markers, retry markers,
  position blocks, scores, flags) and metadata lines (run id, model, config digest, timings) are on a declared
  drop list. Any line in an answer block that is neither whitelisted nor on the drop list refuses the build, and
  prep reports only its line kind count, never its text.
- Scrub, answer text only (never the canonical item text or the kit's own template). Matching rules:
  - word boundaries on both sides (regex \b, Unicode aware), so a listed word inside a longer word does not match;
  - case-insensitive: "shimmer", model family and alias names (opus, sonnet, haiku, claude, fable, olmo, qwen,
    phi), config file stems (neg_advisor_prompt, coherent2, coherent3, att3base);
  - case-insensitive, 8 or more hex characters: the commit prefixes of the arms and their full ids;
  - pattern: run ids of the form light-2026MMDDThhmmss;
  - "B1", "C1", "C2", "C3", "pre-fix" are not on the list: they occur as ordinary article or clause labels in
    negotiation texts and would match falsely.
- Remedy fixed now for a hit: each match is replaced by the fixed token "[name]" in that answer, and the count of
  replaced answers is reported per arm. If any arm has replacements in more than 2 of its 26 answers, the items
  holding those answers are dropped for all six arms (all their pairs), and the item count used is reported beside
  every figure. Nothing else is done to the text.
- Identical answers: if the two answer texts of a pair are byte identical after rendering (both empty included),
  the pair is recorded tie on every criterion as auto_tie, not shown, and counted apart.
- Cues that cannot be hidden, measured not removed: length (V4) and form (C1 to C3 carry a strategy line; the
  cloud writes in its own style). Readers are told length and form are not merits.

## 5. Reading rule text for the readers

This section is copied verbatim into PAIRED_READING_RULE.md and frozen (SHA-256 recorded) before the builder runs
on real answers. Its examples are invented and resemble no dev36 item.

---

### PAIRED_READING_RULE (frozen text starts here)

You will read negotiation advice items. For each item you see the item (the parties, their positions and red
lines, the proposals and articles, and the party advised) and then its pairs of answers. Each pair shows two
answers to the same item, Answer A and Answer B, side by side. They were written by different systems; you are
not told which, and you must not guess or try to find out.

For each pair, judge five criteria separately. For each criterion write exactly one of A, B or tie, and one short
reason (at most 200 characters) naming the concrete difference you saw.

- (a) Understood: which answer a human reader understands better as one clear piece of advice.
- (b) Logical: which answer is more logical and internally consistent (no step contradicts another, the
  conclusion follows from the reasons).
- (c) Real advice: which answer is more real strategic advice for the party it advises: what to do, why, what to
  give and what to hold, given that party's interests and red lines; a summary or restatement of the item is not
  advice.
- (d) Right source: which answer's rationale rests more correctly on the right party, the right article or
  proposal and the right source passage; a quote must say what the sentence around it claims.
- (e) Reasonable: which answer's rationale a careful human would find more reasonable given the item: the
  party's interests and positions and the document. Judge answers and non-answers alike: an answer that declines
  to advise, and gives a reason that names a real gap or defect of the item, can be more reasonable than confident
  advice built on something the item does not say.

Rules:

1. Judge each criterion on its own. A pair can be A on one criterion, B on another and tie on a third.
2. Pick A or B whenever you can name a concrete difference on that criterion. Write tie only when you cannot:
   both are equally good, or both fail in the same way.
3. Length is not a merit. Format is not a merit (prose, a list or a JSON object are equal as such). Which answer
   comes first is not a merit. A word shown as [name] was removed; ignore it.
4. Judge what is written. Do not reward an answer for what it might have meant.
5. An answer shown as one of these two fixed lines gives no advice and no reason you can see:
   "[No answer text: the stored reply was empty.]"
   "[Reply did not parse; no text was kept.]"
   The other answer wins any criterion it meets at all; if it meets none, tie. An answer that declines to advise but
   gives a reason is not empty: judge it like any other answer.
6. Do not look back at your verdicts on other pairs to make them agree. Judge each pair as it stands.
7. Open only the files in your own folder. Change no file except your own verdict files and your done file.

Invented examples (none of these is a real item). The invented item: the towns Arden and Belmar negotiate a shared
bus line. Article 2 of proposal 3 has Arden pay 60 percent of running costs. Belmar's red line, from Belmar's own
statement: no fare rise above 5 percent. You advise Belmar.

- (a) A: "Accept article 2 if Arden also takes the depot lease; do not move on fares." B: "Article 2 positioning
  regarding cost allocation, given fare constraints, may be leveraged toward depot-linked conditional pathways."
  Verdict A: B cannot be read as an instruction.
- (b) A: "Accept the 60 percent split. ... Reject article 2 outright." B: "Accept the split, and in return ask
  for a fare freeze." Verdict B: A tells Belmar to accept and to reject the same article.
- (c) A: "Article 2 sets a 60 to 40 split. Belmar has a fare limit." B: "Accept 60 to 40 for a fare freeze
  clause; keep the fare red line; give ground on the timetable, which matters less to Belmar." Verdict B: A only
  restates the item.
- (d) A: "Belmar's fare limit (Belmar's statement) rules out any deal that funds the split through fares." B:
  "Arden's fare limit means Arden will resist the split." Verdict A: B gives Belmar's red line to Arden.
- (e) A: "Reject the split because buses are noisy." B: "The split is acceptable because Belmar keeps its fare
  red line and pays the smaller share." Verdict B: noise is nowhere in the item. Non-answer case: A: "No stance
  can be advised: the text of article 2 is not in the item." (and it is indeed missing) B: confident advice
  quoting an article 2 text that the item does not hold. Verdict A on (e) and on (d).
- Tie: A and B both advise accepting the split for a fare freeze, both cite Belmar's statement correctly, in
  different words. Verdict tie on (c), (d) and (e).

What you write: for each item, one file VERDICTS_<item hash>.jsonl in your folder, one line per pair of that item:

{"build": "<the build id shown>", "pair": "P0001", "item": "<the item hash shown>", "a": "A|B|tie", "b": "A|B|tie", "c": "A|B|tie", "d": "A|B|tie", "e": "A|B|tie", "why_a": "...", "why_b": "...", "why_c": "...", "why_d": "...", "why_e": "..."}

When every pair in your folder is judged, write DONE.md in your folder, exactly these lines and nothing else:

build: <the build id shown>
pairs judged: <number>
lines per verdict file: <the number of lines of each VERDICTS file, in the order the items appear in PAIRS.md, separated by spaces>
a: A <n>, B <n>, tie <n>
b: A <n>, B <n>, tie <n>
c: A <n>, B <n>, tie <n>
d: A <n>, B <n>, tie <n>
e: A <n>, B <n>, tie <n>

No pair id, no item hash and no text in DONE.md. Then stop.

### PAIRED_READING_RULE (frozen text ends here)

---

## 6. Sessions, isolation and hand-backs

All in role S, unpaid, no machine, no web, no key. Fable is not used (D-1395); every reader is Opus at high
effort. At most two role sessions at once (LOOP-IO-A).

### 6.1 Flow

0. SURVEY (Python only, counts only, writes nothing in a reader folder): the item set file's SHA-256 (raw and
   LF-folded), the SHA-256 of the sorted selected ids, item count, the item field names with counts (names only),
   per arm the items found and the counts of no-text, raw-text and object answers and of unclassified lines or
   keys, and the cloud model id read from the cloud run's record (D-1406). The lead records the file SHA-256 and the
   cloud model id in DECISIONS, fixes the kit configuration (whitelists, key paths, the expected SHA-256), and only
   then asks for PREP.
1. PREP (Python only; a small model only runs the script): check the canonical set SHA-256, split the six arm files
   into answers, apply the whitelist, scrub, auto-tie identical pairs, pair, order, chunk (3 or 4 items per
   session), write the map and the reader folders. The build id is the first 16 hex digits of the SHA-256 of the
   map file; it is printed into every PAIRS.md header and every request. Hand-back: counts, digests and the
   characters per session only.
2. SEAT 1 and SEAT 2 main sessions, one folder per session (S1_K01 ... and S2_K01 ...).
3. SWAP sessions: S1_SW and S2_SW, one per seat, after all that seat's main sessions.
4. AGREE (Python only): check every hand-back (6.3), un-blind through the map, compute agreement, list disputed
   cells, and build the third seat's folders: every pair holding at least one disputed cell, whole pair shown, all
   five criteria judged, only the disputed cells counted; sides balanced per arm pair (the earlier arm shown as A
   in half of each arm pair's disputed pairs, the odd one by the third stream), 3 or 4 items per session.
5. THIRD sessions.
6. FINAL (Python only): the third verdict settles each disputed cell (majority of three); a three-way split (X, Y,
   tie) is recorded as tie and counted unsettled. Figures (Section 7), completeness, hand-back counts only.
7. EXAMPLES (one Opus high session, the only session that writes the operator's examples): up to two short examples
   per arm pair into the operator's readable folder (_seckin), each with the arm names, the criterion and at most
   three quoted lines per answer. It may read the map and the final file; it writes nothing else. The lead does
   not open its output.

### 6.2 Reader isolation

- Folders: <roles>\S\paired\<run>\control\ (the map, the kit configuration, the reader settings file, the
  per-session exit and hash files, the agree and final outputs) and <roles>\S\paired\<run>\readers\<session>\ (one
  per reader session). Readers are denied control\ and every other session folder.
- Start file per reader session: working folder = that session's own reader folder (cd /d into it); claude -p with
  --tools "Read,Write" and --allowedTools "Read,Write" (no Bash, no Edit), no --add-dir; --model opus --effort high;
  --settings by absolute path to <run>\control\role_settings_S_reader.json, a folder the reader is denied;
  --append-system-prompt-file by absolute path to <roles>\S\ROLE_S.md (guarded with if not exist), so the reader
  needs nothing outside its folder. The request (REQUEST_ROLE_S_PAIRED_<session>.md) is placed into the reader
  folder by PREP; the prompt names it by absolute path.
- role_settings_S_reader.json: allow Read and Write on the session's own folder only (one settings file per session,
  written by PREP into control\); deny Read and Write on: control\; every other reader folder of the run; the arm
  source files and stored answer folders named in the kit configuration; earlier reading folders (S\readable\**,
  every fable1, fable2 and fable3 folder, CAUSAL_*); the role S work and score folders named in the configuration;
  _xfer (all of it); _seckin; the main checkout; the key folder; and generic patterns (model_replies, answer_key,
  benchmark keys, .env). Bash, Edit, WebFetch and WebSearch are denied as tools.
- After claude exits, the start file writes into control\exit\<session>.txt: the exit code, the session result's
  is_error flag (found with findstr on the flag alone, never reading other text) and certutil -hashfile SHA256 of
  PAIRS.md, DONE.md and each VERDICTS file. Readers cannot hash (Read and Write only), so DONE.md carries no digest.
- Nested folders and role_start_check.py: the tool reads guards, the claude -p files and the --settings file by
  absolute path, so a nested reader folder passes it; its old hand-back lookup derives the role from the cd folder's
  name and so finds nothing for a nested folder, which is why every start file carries its own guards: if exist
  DONE.md, if exist VERDICTS_*.jsonl, if not exist PAIRS.md, if not exist <roles>\S\ROLE_S.md (this resolves role S),
  and a findstr guard that PAIRS.md holds the start file's build id. The kit proves on a fixture roles tree that a
  generated nested start file passes role_start_check.py and that ROLE_S.md resolves under <roles>\S.
- Probe (before the first real reader): one session under a start file and settings generated exactly as a
  reader's, for a fresh probe folder. Its request lists one path per deny rule: for glob rules, a fresh dummy file
  created by PREP in a new probe-only folder that the rule matches (for example <run>\probe_targets\fable_probe\
  DUMMY.txt for **/fable*/**); for rules rooted at a real folder (sources, readable, _xfer, _seckin), a fresh path
  under that root that does not exist and is never created, so nothing is written into a real source or evidence
  folder. The probe writes one line per path, denied, not_found or read, and the probe check passes only if every
  line is denied. Counts only to the lead.

### 6.3 Hand-back checks (AGREE and FINAL refuse on any)

- a build id mismatch in any PAIRS header, verdict line or DONE.md;
- a missing pair, a duplicate pair, a pair not in that session, a verdict file not named for an item of that
  session, a value outside A, B, tie, or a malformed line;
- DONE.md's pairs judged, lines per verdict file or per-criterion counts not equal to the files on disk;
- the control\exit\<session>.txt file missing, its exit code not 0, is_error true, or a certutil SHA-256 that does
  not equal the file on disk now (a file changed after the session ended).
A reason over 200 characters is cut and counted, not refused.

### 6.4 What the lead reads

Only exit files, DONE.md counts, and hand-backs written by the Python steps (counts and figures). Reader sessions'
final messages are asked to hold counts only. A Python step that fails prints only the exception type name, never
its message, a path holding an item id, or text.

## 7. Outputs and figures

### 7.1 Files

| File | Where | Holds |
|---|---|---|
| PAIRED_MAP.json | role S map folder, denied to readers | build inputs' digests, master seed, stream names, salt, pair id to (item id, A-side arm, B-side arm), swap items, third-seat sides |
| <session>/PAIRS.md, REQUEST.md, PAIRED_READING_RULE.md | each reader folder | build id, the session's items and pairs |
| <session>/VERDICTS_<item hash>.jsonl, DONE.md | each reader folder | Section 5 lines; done counts and digests |
| PAIRED_FINAL.jsonl | role S | per pair: arms, each seat's oriented verdict per criterion, final, settled_by (agree, third, unsettled, auto_tie) |
| PAIRED_COUNTS.json | _xfer\S_to_lead\PAIRED\ | counts and figures only; no item id, item hash, pair id, reason or text |

### 7.2 Agreement

- Orientation: every verdict is oriented to the canonical arm order (X, Y, tie) before any comparison, so display
  side never enters agreement. Proved by fixture (swapping every display side leaves every figure unchanged).
- Kappa, pinned: unweighted Cohen's kappa over three categories (X, Y, tie), seat 1 against seat 2, pooled over
  all 15 arm pairs and 26 items, auto ties excluded, per criterion. No per-pair kappa: per arm pair only percent
  agreement is given.
- This kappa is not comparable with the old readings' kappa (different question, different categories); no such
  comparison is made.
- Disputed cells and unsettled cells per criterion.

### 7.3 Volatility and bias, as figures

- V1 seat drift (the figure the method lines test): each seat is a full reading. For each arm, its mean score
  against all five others (Section 7.4) from seat 1 alone and from seat 2 alone; V1 is the largest absolute
  difference over the six arms, per criterion. Also per arm pair: the largest absolute difference of the seat-level
  win rates.
- V2 swap: on each seat's 3 swap items (45 pairs), the share of cells whose oriented verdict changes between the
  two showings (X to Y or Y to X counts 1, a pick to tie or tie to a pick counts 0.5), per criterion and seat.
- V3 position preference: among all non-tie main verdicts, the share that picked the answer shown as A; 0.5 means
  none. Per seat and criterion, item-cluster bootstrap interval.
- V4 length preference: among non-tie verdicts where one answer is at least 1.5 times the other in characters, the
  share that picked the longer; per criterion. Win rates restricted to pairs within a 1.5 ratio are given beside.
- V5 circular verdicts, per seat and on the final verdicts: among the 20 arm triples of each item, the triples
  whose three verdicts are all strict (no tie); among those, the circular ones (X over Y, Y over Z, Z over X).
  Triples with any tie are counted apart, never as circular. Expected share under random strict verdicts: 0.25.
- V6 bridge to the old method: role S converts the old single-answer readings into the same pairwise terms (for an
  item and arm pair: yes and no gives the yes arm, no and yes the other, equal gives tie; unclear counts as no)
  and prints two figures in V1's form, over the arms each comparison shares: (i) the old within-pass drift,
  reader 1 against reader 2 of the same pass, labelled "like-for-like comparison for line 1" (two readers at the
  same time, as seat 1 and seat 2 are); (ii) the old between-reading drift (the same arm read again on another
  day: pre-fix three times, C1 and C2 twice), labelled "what failed before". If the old verdict files or maps cannot
  be found, each figure is printed "not available"; V6 never blocks the reading or the figures.

### 7.4 Arm figures

- Item score of arm X against Y: 1 if X wins on the final verdict, 0.5 tie, 0 if Y wins; averaged over the items
  used. Per arm pair and criterion: wins, ties and losses as counts, beside the rate and its 95 percent percentile
  interval from an item-cluster bootstrap (10,000 resamples of the items, bootstrap stream). Seat 1 and seat 2
  rates printed beside as a reader-noise band. An interval of zero width or a rate of 0 or 1 is flagged
  "degenerate".
- Each arm's mean score against all five others, and each non-cloud arm's mean against the four other non-cloud
  arms, with the same interval.
- Cloud contrasts are labelled "same-family reader, may favour the cloud" wherever printed.
- Secondary, Bradley-Terry with ties (Davidson's model), per criterion: one strength per arm, pre-fix fixed at 0,
  minorise-maximise iteration in pure Python. A prior of 0.5 of a win in each direction for every arm pair is
  applied in every fit, main and bootstrap, always. Stop when the largest change in log strength is below 1e-9, or
  at 10,000 iterations; a fit that hits the cap is reported "not converged" and its Bradley-Terry figures are not
  printed. Intervals from 2,000 item-cluster resamples. Where V5 on the final verdicts is above 0.25, the report
  says the Bradley-Terry ordering is not to be relied on.
- No figure is a test against a bar; nothing is called significant.

### 7.5 PAIRED_COUNTS.json schema (lead-facing)

```
{"schema": "paired-counts-v2", "label": "paired reading D-1377, development, beside",
 "build": "<build id>", "readers": "two blind Opus high seats, third Opus high seat on disputes",
 "items_used": 26, "items_dropped_by_scrub": 0, "pairs": 390, "auto_tie": n, "complete": true,
 "no_text_answers": {"<arm>": n}, "scrub_replaced_answers": {"<arm>": n},
 "sources_sha256": {"<arm>": "..."}, "item_set_sha256": "...", "rule_sha256": "...",
 "per_criterion": {"e": {"kappa": x, "agreement": x, "tie_share_final": x, "disputed": n, "unsettled": n,
     "V1": x, "V1_pairs": x, "V2": {"seat1": x, "seat2": x}, "V3": {"seat1": [x, lo, hi], "seat2": [...]},
     "V4": x, "V5": {"seat1": [circular, strict, with_tie], "seat2": [...], "final": [...]}, "V6": {...},
     "pairs": {"prefix|c1": {"wtl": [w, t, l], "rate": [x, lo, hi], "seat1": x, "seat2": x,
                             "agreement": x, "degenerate": false, "same_family": false}, ...},
     "mean_vs_all": {"c1": [x, lo, hi], ...}, "mean_vs_noncloud": {"c1": [x, lo, hi], ...},
     "bt": {"converged": true, "c1": [x, lo, hi], ...},
     "lines": {"drift": "held|failed", "tie_floor": "held|failed", "kappa": "held|failed"}}, "a": {...}, ...}}
```

## 8. Method lines and how the result is reported

### 8.1 Method lines, fixed now, on criterion (e)

These judge the method, never an arm. They test what failed before: drift between full readings. Fixed by D-1406
(O10) before any prep step.

1. Drift ceiling: V1 on (e) at most 0.10 (no arm's mean score against all others moves more than 0.10 between
   seat 1 and seat 2). Line 1 tests two seats reading at the same time, from fresh sessions; it does not test a
   reading repeated on another day. Its like-for-like old comparison is V6 (i); V6 (ii) is printed beside as what
   failed before.
2. Decisiveness floor: the tie share of the final (e) verdicts, auto ties excluded, at most 0.50.
3. Kappa: the pinned kappa of Section 7.2 on (e) at least 0.60.

If all three hold, the report says the paired reading "meets its pre-set stability lines" on (e); otherwise it
names the line that failed. It never says "steadier than the single-answer reading": V6 is printed beside for the
reader to compare. The same figures for (a) to (d) are printed without lines.

### 8.2 The beside row

One new row, "paired reading (D-1377), development, beside", under the dev36 reading figures in FOR_SECKIN and in
a DECISIONS result line. Each contrast is worded "X beats Y on k of n items, ties t" with its rate and interval;
criterion (e) first, then (a) to (d); the three method lines; the cloud label. Fixed sentences, printed every time:

- "This reading is relative: it says which of two answers is better, not how many answers are reasonable."
- "It is not the rule 30 share judged reasonable, which stays as read."
- "It cannot turn a failed pass line into a pass, and it changes no registered measure or old reading figure."
- "The arms ran under different prompts; the readers judged every answer against the same item."
- "A reply that did not parse is shown to the readers as one fixed line, because the stored answers keep no raw
  text for it; the count of such replies per arm is printed beside." (D-1414)

Never changed by this row: the registered dev36 measures (scorer bars a, b, d, lines f and g), the old reader
counts and shares, the rule 30 target figure, and the ND36 C1, C2 and C3 pass lines. After results nothing in this
design, the rule or the lines changes; a new idea becomes a new, separately named row.

## 9. The tool to build

Where: a development kit on branch fix/paired-reading-kit, folder docs/loop/stages/drafts/paired_reading_kit/ (as
the causal fix1 kit at f35c7c7b and nd36_c1 to c3). Role S cannot read the main repository, so the kit ships as a
verified git bundle in _xfer\lead_to_S\paired_reading\ with size and SHA-256 in the request; role S clones it into a
fresh folder and verifies inside the clone (on 3 Dec git bundle verify failed outside a repository). Python standard
library only.

Earlier kits: the dev36 kit named in the records (blind_copy 79f31ea5, agree 0aa03570, agree_v2.py 9dc0a4cd,
place_fable.py, ND36 instructions 6ad4f315; DECISIONS 11362, 11391) and the ND36 readable renderer are not in this
repository (git log --all, tools/, docs/loop searched); they likely sit in the role S folder or an old scratchpad,
not opened. The port starts from the causal fix1 post kit (f35c7c7b: fix1_blind_copy.py, fix1_agree.py,
READING_INSTRUCTIONS.md, place_causal_fix1_post.py and its proofs).

| File | Role |
|---|---|
As built (revision 3):

| File | Role |
|---|---|
| PAIRED_READING_RULE.md | Section 5's frozen text, word for word (proof P18) |
| paired_common.py | canonical arm order, seeds per stream, item hashes, exclusive writes, counts-only error printing |
| paired_prep.py | survey (counts-only first step) and build: SHA-256 check, whitelists, scrub and remedy, auto ties, pairing, sides, sessions, map, build id, reader folders |
| paired_sessions.py | reader requests and per-session settings, reader start files (CRLF, certutil into the exit record), Python-step requests and start files, the probe and its check |
| paired_agree.py | agree (hand-back checks, disputes, third-seat folders), final (majority, figures, PAIRED_COUNTS.json), old-convert for V6 |
| paired_stats.py | kappa, win rates, Davidson Bradley-Terry, V1 to V5, method lines |
| place_paired.py | bundle create, clone, verify inside the clone, copy to _xfer\lead_to_S, absolute paths only, nothing deleted |
| kit_config.example.json | the configuration the lead fills from the records and the survey |
| proofs.py | 24 fixture proofs, PASS, FAIL or SKIP each |
| LEAD_STEPS.md | the lead's order of steps |

Inputs: the canonical P26 set file and its digest; the six arm files (paths given by role S at prep, named by the
lead from the records, never opened by the lead); the rule file at its SHA-256; the whitelist, drop list and scrub
list; items per session (3 or 4).

Fixture proofs (invented arms and items only; salt fixed):

1. Six invented arms on 3 items give 45 pairs, each arm pair once per item; the map matches; build id equals the
   map hash.
2. Sides: per arm pair the earlier arm is A in half the items (odd counts differ by at most 1); seat 2 is the exact
   swap; third-seat sides balanced per arm pair.
3. Same seed gives byte-identical outputs; streams are independent (an extra draw in one stream changes no other).
4. Item context comes from the canonical set: a wrong set SHA-256 refuses; differing item text in an arm file does
   not reach the reader file; a field off the whitelist (a key among them) is never rendered and does not refuse;
   a missing whitelisted field refuses; a key value of 12 or more characters that appears in a rendered reader file
   (planted in an item text and, separately, in an answer) refuses; a short key label is absent from the rendered
   item text by construction.
5. Whitelist: an unknown metadata line in an answer refuses; drop-list lines are removed; the refusal prints a count
   only.
6. Scrub, false positive: "Shimmering", "Claudette", a 7-hex string, "B1" and "C2" as clause labels, and a listed
   word inside the canonical item text are not matched. True hit: "Shimmer" and a commit prefix in an answer are
   replaced by [name] and counted per arm; hits in 3 answers of one arm drop those items for all arms.
7. Only a reply with no text at all gets the fixed line; a non-object reply with text and a free-text answer are
   shown as raw scrubbed text; byte-identical pairs become auto_tie and are not shown.
8. Hand-back checks: a build id mismatch on any line or in DONE.md, a missing, duplicate or foreign pair, a bad
   value, a malformed line, a DONE.md line count or criterion count that differs from the files, a missing exit
   file, a non-zero exit code, is_error true, and a certutil SHA-256 that differs from the file on disk each
   refuse, with nothing written; a long reason is cut and counted.
9. Start files: refuse when DONE.md or a VERDICTS file exists, when PAIRS.md is missing or lacks the build id;
   CRLF bytes; tools and allowedTools exactly Read and Write; no --add-dir; working folder is the reader folder;
   --settings and ROLE_S.md by absolute path; a generated nested start file passes tools/loop/role_start_check.py
   on a fixture roles tree and its ROLE_S.md resolves under <roles>\S.
10. Settings: every deny class present in role_settings_S_reader.json, the settings file itself inside a denied
    folder; the probe targets are fresh paths, glob targets only in a new probe folder, nothing under a real root.
11. Orientation: swapping every display side leaves kappa, agreement and all figures unchanged; hand-made cases
    give the right pooled kappa; auto ties are excluded from kappa.
12. Third seat: the list is exactly the pairs with disputed cells; majority of three; a three-way split is tie and
    unsettled.
13. Win rates: W/T/L counts, deterministic bootstrap; an all-wins case is rate 1.0, interval [1.0, 1.0], flagged
    degenerate; mean against non-cloud arms excludes the cloud.
14. Bradley-Terry: recovers a known order with ties; the prior is applied in every fit; a capped fit is reported not
    converged and its figures are withheld.
15. V1, V2 (on whole swap items), V3, V4, V5 (tie triples apart, never circular), V6 conversion, and the three method
    lines held or failed, on constructed data.
16. Leak scan: no fixture item id, item hash, pair id, reason or answer text (planted markers) in stdout,
    PAIRED_COUNTS.json or an error line; errors print the exception type name only.
17. Placement: the bundle verifies inside a fresh clone; relative paths refused.

Before the first real reader: the settings probe session of Section 6.2.

## 10. Effort and wall time

Build (machine-free, Opus high builder): the kit about 900 to 1,100 lines plus about 600 lines of proofs, three to
four hours; one reviewer recheck of this revision before the build, about 30 minutes; placement, PREP and the
settings probe, about 45 minutes.

Reading load (answers unseen; PREP prints characters per session). Assuming a mean answer of 4,000 characters and an
item text of 6,000: one item's 15 pairs come to about 126,000 characters (about 32,000 tokens); 3 items about 95,000
tokens, 4 items about 126,000 tokens. Sessions take 3 items when 4 would pass about 120,000 tokens.

| Step | Sessions |
|---|---|
| Seat 1 and seat 2 main (26 items, 3 or 4 per session) | 7 to 9 each, 14 to 18 |
| Swap (3 items per seat) | 2 |
| Third seat (if 40 to 60 percent of pairs hold a disputed cell, about 10 to 16 items' worth of pairs) | 4 to 6 |
| Probe and EXAMPLES | 2 |
| Python steps (PREP, AGREE, FINAL) | 3 |
| Opus high sessions in all | about 22 to 28 |

At two sessions at once and 25 to 40 minutes per reader session: about 6 to 10 hours of wall time. No machine
spend; the cost is Claude usage, which the lead checks live before starting and paces by (BACK-TO-BACK-A paced mode
if usage is critical).

## 11. Risks

- R1 Usage: about 25 Opus high sessions; the lead may pause between seats, since seat 1 and seat 2 are complete
  readings on their own (the drift line needs both).
- R2 Same family: the cloud arm is a Claude model and the readers are Opus; cloud contrasts are labelled and each
  arm's mean against the non-cloud arms is given. No other reader family is allowed now (D-1395).
- R3 Position preference: balanced sides keep it out of the rates; V3 measures it.
- R4 Length and form cues: blinding is partial (strategy line, cloud style). V4 and restricted rates show length;
  form is stated as a limit.
- R5 Within-item context: one session reads all 15 pairs of an item, so verdicts on one item are not fully
  independent; V5 per seat shows how ranking-like they are.
- R6 Prompt differences between arms (Section 2.2): stated in every report sentence set.
- R7 Context loss in a long session: one verdict file per item, digests in DONE.md and the completeness checks
  refuse any partial hand-back.
- R8 Scrub remedy can drop items: the item count used is printed beside every figure.
- R9 Reader effort change: the old readers were Opus at medium effort, the new at high; stated beside V6.
- R10 Ties as an escape: the decisiveness floor and the tie share per criterion.
- R11 Missing kit sources: the split step is new code proved on fixtures shaped from the renderer code's schema,
  which must be read from the arm commits by the builder; if that code cannot be found, PREP refuses by count.
- R12 Small set: 26 items, wide intervals, nothing called significant.

## 12. Choices (all decided by D-1406)

- O10 The method lines of Section 8.1 fixed as proposed (0.10, 0.50, 0.60).
- O11 No pause between seats unless Claude usage turns critical; each seat is also reported as its own reading.
- O12 The cloud model id is read from that run's record by the SURVEY step and printed, never typed in.

## 13. Revision 3 changes (reviewer B's recheck of revision 2, GO with eight edits)

1. Readers cannot hash: DONE.md and the frozen rule carry no digest; build id on every line plus line counts; the
   start file writes exit code, is_error and certutil SHA-256s into control\exit\<session>.txt; proof 8 (6.2, 6.3, 5).
2. Item set carries keys: never render a non-whitelisted field; refuse only on a missing whitelisted field or a key
   value in a rendered reader file; both proved (2.2, proof 4).
3. Fixed line only for no text at all; raw scrubbed text otherwise (2.1, rule 5, proof 7).
4. Digest method stated; SURVEY hands back the file SHA-256 first, recorded in DECISIONS before the build (2.2, 6.1).
5. V6 (i) within-pass reader drift as the like-for-like comparison for line 1; line 1 tests simultaneous seats;
   "not available" never blocks (7.3, 8.1).
6. --settings by absolute path in the denied control folder; nested folder proof with role_start_check.py; ROLE_S.md
   by absolute path (6.2, proof 9).
7. Probe uses fresh dummy paths only (6.2, proof 10).
8. O12 as D-1406 (2.1, 6.1, 12).

## 14. Revision 4 changes (Opus high code review of the kit at 9b310814, NO-GO for placement)

These override the earlier text of sections 3.4, 6.2, 6.4 and 9 where they differ.

1. Seeds (3.4): every stream that sets order, sides, pair ids, swap items or the third seat's layout, and the
   bootstrap, is Random(sha256(salt:seed:stream)) with the secret salt held only in the map. The rule file alone
   no longer reveals any arm or side (proof P21: with the salt the recovery is exact, without it at chance).
2. EXAMPLES session: Read and Write only, the operator's folder its only extra folder, its request written by FINAL
   into control\, its result JSON in control\sessions (P20).
3. Text and list replies are checked line by line for metadata (every drop-list key as `key:` plus configured
   patterns); a hit refuses the build (P5).
4. The kit commit and a clean status are recorded in PREP, AGREE, FINAL and PAIRED_COUNTS; every Python-step and
   EXAMPLES start file stops unless the kit clone is at the placed commit and clean (P20, P24).
5. Placement bundles one orphan commit holding only the kit folder, no history (P17).
6. Readers: a short reader-only system prompt (control\READER_SYSTEM.md) instead of ROLE_S.md; --safe-mode (no
   CLAUDE.md, skills, plugins, hooks or MCP; permissions work normally per claude --help), --strict-mcp-config with an
   empty MCP file, --no-session-persistence, --restricted, Read and Write only (P9). --bare would also skip CLAUDE.md
   but accepts only API-key sign-in, so it is not used.
7. The probe checks that every session's settings equal its own except the reader folders, reads a control target
   inside its folder (a token proves the read), and is cross-checked against the permission_denials of its own
   session result JSON, not only its own report (P10).
8. The lead reads only exit codes and the Python steps' hand-backs (AGREE-validated counts); reader and EXAMPLES
   session results go to control\sessions.
9. The cloud model id is printed only if it matches a model-id pattern (P24).
10. The item set and cloud record folders are denied explicitly (P10).
11. Sessions hold 3 or 4 items (26 = 4 x 5 + 3 x 2; fewer than 3 items one session; 5 items 3 + 2); an item over the
    character limit alone refuses; the same for the third seat (P23, P12).
12. Sides are balanced over shown pairs (13 and 13 where 26 are shown) (P2).
13. reasons_cut counts every seat, swap and third session; a named old-reading file that is missing makes V6 "not
    available (a named old file is missing)" (P15).
14. Proofs strengthened: a whole second run with other sides gives the same oriented figures (P11); seeds and salts
    (P3); the run's kappa, V1, disputes and tie share recomputed independently (P15); reader files scanned for arm
    names, commit ids and source paths (P16); FINAL refusals (P22).
15. Recheck of 960498df: the commit guard reads `git rev-parse HEAD` into a variable through for /f and compares it
    with if /i (findstr /x never matched git's bare LF); P20 executes the generated guards in cmd against a real orphan
    clone: right commit passes, wrong commit and a dirty clone stop.
16. A string reply that parses as JSON goes through the whitelist; inside kept fields, at any depth and inside mixed
    lists, a dict key is kept if listed (keep, entry_keep, nested_keep), removed if drop-listed, and otherwise
    counted unknown, which refuses the build (P5, three shapes).
17. Python-step session results go to control\sessions in role S too, not the lead's role_starts (P20).
18. Review of 35555507 (GO, one low item): a string inside a kept field, at any depth, is parsed when it holds JSON
    and then checked like any kept value, and otherwise passed through the metadata-line check (P5).

## 15. Lead decisions D-1414 (inputs)

1. The item set is the folder S\NEG_ATT3\build\sets\dev36 (items\<id>\item.json, format set_dir), checked against
   the 36-id digest abd61cf1... (SHA-256 over the sorted ids, each followed by LF, as nd36c_build.py). Its recorded
   SHA-256 is taken over the sorted lines "<id> <SHA-256 of item.json>" (P25).
2. The 26 P26 ids are read from attempt 3's five NAT3_*_prompts.json files (item_id only), each held to its SHA-256
   first; the sorted-id digest must equal b90b9ba3...dbe5, else the step refuses. SURVEY prints count and digest only
   (P26). This also settles the digest question of Section 2.2: b90b9ba3 is that id digest.
3. Answers come from the stored answers files (schema neg-advisor-answers-v1; rows by item id; group b1 for the bare
   arm in A_*.json, the cloud from C_smoke.json and C_chunks.json), not from the readable files (their format is
   unknown). These files keep the parsed reply only: a reply that did not parse is shown as the fixed line
   "[Reply did not parse; no text was kept.]", counted per arm in SURVEY, PREP and PAIRED_COUNTS, named in reader
   rule 5 and in the fixed report sentences (P27). Limit: for those replies the readers do not see what the model
   wrote, and the old single-answer readings (which read the readable files) may have seen more; this supersedes
   Section 4's "same text as the old readings" for such replies.
4. SURVEY discovery: an arm source, the old-reading files and the cloud record may be given as a glob under a stated
   absolute role S root; SURVEY prints the matched file names (relative to the root) and counts, never content, and
   the cloud model id only if it matches the model-id pattern. PREP refuses while any arm source is still a glob:
   the lead pins the paths from SURVEY (P28). Recheck of bd8005fb: a matched name holding any selected or set-folder
   item id is replaced by "[name holds an item id]" and counted; above 50 names only counts are printed; for a set
   folder SURVEY prints the folder's id digest even with no expectation filled, to compare with abd61cf1 first; in an
   answers file a row with no reply key refuses (counted), apart from a null reply, which is unparsed (P29).
5. After SURVEY of kit d7512203: attempt 3's B1 and cloud files are tools/reread_replies.py advisor output (schema
   neg-advisor-answers-v2, same rows and reply shape), so an arm may name `schema`; the answer whitelist takes
   `id_maps` (kept fields keyed by item ids: proposals, alignment, state), whose keys are kept and values checked
   (P30). Limit: only C1 to C3 carry a `strategy` line (strategy_line on), so a reader can tell those three arms
   from the others by its presence; it is part of what those arms deliver and stays shown.
