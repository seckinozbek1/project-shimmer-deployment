# Ontology relations mode amendment: draft for the operator (29 November 2026)

DRAFTED, NOT RATIFIED, NOT APPENDED. No agent applies it. It enters `config/constitution.json`
only through `scripts/constitution_guard.py` on the verified no-gap path (INFRA-029 tripwire,
INFRA-043 `verify_amendment_append`), one amendment in one write, after the operator's own line
below, with his words and time written into `approval`.

Sources: D-765 (Seckin, 19 November 2026 08:37, C5 draft 1 ratified in a narrowed form, never
appended); the operator's request of 29 November 2026 14:48 ("Bir kere yapalım da tekrar olup
olmayacağını düşünürüz."); `lane/v105-ontology-integ` `132d8b9b` (`config/ontology_runtime.json`,
`scripts/ontology_runtime.py`, `docs/loop/stages/V105_ONTOLOGY_INTEG.md`,
`docs/ONTOLOGY_ROUTING_DELTA_DRAFT.md`); the design `docs/loop/stages/V105_GNN_ONTOLOGY_DESIGN.md`
(`lane/v105-gnn-design` `bd430950`).

## The id: INFRA-058, and the order it needs

- The lead tip's `config/constitution.json` holds 40 amendments, INFRA-017 to INFRA-056.
- INFRA-057 is already taken: it was ratified (D-782, Seckin 19 November 2026 13:33 to 13:36) and
  appended on `lane/n2-table-authority` (`f4c3359d`, the JUDGE comparison form), held there for the
  grouped re-seal and not yet merged into the lead tip. No branch holds INFRA-058 or later.
- So this draft carries **INFRA-058**. The guard allows only `prior_max + 1`, so INFRA-058 can be
  appended only on a tree that already holds INFRA-057: after `lane/n2-table-authority`'s
  constitution reaches the branch it is appended on. Appended on the lead tip as it stands, the guard
  would refuse it as a gap; renumbering it to INFRA-057 would collide with the N2 amendment at the
  merge. If the N2 amendment is ever dropped instead of merged, this id moves to the next free one
  at that time.

## The amendment, exactly as it would be appended

The four values in angle brackets are filled at the append from the operator's own answer and the
decision that records it; nothing else changes.

