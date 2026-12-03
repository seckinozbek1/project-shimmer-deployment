# REQUEST_ROLE_S_GENLABEL2_STEP1_ITEMS

You are role S. Step GENLABEL2_STEP1_ITEMS, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief, build or reply text. Your answers hold counts, positions, item ids and digests only: never a seed, never the seed base.

GEN_LABEL2 step 1 labels the first 6 assembled items of v2dev_1 in recorded seed order (D-1091; the labelling step 1 pre-registration, DRAFT). Only you hold the cards, so you write that ordered list. The runner reads it from the run value `item_ids` (a list of ids in run_values.json beside launch.py, read at import; select keeps those items in that order and no other). You do not edit any launch folder: the lead copies your list into run_values.json.

The cards are your v2dev_1 folder `<USER_HOME>\local\shimmer-roles\S\work\keys\v2dev_1` (do not edit it). The assembled items are the build folders of the three generation runs: `<USER_HOME>\local\shimmer-roles\S\GEN_API7_PILOT\work\sets\v2dev_1`, `<USER_HOME>\local\shimmer-roles\S\GEN_API8_MAIN\work\sets\v2dev_1` and `<USER_HOME>\local\shimmer-roles\S\GEN_API9_MAIN\work\sets\v2dev_1` (do not edit them).

1. Check the folders. Each line must print True. Any other result: STOP.

```
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\work\keys\v2dev_1').is_dir())"
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API7_PILOT\work\sets\v2dev_1\build').is_dir())"
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API8_MAIN\work\sets\v2dev_1\build').is_dir())"
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API9_MAIN\work\sets\v2dev_1\build').is_dir())"
```

2. Make the list. The command reads each card's item id and seed in memory only, puts the cards in seed order, keeps those with a build folder in one of the three runs, and prints four lines: (1) the card count, the build counts of the three runs and the built total; (2) the 1-based seed-order positions of the first 6 kept; (3) their item ids as a JSON list; (4) the SHA-256 of those ids one per line, each line ended by LF (the runner's item_list_sha). Expected, from the records: 48, [2, 5, 15], 22; positions [8, 9] followed by four of 11 to 16. A different card count, build counts or total, fewer than 6 ids, or an error: STOP.

```
py -3.12 -X utf8 -c "import json,hashlib,pathlib as p; K=p.Path(r'<USER_HOME>\local\shimmer-roles\S\work\keys\v2dev_1'); D=[p.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API7_PILOT\work\sets\v2dev_1'),p.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API8_MAIN\work\sets\v2dev_1'),p.Path(r'<USER_HOME>\local\shimmer-roles\S\GEN_API9_MAIN\work\sets\v2dev_1')]; c=sorted((json.loads(f.read_text(encoding='utf-8')) for f in K.glob('*.card.json')),key=lambda x:x['seed']); n=[len(list(d.glob('build/*/build.json'))) for d in D]; b={q.parent.name for d in D for q in d.glob('build/*/build.json')}; s=[(i+1,x['item_id']) for i,x in enumerate(c) if x['item_id'] in b][:6]; ids=[v for _,v in s]; print(len(c),n,len(b)); print([k for k,_ in s]); print(json.dumps(ids)); print(hashlib.sha256(''.join(i+'\n' for i in ids).encode('utf-8')).hexdigest())"
```

3. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENLABEL2_STEP1_ITEMS.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step` (a number or null), `set` ("v2dev_1"), `cards` (the card count), `builds_by_run` (an object: `gen_api7_pilot`, `gen_api8_main`, `gen_api9_main`, each its build count), `built_total`, `positions` (the list of line 2), `item_ids` (the list of line 3, exactly as printed, in that order) and `item_ids_sha256` (line 4). Nothing else: no seed, no card or build text.

STOP. Report in your answer only: result, the step you stopped at if any, and the item_ids_sha256. Do not run select or any launch.py command.
