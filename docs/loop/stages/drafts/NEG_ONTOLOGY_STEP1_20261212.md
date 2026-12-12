# Negotiation ontology, step 1: helper fit check, core schema draft, plug-in and measurement plan

Date: 12 December 2026. Decision: D-1509 C (Seckin, 12 December 2026 12:23). Issue: #265 (reopened as normal work), related #349 and the beta note on the ontology feeding order (docs/loop/stages/AFTER_V1_PLAN.md, 2 December 2026, G-20261202-1705).
Scope: step 1 only. This is a design file. No code, no model run, no model download, no build beyond it without the owner's yes.

Standing frame (from the decision, no change here):
- The ontology is built by us. It does not learn from documents. Usage-derived growth is off. The GNN stays cancelled (D-820; ontology_runtime.json refuses `gnn` whatever delta_id says).
- Auto-Ontology and Ontology Anything are helpers only. They may propose candidate classes and relations. Nothing enters the ontology until Claude has reviewed it and the owner has approved it item by item, the same way as the rating page.
- Commercial-use licences only. No documents from restricted sources. Test-side documents never enter training or the schema.
- Where a statement below comes from memory and not from a page read today, it is marked "to verify".

## (a) Fit check of the two helpers

Both pages below were read on 12 December 2026 (README text and LICENSE file, through a page reader). No code was run or installed.

### A1. NVIDIA Auto-Ontology (upstream NVIDIA/auto-ontology; the owner's fork seckinozbek1/auto-ontology, a plain fork showing no recorded change)

| Question | Finding |
|---|---|
| Licence | Apache License 2.0. LICENSE file read: "Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES", Version 2.0, January 2004. Commercial use allowed. The fork carries the same text. |
| What it is | A governed ontology layer for text-to-SQL over structured data: it drafts business terms, tables, columns, joins, metrics and lineage from schemas, metadata and query history, then answers data questions. Experts certify the draft. |
| Fit to our material | Poor for prose. Its input is database schemas and query history, not contracts or negotiation text. It cannot propose clause, party or concession classes from documents. It could only serve as a reference for how a certify-before-use review is organised, and for its Ossie YAML import and export (a possible exchange format, not needed for step 1). |
| Local run, no private data out | Possible only with changes to the shipped defaults. Default: all four model roles (reasoning, non-reasoning, embedding, reranking) use NVIDIA-hosted models. Each role can be pointed to a self-hosted NIM or any OpenAI-compatible endpoint through environment variables (so a local server on a rented machine could be used). It does not mention LiteLLM, so the earlier #265 wording "through LiteLLM" is not confirmed. It needs Docker with Compose v2, uv, Python 3.12+, Postgres 17 with pgvector, and an NVIDIA API key at its default setting. The heavy stack is out of proportion for this job. |
| Every network call it needs or allows | (1) Model endpoints, default integrate.api.nvidia.com and ai.api.nvidia.com (private text would leave the machine; must be replaced by our own endpoint). (2) KumoRFM, optional, only if KUMO_RFM_API_URL is set; sends table rows out; leave unset. (3) HashiCorp Vault, optional; leave off. (4) The user's own source databases. (5) Setup clones two GitHub repositories and a separate evaluation repository (auto-ontology-eval) for the sample data. (6) Package installs. |
| Output format | Chat answers with SQL, steps and rows; an SSE stream from POST /api/chat/completions; ontology import and export as Apache Ossie YAML. Not a class and relation list for prose. |
| Security note from its page | Compose publishes all services on the host, including Postgres; ports 3001 and 3002 have no authentication. Trusted, firewalled machine only. |
| Verdict | Not a fit as a proposer for this ontology. Keep the fork as a reference only. Do not run it on any negotiation or document text. |

### A2. Ontology Anything

Three unrelated repositories carry this name. Only one is Apache 2.0, and that is the one assessed as "Ontology Anything (Apache 2.0)".

