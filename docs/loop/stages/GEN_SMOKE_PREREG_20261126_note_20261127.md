# Dated note on GEN_SMOKE_PREREG_20261126.md (27 November 2026, 00:3x, before any smoke step)

GEN_SMOKE_PREREG_20261126.md is FINAL and bound by its hash (b99b710c..., D-1008), so this note sits beside it and changes nothing in it.

- The stop-rule line "Staged inside one rental" is read as two launches: stage first (item 1) and stage rest (items 2 to 6), each its own bundle, both sealed in one seal job and launched one after the other. Its "Bound code" section already records this change, made before any launch. The reason: a bundle seals one prompts file, and the runner gives a replay pass no stage argument.
- The stop checks are unchanged. A sealing failure, a preflight failure or a refusal on item 1 stops the run before items 2 to 6.
- Both card digests (cards_sha256 of each stage file and folder_cards_sha256) are copied into DECISIONS from role S's build hand-back before the seal.
