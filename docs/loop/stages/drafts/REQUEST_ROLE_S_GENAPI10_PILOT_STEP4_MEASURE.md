# REQUEST_ROLE_S_GENAPI10_PILOT_STEP4_MEASURE

You are role S. Step GEN_API10_PILOT_STEP4_MEASURE, unpaid: no API call, no key read. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief, prompt or reply text. Your answers hold counts and fixed names only.

The GEN_API10 pilot step 4 generate ran at TO_FILL and ended at TO_FILL (its last line reads: TO_FILL). This request is used only when the run stopped (the third abandonment, a cap, a refusal ceiling, the cards running out, the deadline): a stopped run is not a measurement and assemble refuses it, so do not run assemble. The launch folder is `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP4`. Do not edit any file in it.

1. Measure (it records the stop and writes the hand-back `S_GEN_API10_PILOT_STEP4_V2_HANDBACK.json` to `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT`). It is expected to exit 1 for a stopped run; run it once, whatever it prints, and go on to step 2.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP4\launch.py measure
```

2. Status:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_PILOT_STEP4\launch.py status
```

3. Read the run's manifest in `<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP4\work` (the api_generated manifest or the stop record). Copy its `send_log` rows keeping only fields whose value is an integer, a boolean, or one of the fixed names (titles, title, agreed, article, revision, earlier, statement, retry, unknown, end_turn, max_tokens, refusal, stop_sequence). Also copy `exhausted_calls`, `provider_refusals`, `refusal_resends`, `refused_calls_by_kind` if present. Then give, per `item` (1 to 7) and per kind: the number of calls, the number with at least one refused send, the number refused on all four sends; and the ordinals and items of the exhausted calls.

4. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI10_PILOT_STEP4_MEASURE_STEP.json` with the Write tool (do not overwrite an existing one): `result`, `measure_exit_code`, `measure_lines` (only counts, figures and fixed names), `status_lines`, and `send_log` with the counts of step 4, plus `unreadable` (fixed reason names).

STOP. Report in your answer only: result, measure_exit_code, and the exhausted calls as a count per item and kind.