| Repository | Licence (LICENSE file read) | Note |
|---|---|---|
| gogoymh/ontology-anything | Apache License 2.0 (the file is the licence text with no named holder; the README states Apache-2.0 and that commercial use is allowed) | The one assessed here. |
| JayLZhou/Ontology-Anything | MIT, "Copyright (c) 2026 The ontology-anything authors" | Different project. Commercial use allowed. Kept as a named alternative below. |
| kitchen-engineer42/Anything2Ontology | not read | Different project. Not assessed. |

Findings for gogoymh/ontology-anything:

| Question | Finding |
|---|---|
| What it is | A stateless Rust command line tool, plus an HTTP and gRPC server, that turns text, tables and other files into a schema-grounded ontology with provenance. A fact is kept only if its quote is found in the cited source; failed facts go to a `held` list with a reason. A symbolic pass handles plain declarative sentences before any model call. |
| Fit to our material | Good in shape, partial in practice. Quote-checked extraction, a held list and provenance match our own quote-gate habits and the review flow. Its schema is generic and domain-neutral, so it proposes entity and relation candidates, not negotiation classes; we judge them against our core schema (part b). |
| Local run, no private data out | Not as shipped. The built-in model backend is hosted: OpenRouter (https://openrouter.ai/api/v1), default text model a hosted preview model, with two hosted fallbacks. No built-in local model backend exists; the page says one is added by implementing the `ModelProvider` Rust trait (it names Ollama and vLLM as examples). That is a code change, outside step 1. The only fully offline mode is `--offline`, which reads structured files (CSV, TSV, JSON, JSONL, YAML, TOML, XML, HTML, Markdown tables) with no model and no key; it does not read prose. |
| Every network call it needs or allows | (1) OpenRouter chat completions for prose, images, audio, video (needs OPENROUTER_API_KEY). (2) OpenRouter Decisions API (/api/alpha/decisions) with a decision model; can be switched off (`decisions_enabled = false` or OPENROUTER_DECISION_MODEL=off). (3) Fetching a URL given to `extract` (up to 512 MB); never give it a URL. (4) `cargo install --git` or release download from GitHub, and an optional plugin install. (5) The `serve` command opens inbound ports 8080 (HTTP) and 50051 (gRPC) plus /metrics; bind to loopback only. Its page lists no other outbound call and no telemetry (not independently verified). Video needs ffmpeg. |
| Output format | Default `property_graph` JSON (meta, schema, entities, relations, proposed extensions). Also JSON-LD, Turtle, Neo4j CSV, GraphML, Mermaid, and `auto_ontology_mcp` JSON. Every format carries provenance (source hash, strategy, models used, the check that accepted each fact). |
| Cost to make it safe | One small code step (a local `ModelProvider`) or a wrapper that serves a local OpenAI-compatible model behind an OpenRouter-shaped address on loopback. Both are builds, and so need the owner's yes first. |
| Verdict | Usable as a candidate proposer after one local-backend step, on rented machines or the laptop with the network blocked except loopback. Until then it may run only in `--offline` mode on structured public files. |

### A3. Alternative to note, not adopted

JayLZhou/Ontology-Anything (MIT, commercial use allowed) accepts any OpenAI-compatible endpoint (local vLLM, Ollama, LM Studio), has a no-model mode, a record and replay mode, and a quote check followed by a required human approval. It would run locally with no code change, but it targets business policies and spreadsheets and its pipeline is built for executable rule actions. It is listed so the owner can choose; no choice is made here. Licence and network claims for it come from its README and LICENSE read today; the code was not read.

### A4. Conditions for any helper run (apply to both)

1. Input is public or synthetic development material only, never test-side or locked items (t* ids), never restricted-source documents, never benchmark answer keys.
2. The model endpoint is ours on a rented machine (RunPod, through the spend guard) or a local server; the network is closed apart from loopback. Every run that costs money waits for the owner's yes (D-1442).
3. Each helper run writes a candidate file only. Nothing is written to config, constitution or ontology.
4. Output is held to the review flow in part (c).

## (b) First core schema draft

Style: small, typed, closed vocabulary of classes and relations, in JSON, owned by us (`schema: neg-ontology-core-v0`, draft). Class and relation names are neutral English; no domain vocabulary and no document content is in the schema. Domain terms of a given field come only from `config/domain_vocabulary.json`, per the standing rule.

### b1. Negotiation layer, sources

The move vocabulary follows what the agent-negotiation literature treats as the basic speech acts and protocol steps. Citations (the first three confirmed by name and subject from memory, to verify before the file is published; none was fetched today):
- FIPA, Agent Communication Language specifications (FIPA ACL message structure and communicative act library: propose, accept-proposal, reject-proposal, cfp, refuse, cancel, and others), plus FIPA Contract Net and Iterated Contract Net interaction protocols. Source of propose, accept, reject, withdraw (cancel).
- Rubinstein, A. (1982), "Perfect equilibrium in a bargaining model", Econometrica 50(1). Source of alternating offers and rounds.
- Jennings, Faratin, Lomuscio, Parsons, Wooldridge, Sierra (2001), "Automated negotiation: prospects, methods and challenges", Group Decision and Negotiation 10. Source of the party, issue, proposal, protocol, strategy decomposition.
- Faratin, Sierra, Jennings (1998), "Negotiation decision functions for autonomous agents", Robotics and Autonomous Systems 24. Source of issue, deadline and concession over time.
- Parsons, Sierra, Jennings (1998), "Agents that reason and negotiate by arguing", Journal of Logic and Computation 8; and Rahwan et al. (2003/2004), "Argumentation-based negotiation", The Knowledge Engineering Review 18. Source of counter-propose with justification, conditional offers and modify.
- Lin, Kraus, Baarslag, Jonker et al. (2014), "Genius: an integrated environment for supporting the design of generic automated negotiators", Computational Intelligence 30. Source of the issue, value, utility and bid vocabulary.
- Fisher and Ury (1981), "Getting to Yes". Source of interests versus positions and of the walk-away alternative (BATNA); used for red line and fallback vocabulary only.

Two moves have no standard ACL name and are our own re-expression: conditional accept (an accept bound to listed conditions, closest to a counter-proposal with a binding clause in the argumentation work above) and modify (change of an earlier offer's wording without a new value, closest to a revised proposal under the iterated protocols). They stay in the draft as our choice, flagged for the owner.

### b2. Legal layer, source and licence

LKIF-Core (Legal Knowledge Interchange Format core ontology of basic legal concepts; ESTRELLA project; modules top, place, mereology, time, process, role, action, expression, legal-action, legal-role, norm, plus the extended modification and rules modules). Licence found: the repository RinkeHoekstra/lkif-core states in its 23 February 2026 release notes that the ontology files now carry CC BY 4.0 and that a LICENSE file was added. The full LICENSE text was not shown by the page reader; it must be read in full before any reuse of text or files (open check E1 below). CC BY 4.0 allows commercial use with attribution.

Reuse rule: we do not import the files. We re-express a handful of concepts in our own schema (Norm, Obligation, Permission, Prohibition, Right, Power, LegalPerson, Role, LegalAction, LegalSource, TimeInterval) with our own definitions and names, and cite LKIF-Core in the schema's provenance field. If a verbatim definition is ever copied, attribution to the authors and the CC BY 4.0 notice go with it. The older papers on LKIF-Core (Hoekstra, Breuker, di Bello, Boer, 2007, "The LKIF Core ontology of basic legal concepts", workshop on legal ontologies and AI techniques) are the citation for the concepts (to verify).

### b3. Top-level classes (draft)

Negotiation layer (per negotiation, isolated):
1. `Negotiation`: one bounded exchange, with its parties, issues and rounds. Isolation unit: no edge crosses two negotiations.
2. `Party`: a negotiating side (one or several members; a coalition is a Party with member Parties). Roles: proposer, responder, mediator, observer.
3. `Issue`: a matter being decided, with a value domain and a unit where numeric.
4. `Position`: a party's stated stance on one issue at one round (value or range, wording, supporting quote).
5. `RedLine`: a limit a party declares it will not cross; bound to a party and an issue; present only when the user supplies it, per negotiation.
6. `Move`: one act by one party in one round. Subtypes: `Propose`, `CounterPropose`, `Accept`, `ConditionalAccept` (carries `Condition` items), `Reject`, `Withdraw`, `Modify`.
7. `Round`: an ordered index t within a negotiation. The ordering relation is the basis of the no-leakage rule.
8. `TextVersion`: a numbered version of a negotiated text, with its units and the Moves that changed it (links to the VERSION-CHANGES-A references).
9. `Outcome`: agreed, not agreed, withdrawn, open; per issue and overall.
10. `Condition`: a clause attached to a ConditionalAccept or a Position.

Rule layer (global, versioned, hand-curated):
11. `Rule`: a rule or constitution clause, with id, version, scope declaration and a quote anchor.
12. `Exception`: an exception or override edge between rules (`overrides`, `exempts`, `applies_only_if`), versioned with the rule it modifies.
13. `Norm` with subtypes `Obligation`, `Permission`, `Prohibition`: re-expressed from the LKIF-Core norm module where a Rule has deontic content.
14. `LegalPerson` and `Role`: re-expressed from the LKIF-Core legal-action and legal-role modules; mapped onto `Party`, never merged with it.
15. `LegalSource`: where a rule comes from (statute, clause, contract, policy).

Per-run document layer (run-scoped, discarded at job end):
16. `DefinedTerm`: a term the document defines, with its definition span, its uses, and its scope (whole document, one section).
17. `Reference`: a cross-reference between units, declared, not guessed.

Cross-cutting:
18. `Evidence`: the quote and its span id; every other class links to one or more. A node with no checked quote cannot be a snapshot node.
19. `Provenance`: who proposed it (hand, helper, with tool and version), who reviewed, who approved, when.
20. `TimeInterval`: re-expressed from LKIF-Core time (Allen relations), used for rounds, deadlines and rule validity dates.

Relations (typed, closed list, draft): `has_party`, `has_issue`, `has_round`, `stance_on`, `bounds` (RedLine to Issue), `made_by`, `occurs_in`, `follows` (Round to Round), `responds_to` (Move to Move), `changes` (Move to TextVersion unit), `supersedes` (TextVersion to TextVersion), `overrides`, `exempts`, `applies_only_if`, `defines`, `uses_term`, `refers_to`, `cites` (any to Evidence), `proposed_by`, `approved_by`.

### b4. Feeding order

Taken from the beta note of 2 December 2026 (G-20261202-1705), refined by this decision. Order is the order of build and of measurement.

1. Rules and constitution clauses: Rule nodes, Exception edges (override, exempt, applies only if), versioned. Hand-built from `config/constitution.json` structure and the declared conventions; helpers may propose Exception candidates for review. Static, hand-written, part of the snapshot.
2. Document defined terms, per run: `DefinedTerm` nodes taken from the document being reviewed, held only for that run, deleted when the job ends, never written to the snapshot, never to the backup. Also helps single-section documents, where a structural graph gives nothing (44 of 60 on the ContraDoc fresh set).
3. Prior rounds, per party: Position, Move and Outcome nodes of that negotiation only; at round t the view contains rounds before t and nothing of round t or later; no other negotiation's data. Enforced in Python by the Round ordering, tested on a fixture with a planted later-round fact that must not appear.
4. Red lines: only on the user's request, per negotiation, never kept after the job.
5. Cross-section references and past review corrections stay as in the beta note (cross-references measured on a multi-section set; corrections last and never sent out). Outside step 1; named so the order is not lost.

Design rules kept from the beta note: start with no prior knowledge for anything learned (the only prior content is the hand-written rule layer); isolation per negotiation; usage content never leaves the machine.

## (c) Plug-in, measurement and review flow

### c1. Read-only snapshot

- The ontology ships as one versioned, hash-pinned snapshot file (proposed name `ontology/snapshots/neg_core_vN.json`, with its SHA-256 recorded in the run record). It holds only the rule layer, the schema and approved class and relation entries (feeding step 1). Runs read it; no run writes to it.
- Run-scoped layers (defined terms, prior rounds, red lines) are built in memory per job from that job's own input, with the round-t cut applied in Python, and discarded at job end.
- No self-learning from documents. Usage-derived growth stays off. The GNN stays cancelled.
- Switch: the existing `config/ontology_runtime.json` has `mode` off as shipped, and its consumers list allows only `passage_pair_step`. A negotiation consumer is a new consumer, and by ONTOLOGY-RELATIONS-A and the governed-structure rule it needs an operator-ratified amendment first (agents propose, never self-apply; unknown consumers exit 9 at boot). Step 1 proposes this and applies nothing. The existing INFRA-058 draft (docs/loop/stages/drafts/ONTOLOGY_RELATIONS_AMENDMENT_DRAFT_20261129.md) is the base to extend.
- Isolation tripwire (to add with the build, not now): a check that no snapshot hash changes during a run and that no node carries a test-side id.

### c2. Measurement

- Design: the same items run with the ontology off and on (paired), one source at a time in the feeding order, so each source's effect is separate (beta note).
- Test: McNemar's test on the paired per-item correct or incorrect outcomes; report discordant counts (b, c), the exact p-value, and the direction. Per the beta note: about 200 items are needed to resolve a 10 point difference; under 50 items the result is direction only and says so.
- Pre-registration: bar, item list, arms and the single primary outcome written and committed before the first run (rules 20 and 21 as used for the graph on and off measurement, #349); factors recorded per FACTORS-A; same machine type per comparison.
- Items: development negotiation items for design; the held-out negotiation items only for the final pre-registered reading, never used to choose schema entries. Test-side documents never enter the snapshot, the schema, the helper input or any prompt used to build them.
- Cost: nothing paid in step 1. Any helper run or measurement on a rented machine carries its own cap and waits for the owner's yes.

### c3. Review flow for candidates

1. A helper run (after a local backend exists, and only with the owner's yes) writes `candidates.json`: id, proposed class or relation, source quote and span, tool and version, run id. Nothing else.
2. Python checks each candidate: quote present in its source; name not in the domain-vocabulary leak scan (checks 174 and 22); the candidate maps to a core class or is marked "new class"; no duplicate of an existing entry.
3. Claude reviews each remaining candidate and writes one line: accept, reject, or merge with entry X, with a reason, plus one concern if any. Claude's line is advice and never a decision.
4. The owner approves or rejects item by item, in the same page style as the rating page (one item, the quote, Claude's line, two buttons, a free-text note), and the answer file is the only record that admits an entry. A candidate with no owner answer stays out.
5. Approved entries are written by a verified append step into the next snapshot version with a Provenance record (proposed_by helper, reviewed by Claude, approved by owner, time); the snapshot hash changes, so a measurement names the exact version it used.
6. A rejected candidate is kept in a rejected list with its reason so it is not proposed again.

## Open checks before step 2

- E1: read the full LKIF-Core LICENSE file and one ontology header to confirm CC BY 4.0 and the attribution wording.
- E2: verify the negotiation citations in b1 against their sources before the schema file is published.
- E3: owner's choice of helper path: write a local `ModelProvider` for gogoymh/ontology-anything, or take the MIT JayLZhou project that already accepts a local endpoint, or run neither and build the schema by hand with Claude's proposals only (the schema above needs no helper).
- E4: owner's yes for the ratified consumer amendment (c1) before any code reads the snapshot.

Recommendation: build the rule layer and the negotiation layer by hand from this draft and let a helper, if any, only propose additions to it. Auto-Ontology adds nothing for prose; Ontology Anything is worth one small local-backend step only if the by-hand pass leaves gaps.