```json
{
  "id": "INFRA-058",
  "created": "<the append date, YYYY-MM-DD>",
  "kind": "ontology_routing_measurement",
  "title": "Relations mode, measurement only: a run-scoped graph of the document under review may propose passage pairs beside the embedding ranker in the passage pair step, behind one switch, off by default; gnn mode stays refused; adoption needs the operator's separate word",
  "genesis_part": "X",
  "operator_approved": true,
  "approval": {
    "date": "<the date of his answer>",
    "by": "operator",
    "words": "<his line, verbatim, with its time>",
    "asked": "The lead's question of 29 November 2026 (docs/loop/stages/drafts/ONTOLOGY_RELATIONS_AMENDMENT_DRAFT_20261129.md): append C5 draft 1 as D-765 ratified it on 19 November 2026 08:37 (measurement only, no route to the roles, default off, adoption by his separate word), narrowed further to relations mode and the passage pair step, so that the run he asked for on 29 November 2026 14:48 (once with the graph, once without) can be made.",
    "channel": "<chat or SUPERVISOR_INBOX, with date and time +0300, and who relayed it>",
    "authorization": {
      "date": "<the date of his answer>",
      "by": "operator",
      "words": "<his line, verbatim>",
      "recorded_in": "docs/loop/DECISIONS.md D-765 (the ratification of C5 draft 1, narrowed) and <the decision id recording this append>",
      "what": "the operator's answer, which is also the instruction: the loop appends this one amendment through scripts/constitution_guard.py on the verified no-gap path, after INFRA-057 is on the same tree; the switch, the proposer and their checks are built and landed before the append and ship off, and relations mode is refused at boot without this amendment"
    }
  },
  "change": {
    "switch": "config/ontology_runtime.json (schema ontology-runtime-v1), read at call time by scripts/ontology_runtime.py, is the one switch. It ships mode off with consumers empty, and off is the review exactly as before this amendment. The operator alone sets it. Relations mode needs delta_id INFRA-058 and consumers naming passage_pair_step; it needs no frozen version, because it reads no trained weights. A file the switch cannot read, an unknown key, a mode outside modes_allowed or a consumer this amendment does not name stops the run at boot before any model call (exit 9, the INST-SWITCH-A form). The switch never ratifies anything and no agent writes it.",
    "modes_allowed": ["relations"],
    "gnn_mode": "Refused. mode gnn stays refused at boot even with delta_id INFRA-058: this amendment allows no trained weights, no frozen version under ontology/versions/ and no GNN ranking inside a review. A GNN run needs its own amendment.",
    "consumer": "passage_pair_step only: the passage pair step of scripts/passage_pairs.py, the one step that may join passages of two units (INFRA-047). No other step, phase or agent is given anything from the graph.",
    "graph": "For the document under review only, Python builds a graph in memory during the run: its nodes are the document's units and passages as pairing_map.split_units and passage_pairs.document_passages give them; its edges are structural only, the heading tree (parent, child and sibling units) and the cross-references scripts/relation_extract.py reads under the operator-declared patterns of config/relation_patterns.json. No edge comes from a word list or a meaning decision (WORDS-A, check 174); no domain vocabulary is in its code. Nothing learned enters it. It is never written to disk outside the run's own audit records and is discarded at run end.",
    "proposal": "The graph proposes unit pairs ranked by fewest edges between them, ties in document order; for each proposed unit pair, the passage pair is the best pair of one passage from each unit by the same similarity the embedding ranker uses (passage_pairs.propose over those two units' passages). The judged set per document stays within the unchanged limit of config/passage_pairs.json (40): at most graph_pairs of those places (a whole number declared in config/ontology_runtime.json before any measurement, recorded in the run) go to graph proposals not already among the embedding ranker's pairs, and the rest are the ranker's best in its own order. With the switch off, or the graph proposing nothing, the set is the ranker's 40 exactly as today.",
    "marking": "Every judged pair records proposed_by: embedding, graph or both, on its pairing row and in the run's audit file audit/ontology_runtime.json, with the ranker's score and the graph distance beside it. Reply records stay exactly as REPLIES-A writes them, inside the backend functions, with no new field. proposed_by is never shown to the model: the prompt holds the two passages under the unchanged template and answers of config/passage_pairs.json, nothing else.",
    "unchanged_downstream": "The judge, the both-orders rule, the decision form and its threshold family, the quote checks, the INFRA-046, INFRA-047 and INFRA-055 refusals and verdicts, the honest-output marking and the never-promoted status of model-written records are unchanged. A pair proposed by the graph is held to exactly what a ranker pair is held to.",
    "roles": "No route to the roles. No agent's contract changes; no ontology identifier, provenance, score, earlier version or recorded conflict answer reaches any prompt. The context route of the earlier combined draft (docs/ONTOLOGY_ROUTING_DELTA_DRAFT.md, withdrawn by D-765) is not allowed here.",
    "stores": "In either mode the review reads nothing from ontology/stores/ or ontology/versions/: the graph is built from the document under review alone, and the switch, the proposer and the passage pair step open no store. The run-end ontology capture and graph rebuild run as today, after the findings are made, the same on both arms, so they can change no pair or finding of the run they end; both arms start from the same store state. The measurement places no file under input/external_rules/, so the external-rule path loads nothing and opens no store, as in every installation today. ontology_pairs.train and every other training entry is never called from a run (check 64). audit/ontology_runtime.json records the mode, consumers, graph_pairs and the counts of judged pairs by proposed_by.",
    "measurement": "Measurement only: the same development items run once with the switch off and once in relations mode, on one machine type, on Lambda as loop launches under the budget guard (never the laptop, never the gate's claim set or a sealed or held-out item), with the bar and its counts written before any figure is read, the difference attributed to the pair proposals alone (FACTORS-A), and located contradictions, refusals, silent pairs and clean-twin false positives reported per arm and per proposed_by.",
    "adoption": "Not adopted. However the measurement turns out, the shipped value stays off and the review keeps the embedding ranker alone. Turning relations mode on by default, naming another consumer, or any GNN use needs the operator's separate word, and a change to governed structure beyond this text needs its own amendment.",
    "scope": "Extends governed inter-agent structure by append only: one switch value (relations) and one consumer (the passage pair step) for measurement. No seed law, existing amendment, agent, contract, relation, field or verdict is modified. LAW-IV, INFRA-029 and INFRA-041 apply unchanged."
  },
  "reason": "D-765 (Seckin, 19 November 2026 08:37): C5 draft 1, the routing of the ontology into a review, ratified for measurement only with no route to the roles, default off and adoption by his separate word; never appended, so the switch has refused every mode but off. On 29 November 2026 14:48 he asked to build, once, a path where the review reads the graph and to run it with and without (\"Bir kere yapalım da tekrar olup olmayacağını düşünürüz.\"). Routing graph proposals into a review step changes what a role is shown, which is governed structure (V105_GNN_ONTOLOGY_DESIGN.md conflict C3); relations mode on the passage pair step is the smallest such path, needing no trained weights and no store.",
  "note": "Append-only DELTA (allowed by the INFRA-029 amendment tripwire, verified by the INFRA-043 no-gap path; no seed law or existing amendment modified or deleted). Narrower than D-765 on two points, by the plan of 29 November: gnn mode stays refused and only the passage pair step is a consumer. Drafted in docs/loop/stages/drafts/ONTOLOGY_RELATIONS_AMENDMENT_DRAFT_20261129.md. The switch, proposer and checks are built and landed before the append, shipped off; until this amendment is appended relations mode is refused at boot. They change the bound runtime tree (scripts/, config/) and no controller file, so every bundle sealed after the landing is sealed on that tree. The text asks the least bound change: the proposer sits inside passage_pairs.prepare and proposed_by in the rows passage_pairs.review returns, so _passage_pair_review keeps its pinned hash; the run-end capture runs as today, so _ontology_run_end keeps its pinned hash (both pinned in benchmark/fixtures/topology_reference_contract.json and multi_round_baseline_contract.json); reply records and the backend functions that write them are unchanged; the boot refusal is the one start-up hook, placed where main keeps its hash if it can be, else recorded as a reference amendment of main in both contracts."
}
```

