# Attempt 4 scoring: manifest answers through reread_replies (draft note, 3 Dec 2026)

- external/s05/NEG_ATT4_LIGHT/nat4_manifest.py now writes every answers file with the bound `tools/reread_replies.py advisor` (ANSWER-FORM-A, schema neg-advisor-answers-v2), which nat2_score.read_answers already required; the v1 files of `neg_advisor.py answers/texts` were refused at part B.
- The primary scoring code (nat4_rows.py, nat2_score.py, the bound tree at 87541262) is unchanged; the smoke comparison still holds byte for byte on a v1 copy made again, and the v2 file must list the same prompts.
- No figure was read: the fix and its proof (test_nat4_manifest.py, end to end through nat2_score.read_answers) use code and invented fixtures only.
- Part A runs again in a new folder; the earlier part A folder and its outputs are kept, never reused.
