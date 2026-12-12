# Paired reading rule (D-1377)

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