## Plain English summary

This amendment lets the operator run one measurement. When he sets a single switch to "relations",
Python draws a temporary map of the document under review (which sections sit under which headings,
and which sections refer to each other) and uses it to suggest some of the passage pairs the review
already checks for contradictions. The total number of pairs checked stays at 40; the model is asked
the same question about each pair and never sees where a pair came from, and each pair is labelled
in the records as suggested by the embedding ranker, the map, or both. The map lives only in the run,
the review reads nothing from the stored ontology (the usual end-of-run capture still happens, after the
findings, the same with and without the map), nothing learned is used, and no agent is shown anything
new. The code is built and shipped switched off before the amendment is added, and the switch refuses
"relations" until it is. The trained graph model (gnn mode) stays refused, and the operator decides separately, after seeing the figures, whether it ever becomes the default.

## Türkçe özet (Seçkin için)

Bu değişiklik, gözden geçirilen belgenin bölümlerinden ve birbirine yaptıkları atıflardan yalnız o
çalışma için bir harita çıkarılmasına ve bu haritanın, çelişki aranan pasaj çiftlerinin bir kısmını
önermesine izin verir. Kontrol edilen çift sayısı yine en çok 40'tır, modele aynı soru sorulur ve
model bir çiftin nereden geldiğini görmez; her çiftin kayıtta hangi yöntemle önerildiği yazılır.
Ayar varsayılan olarak kapalıdır, yalnız sizin açtığınız bir ölçüm için kullanılır ve aynı belgeler
bir kez haritalı, bir kez haritasız çalıştırılır. Eğitilmiş grafik modeli (gnn) kullanılamaz,
inceleme kayıtlı ontolojiden hiçbir şey okumaz (çalışma sonundaki olağan kayıt, bulgulardan sonra,
haritalı ve haritasız çalışmada aynı biçimde yapılmaya devam eder) ve hiçbir ajana yeni bilgi
gösterilmez. Kod bu değişiklik eklenmeden önce kapalı olarak hazırlanır; değişiklik eklenene kadar
ilişki modu açılışta reddedilir.
Sonuç ne çıkarsa çıksın ayar kapalı kalır; kalıcı olarak açılması için ayrıca sizin onayınız gerekir.

## The one line he would answer

> INFRA-058 evet: ilişki modu yalnız ölçüm için, taslaktaki gibi eklensin.

A refusal or a change needs no form: any other answer leaves the switch refusing every mode but off.
