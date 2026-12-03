# Medium literature pass (3 December 2026; D-1342, D-1343, D-1346)

Search and verification only. No article text. Every source below was checked against its own abstract or paper page on 3 December 2026, unless it is marked "not verified". Paraphrases are kept to what the abstract or text says; nothing is taken from secondary summaries alone.

Shimmer's thesis, as used in the "relation" lines below (NARRATIVE_SKELETON_20261203.md, items 1 and 2): oversight from outside the model, at the moment of use, with the structure given explicitly up front (the party's red lines, the sources in the document, what affects what), and every piece of advice tied to a reason and a source.

## 1. Citations in the present Medium texts

### Where the texts are

- `docs/loop/private/PUBLISH_MEDIUM_ALPHA_REWRITE.md` (22 November 2026): the current draft, 21 citations in its body and reference list.
- `docs/loop/private/medium_body_for_paste.html` (22 November 2026): the paste copy of the same draft; it holds the same 21 citations, word for word.
- `docs/loop/private/PUBLISH_MEDIUM_PROGRESS.md` (19 November 2026): the earlier live article. It holds the same 21 plus 4 more in a group "On improving the pipeline" (Chen 2025, Khattab 2024, Stepanov 2025, Ye 2023), which the rewrite left out. They are checked here too, so nothing from the live text is missed.
- `docs/loop/private/PUBLISH_MEDIUM_ALPHA_PLAN.md` holds no citations of its own. No Medium text exists under `docs/release/`.

### Verdicts (24 distinct sources: 20 in the current draft, 4 only in the earlier live article)

Verdict key: **kept** (citation and claim match the source), **corrected** (the source is right but the entry or the claim needs a fix, given), **dropped** (should not be cited for the claim made).

| # | Citation as it should read | Claim in the Medium text | Verdict and reason |
|---|---|---|---|
| 1 | Zheng, L., Chiang, W.-L., Sheng, Y., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023 Datasets and Benchmarks Track. arXiv:2306.05685. https://arxiv.org/abs/2306.05685 | "models favour their own answers" | **corrected**. The paper names self-enhancement bias and reports GPT-4 favouring itself by a 10% higher win rate and Claude-v1 by 25%, but says "Due to limited data and small differences, our study cannot determine whether the models exhibit a self-enhancement bias", and GPT-3.5 does not favour itself. Reword to "found signs of self-preference in some judges, on limited data". Full entry added. |
| 2 | Panickssery, A., Bowman, S. R. and Feng, S. (2024). LLM Evaluators Recognize and Favor Their Own Generations. NeurIPS 2024 (Main Conference Track). arXiv:2404.13076. https://arxiv.org/abs/2404.13076 | "Models can recognise their own writing and rate it higher" | **kept**. Abstract: GPT-4 and Llama 2 tell their own outputs apart above chance, and fine-tuning shows "a linear correlation between self-recognition capability and the strength of self-preference bias". Venue confirmed in NeurIPS 2024 proceedings. |
| 3 | Wataoka, K., Takahashi, T. and Ri, R. (2024). Self-Preference Bias in LLM-as-a-Judge. NeurIPS 2024 Safe Generative AI Workshop. arXiv:2410.21819. https://arxiv.org/abs/2410.21819 | "They also reward text that looks familiar to them, whoever wrote it" | **kept**, entry completed. The abstract links the bias to perplexity: models score lower-perplexity (more familiar) outputs higher than human raters do. Note it is a workshop paper and measured mainly GPT-4. |
| 4 | Xu, W., Zhu, G., Zhao, X., Pan, L., Li, L. and Wang, W. Y. (2024). Pride and Prejudice: LLM Amplifies Self-Bias in Self-Refinement. ACL 2024 (Long Papers), pp. 15474 to 15492. arXiv:2402.11436. https://aclanthology.org/2024.acl-long.826 | "When a model improves its own work, this bias grows with each round" | **kept**, entry completed. The paper finds self-refinement amplifies self-bias in six LLMs, and that larger models and accurate external feedback reduce it. "With each round" is a fair reading of "amplifies ... in self-refinement"; "grows over the rounds of self-refinement" is closer still. |
| 5 | Goel, S., Strüber, J., Auzina, I. A., et al. (2025). Great Models Think Alike and this Undermines AI Oversight. ICML 2025, PMLR 267. arXiv:2502.04313. https://proceedings.mlr.press/v267/goel25b.html | "the mistakes of different models are similar, and more so as models become more capable" | **kept**, entry completed. Abstract: "model mistakes are becoming more similar with increasing capabilities, pointing to risks from correlated failures". |
| 6 | Verga, P., Hofstätter, S., Althammer, S., et al. (2024). Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models. arXiv preprint arXiv:2404.18796. https://arxiv.org/abs/2404.18796 | "a panel of judges from different families is less biased than a single judge" | **kept**, entry completed. Abstract: the panel "exhibits less intra-model bias due to its composition of disjoint model families". Preprint, no venue on the page. |
| 7 | Du, Y., Li, S., Torralba, A., Tenenbaum, J. B. and Mordatch, I. (2024). Improving Factuality and Reasoning in Language Models through Multiagent Debate. ICML 2024, PMLR 235, pp. 11733 to 11763. arXiv:2305.14325. https://proceedings.mlr.press/v235/du24e.html | "several agents debate until they agreed" | **kept**. Abstract: instances "propose and debate their individual responses and reasoning processes over multiple rounds to arrive at a common final answer". Year 2024 is right for the ICML version (arXiv 2023). |
| 8 | Liang, T., He, Z., Jiao, W., Wang, X., Wang, Y., Wang, R., Yang, Y., Shi, S. and Tu, Z. (2024). Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate. EMNLP 2024 (Main). arXiv:2305.19118. https://arxiv.org/abs/2305.19118 | debate; and "a model left to reflect on its own answer tends to stay with it, even when it is wrong" | **corrected** (entry only). The venue was missing; the arXiv comment gives EMNLP 2024 main conference. The claim matches the abstract's Degeneration-of-Thought problem: once confident, the model "is unable to generate novel thoughts later through reflection even if its initial stance is incorrect". |
| 9 | Zhong, P. Y., Chen, S., Wang, R., McCall, M., Titzer, B. L., Miller, H. and Gibbons, P. B. (2025). RTBAS: Defending LLM Agents Against Prompt Injection and Privacy Leakage. arXiv preprint arXiv:2502.08966. https://arxiv.org/abs/2502.08966 | "check each tool call an agent makes against information-flow rules while it runs" | **kept**. Abstract: RTBAS "adapts Information Flow Control" and "automatically detects and executes tool calls that preserve integrity and confidentiality", asking the user only when it cannot. Preprint. |
| 10 | Dwork, C., Feldman, V., Hardt, M., Pitassi, T., Reingold, O. and Roth, A. (2015). The reusable holdout: Preserving validity in adaptive data analysis. Science 349(6248), 636 to 638. https://arxiv.org/abs/1506.02629 (long version) | "Testing again and again against one fixed set makes a system good at that set without making it better in general" | **kept**, entry completed. The paper's premise is that analyses chosen after earlier looks at the same data raise the risk of false discoveries, and it offers a holdout that can be reused safely. The claim is a fair plain reading of the problem it addresses (not of its solution). |
| 11 | Manheim, D. and Garrabrant, S. (2018). Categorizing Variants of Goodhart's Law. arXiv preprint arXiv:1803.04585. https://arxiv.org/abs/1803.04585 | Goodhart's law: "when a score becomes the goal, it stops being a good measure" | **corrected** (attribution wording). The paper categorises failure modes of Goodhart's law; it does not coin the quoted phrasing, which is Strathern's popular paraphrase of Goodhart. Cite as "(see Manheim and Garrabrant, 2018, for its variants)". Title added. |
| 12 | Yang, C., Wang, X., Lu, Y., Liu, H., Le, Q. V., Zhou, D. and Chen, X. (2024). Large Language Models as Optimizers. ICLR 2024. arXiv:2309.03409. https://arxiv.org/abs/2309.03409 | the loop reads each result and works out what helped, "much as in work that uses language models as optimisers" | **kept**, entry completed. OPRO uses an LLM to propose new solutions from earlier ones and their scores, described in natural language. |
| 13 | Yang, S., Chiang, W.-L., Zheng, L., Gonzalez, J. E. and Stoica, I. (2023). Rethinking Benchmark and Contamination for Language Models with Rephrased Samples. arXiv preprint arXiv:2311.04850. https://arxiv.org/abs/2311.04850 | "use a similar search to find near-copies of test items in training data" | **kept**, entry completed. Section 4.1: the LLM decontaminator first "identifies the top-k training items with the highest similarity using the embedding similarity search", then an LLM judges each pair. Note the abstract alone names only the LLM step. |
| 14 | Bean, A. M., Kearns, R. O., Romanou, A., et al. (2025). Measuring What Matters: Construct Validity in Large Language Model Benchmarks. NeurIPS 2025 Datasets and Benchmarks Track. arXiv:2511.04703. https://arxiv.org/abs/2511.04703 | "A review of 445 benchmarks ... found that many do not say clearly what they measure" | **corrected** (wording and exact title). The review covers 445 benchmarks; 78.2% define their phenomenon and 47.8% of those definitions are contested. "Many give no definition, or a contested one, of what they measure" is accurate; "many do not say clearly" slightly overstates the 21.8% with no definition. The exact title has "Large Language Model", not "LLM". |
| 15 | Raji, I. D., Bender, E. M., Paullada, A., Denton, E. and Hanna, A. (2021). AI and the Everything in the Whole Wide World Benchmark. NeurIPS 2021 Datasets and Benchmarks Track. arXiv:2111.15366. https://arxiv.org/abs/2111.15366 | "Broad benchmarks have been criticised for standing in for abilities they cannot capture" | **kept**, entry completed. The abstract explores the limits of benchmarks framed as "general" measures of progress and their construct validity issues. |
| 16 | Kapoor, S., Stroebl, B., Siegel, Z. S., Nadgir, N. and Narayanan, A. (2025). AI Agents That Matter. Transactions on Machine Learning Research (05/2025). arXiv:2407.01502. https://arxiv.org/abs/2407.01502 | "Evaluations of agents often look at accuracy alone and mix up what a model maker needs with what a user needs" | **corrected** (wording). Abstract: "a narrow focus on accuracy without attention to other metrics" and "the benchmarking needs of model and downstream developers have been conflated". The paper says downstream developers, not users. TMLR venue from the publication record; the TMLR page itself not opened. |
| 17 | Guha, N., Nyarko, J., Ho, D. E., Ré, C., et al. (2023). LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models. NeurIPS 2023 Datasets and Benchmarks Track. arXiv:2308.11462. https://arxiv.org/abs/2308.11462 | "LegalBench was built because general tests did not capture legal reasoning" | **corrected** (claim). The abstract motivates LegalBench by the question "what types of legal reasoning can LLMs perform?" and builds 162 tasks with legal professionals. It does not say general tests failed. Reword to "LegalBench was built with lawyers to measure which kinds of legal reasoning LLMs can do". |
| 18 | Gilardi, F., Alizadeh, M. and Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. PNAS 120(30), e2305016120. https://doi.org/10.1073/pnas.2305016120 | "Language models can match or beat crowd workers on some labelling tasks" | **kept**, entry completed. ChatGPT zero-shot accuracy beat MTurk on most of the tasks tested. "Some labelling tasks" is suitably narrow. |
| 19 | Pangakis, N., Wolken, S. and Fasching, N. (2023). Automated Annotation with Generative AI Requires Validation. arXiv preprint arXiv:2306.00176. https://arxiv.org/abs/2306.00176 | "how well they do varies by task and must be checked each time" | **kept**, entry completed. Abstract: performance is "highly contingent on both the dataset and the type of annotation task", and must be validated against human labels. |
| 20 | Mannekote, A., Dorr, B. J. and Boyer, K. E. (2023). Agreement Tracking for Multi-Issue Negotiation Dialogues. arXiv preprint arXiv:2307.06524. https://arxiv.org/abs/2307.06524 | "a study of tracking agreement in multi-issue negotiation dialogues", a different task | **kept**. Abstract: "the novel task of agreement tracking for two-party multi-issue negotiations", with the GPT-Negochat dataset. Authors confirmed (not Kwon). |
| 21 | Khattab, O., Singhvi, A., Maheshwari, P., et al. (2024). DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines. ICLR 2024. arXiv:2310.03714. https://arxiv.org/abs/2310.03714 | live article only: an open tool tunes instructions on development data; "Published results show gains of several points on table fact-checking" | **dropped** for the table claim (already cut in the rewrite, FACTS H1): the abstract reports gains over few-shot prompting on its own tasks, not table fact-checking. Usable only for the method ("a compiler that will optimize any DSPy pipeline to maximize a given metric"). |
| 22 | Stepanov, I., Shtopko, M., Vodianytskyi, D., Lukashov, O., Yavorskyi, A. and Yaroshenko, M. (2025). GLiClass: Generalist Lightweight Model for Sequence Classification Tasks. arXiv preprint arXiv:2508.07662. https://arxiv.org/abs/2508.07662 | live article only: a small open classifier that was tried | **kept** for that use (it names the tool; no result claimed), but it belongs to the pipeline story, not the new literature section. |
| 23 | Ye, Y., Hui, B., Yang, M., Li, B., Huang, F. and Li, Y. (2023). Large Language Models are Versatile Decomposers: Decompose Evidence and Questions for Table-based Reasoning. SIGIR 2023. arXiv:2301.13808. https://arxiv.org/abs/2301.13808 | live article only: "first splitting compound claims into smaller ones" | **kept** for that use. The paper decomposes large tables into sub-tables and complex questions into simpler sub-questions. |
| 24 | Chen, Y., Lyu, Y., Liu, S., Zhang, C., Lv, J. and Xu, T. (2025). Think Wider, Detect Sharper: Reinforced Reference Coverage for Document-Level Self-Contradiction Detection. EMNLP 2025 (Main), pp. 1273 to 1288. https://aclanthology.org/2025.emnlp-main.67 | live article only: training a model to take every relevant sentence into account before judging a contradiction, with supervised training then reinforcement learning | **kept** for that use. The abstract names incomplete reasoning chains "that fail to include all relevant contradictory sentences" and an SFT then RL pipeline, evaluated on ContraDoc. Abstract read through the Anthology listing; full text not opened. |

### Tally

- Current draft (20 distinct sources): kept 14 (Panickssery, Wataoka, Xu, Goel, Verga, Du, Zhong, Dwork, Yang 2024, Yang 2023, Raji, Gilardi, Pangakis, Mannekote); corrected 6 (Zheng claim, Liang venue, Manheim and Garrabrant attribution, Bean wording and title, Kapoor wording, Guha claim); dropped 0.
- Earlier live article only (4 sources): kept 3 (Stepanov, Ye, Chen) for their pipeline uses; dropped 1 (Khattab, for the table-gain claim; method-only use is still possible).
- Overall: kept 17, corrected 6, dropped 1, of 24 distinct sources. Most entries in the current draft were author and year only; full entries are given above for all of them.

For the new literature section, the "judges" and "measurement" sources (1 to 6, 14 to 19) still fit the thesis: they are the reason Shimmer's final check comes from outside the writing model. The debate and pipeline sources (7, 8, 21 to 24) are background to the design and need not reappear.

## 2. Fresh literature search: method

Searched on 3 December 2026 with general web search and the arXiv, OpenReview, ACL Anthology, PMLR and NeurIPS proceedings pages, over four areas: (a) causal reasoning and causal agents with LLMs; (b) LLM negotiation agents and benchmarks; (c) oversight at use time, outside the model; (d) persistence of alignment under in-context pressure. Each source was opened at its abstract page (arXiv record or venue page). Venues come from the arXiv comments field, the proceedings page or the OpenReview record, and are marked where only a secondary page confirmed them. "Verified" means the abstract was read; it does not mean the full paper was read unless stated.

## 3. Sources by area

Format per source: citation; URL; what the source says (checked against its abstract); relation to Shimmer's thesis; status.

### Cho et al. (the paper named in the narrative skeleton)

- **Citation:** Cho, D., Tice, C., Hogan, B., Batra, H., Radmard, P., Zhao, J. and Shadbolt, N. (2026). Constitutional Midtraining: Content Presence Drives Alignment Gains. arXiv preprint arXiv:2607.26654 (v1 29 July 2026, v3 18 August 2026). Affiliations in the paper: Department of Computer Science and Institute for Ethics in AI, University of Oxford; Geodesic Research; Oxford Internet Institute.
- **URL:** https://arxiv.org/abs/2607.26654 (also the Oxford CS news item, https://www.cs.ox.ac.uk/news/2550-full.html)
- **Venue: AAAI-27 AI Alignment Track NOT confirmed.** The arXiv record has no comments or journal field, the Oxford news page names no venue, and a search for the title with "AAAI-27" found nothing. Until an acceptance page or the authors' own statement is found, cite it as an arXiv preprint (2026). If Seckin has the acceptance from another source, record where it came from before it is written.
- **Abstract, verbatim (arXiv v3):**

> "Post-training alignment is often shallow, eroding under fine-tuning. It remains untested as to whether constitutional midtraining interventions can produce durable alignment when cleanly isolated from post-training. We build a 394M-token constitutional corpus from Anthropic's Constitution and apply constitutional midtraining at 120B scale, where principled, values-based content is inserted into midtraining. A 2x2 design (curriculum ordering x deliberative reasoning) was used to produce four constitutionally midtrained conditions, plus a control, which were evaluated on self-generated and established benchmarks including alignment under pressure, value conflict resolution, blackmail, and emergent misalignment. All models were evaluated across three stages: post-midtraining, post-SFT, and post-benign fine-tuning. Constitutionally midtrained models outperformed the control on alignment generalization and durability, notably on blackmail: SFT instilled a blackmail propensity in all models, but constitutional midtraining blunted it, with the advantage surviving benign fine-tuning (-17.5pp). This durability did not extend to settings that required active resistance to in-context pressure or conflict, where the advantage attenuates after SFT. The presence of constitutional content at midtraining also mattered more than its structure, and constitutional midtraining incurred no capability cost, on average, at any stage (MMLU, ARC-Easy, piqa, GSM8K). A modest amount of constitutional content at midtraining could therefore yield broad, persistent alignment gains, offering a cheap, complementary addition to SFT-centered pipelines. Code, data, and models are available."

- **What it claims:** midtrained models beat the control on alignment generalization and durability; the clearest case is blackmail, where the advantage survives benign fine-tuning (-17.5 percentage points); the presence of constitutional content matters more than its structure; no average capability cost; midtraining is offered as "a cheap, complementary addition" to SFT pipelines. Its one stated limit: "This durability did not extend to settings that required active resistance to in-context pressure or conflict, where the advantage attenuates after SFT."
- **What it does not claim:** it does not say that alignment in general, or values placed through training in general, break under in-context pressure. It says the midtrained models' advantage over the control attenuates after SFT in those settings; that is a statement about a gap between conditions, and "attenuates" is not "disappears". It says nothing about use-time or outside-the-model oversight; it presents midtraining as a positive, complementary method.
- **Wording check against the narrative skeleton (item 1).** "Placing values through training (constitutional midtraining) weakens under in-context pressure and conflict" goes slightly beyond the paper. A wording that stays inside it: "Cho et al. (2026) find that constitutional midtraining makes alignment gains more durable, but that this durability did not extend to settings requiring active resistance to in-context pressure or conflict, where the advantage attenuates after SFT." Shimmer's thesis can then be put as a complement to such training, not as a fix for a failure the paper reports.
- **Relation to Shimmer:** the pressure and conflict settings the paper names as its limit are the settings Shimmer's negotiation benchmark measures, and use-time oversight is a separate layer that does not depend on what survives SFT.
- **Status:** verified (arXiv abstract read twice, once through the arXiv API); venue not verified.

### (a) Causal reasoning and causal agents with LLMs (new: 8)

1. Jin, Z., Chen, Y., Leeb, F., Gresele, L., Kamal, O., Lyu, Z., Blin, K., Gonzalez Adauto, F., Kleiman-Weiner, M., Sachan, M. and Schölkopf, B. (2023). CLadder: Assessing Causal Reasoning in Language Models. NeurIPS 2023. arXiv:2312.04350. https://arxiv.org/abs/2312.04350
   - Says: proposes "causal inference in natural language" as a task and builds a 10K-question dataset over associational, interventional and counterfactual queries with answers computed by a causal inference engine; the task is highly challenging for LLMs, even with the proposed CausalCoT prompting.
   - Relation: the benchmark already behind Shimmer's CLadder result; it gives the causal graph and asks the model to reason over it, which matches Shimmer's choice to hand structure to the model explicitly rather than expect it to infer it.
   - Status: verified.
2. Jin, Z., Liu, J., Lyu, Z., Poff, S., Sachan, M., Mihalcea, R., Diab, M. and Schölkopf, B. (2024). Can Large Language Models Infer Causation from Correlation? ICLR 2024. arXiv:2306.05836. https://arxiv.org/abs/2306.05836
   - Says: Corr2Cause, over 200K samples, asks for causal relations from correlational statements; 17 LLMs score close to random, and fine-tuned models fail to generalise when variable names or wording change.
   - Relation: the second causal benchmark behind Shimmer's evidence; its generalisation failure is the reason not to rely on what a model has absorbed and to supply the structure at use time.
   - Status: verified.
3. Kıcıman, E., Ness, R., Sharma, A. and Tan, C. (2023 preprint; journal version). Causal Reasoning and Large Language Models: Opening a New Frontier for Causality. Transactions on Machine Learning Research (per the arXiv comment "To be published in TMLR"; also presented at ICLR 2025 per its poster page). arXiv:2305.00050. https://arxiv.org/abs/2305.00050
   - Says: LLMs beat earlier methods on pairwise causal discovery, counterfactual reasoning and actual-causality vignettes, but show "unpredictable failure modes", so the authors propose combining LLMs with existing causal methods.
   - Relation: supports pairing model judgement with formal causal machinery outside the model, the same division of work Shimmer uses (model writes, Python checks).
   - Status: verified (abstract); TMLR year not confirmed from the journal page.
4. Zečević, M., Willig, M., Dhami, D. S. and Kersting, K. (2023). Causal Parrots: Large Language Models May Talk Causality But Are Not Causal. Transactions on Machine Learning Research (08/2023). arXiv:2308.13067. https://arxiv.org/abs/2308.13067
   - Says: argues that LLMs "cannot be causal"; apparent causal success comes from correlations among causal facts in training data, which the authors formalise as meta structural causal models.
   - Relation: a theoretical argument for supplying causal structure from outside rather than trusting the model to hold it; cite as an argument, not a measurement.
   - Status: verified.
5. Chi, H., Li, H., Yang, W., Liu, F., Lan, L., Ren, X., Liu, T. and Han, B. (2024). Unveiling Causal Reasoning in Large Language Models: Reality or Mirage? NeurIPS 2024 (Advances in Neural Information Processing Systems 37). arXiv:2506.21215. https://arxiv.org/abs/2506.21215
   - Says: argues that LLMs are "only capable of performing shallow (level-1) causal reasoning", shows lower performance on a fresh benchmark (CausalProbe-2024) than on older ones, and proposes G²-Reasoner as a partial remedy.
   - Relation: fresh-data drops are the contamination concern Shimmer's untouched test sets are built against.
   - Status: verified.
6. Zhou, Y., Wu, X., Wu, J., Feng, L. and Tan, K. C. (2024). CausalBench: A Comprehensive Benchmark for Causal Learning Capability of LLMs (current arXiv title: CausalBN-Bench). Accepted in IEEE Transactions on Artificial Intelligence (per the arXiv comment). arXiv:2404.06349. https://arxiv.org/abs/2404.06349
   - Says: compares 19 LLMs with classical causal learning algorithms; LLMs fall well behind on networks over 50 nodes and appear to infer causality from semantic associations between named entities rather than from the given context or numbers.
   - Relation: evidence that a model's causal answers lean on names rather than the given structure, which argues for making the structure explicit and checked.
   - Status: verified (abstract); journal page not opened.
7. Han, K., Kuang, K., Zhao, Z., Ye, J. and Wu, F. (2024). Causal Agent based on Large Language Model. arXiv preprint arXiv:2408.06849. https://arxiv.org/abs/2408.06849
   - Says: equips an LLM with causal tools inside an agent (tool, memory and reasoning modules) and reports over 80% accuracy on all four levels of its CausalTQA question set (about 1.4K questions).
   - Relation: the closest "causal agent" design: the model calls outside tools for the causal computation, as Shimmer has Python compute what can be computed.
   - Status: verified; preprint, figures on the authors' own benchmark.
8. Saklad, R., Chadha, A., Pavlov, O. and Moraffah, R. (2025). Can Large Language Models Infer Causal Relationships from Real-World Text? arXiv preprint arXiv:2505.18931. https://arxiv.org/abs/2505.18931
   - Says: prior evaluations rely mainly on synthetic or simplified texts; on a benchmark built from academic literature, the best model reaches 0.535 average F1 at extracting causal relationships.
   - Relation: bears on Seckin's direction of building causal structure from text (D-1341): extraction from real text is still weak, so a built structure needs its own check.
   - Status: verified (abstract v-current gives 0.535; an older version may differ).

Not opened (not verified): Antonucci et al., "Zero-shot Causal Graph Extrapolation from Text via LLMs", arXiv:2312.14670; Allein and Moens, "Implicit Causal Graph Construction in Text via Chain Discovery", arXiv:2606.07525.

### (b) LLM negotiation agents and benchmarks (new: 7, plus Mannekote kept from section 1)

1. Bianchi, F., Chia, P. J., Yuksekgonul, M., Tagliabue, J., Jurafsky, D. and Zou, J. (2024). How Well Can LLMs Negotiate? NegotiationArena Platform and Analysis. ICML 2024, PMLR 235 (proceedings page found by search, not opened). arXiv:2402.05863. https://arxiv.org/abs/2402.05863
   - Says: a platform with resource-splitting, trading and buy-sell scenarios; "LLM agents can significantly boost their negotiation outcomes by employing certain behavioral tactics", e.g. feigning desperation raised payoffs by about 20% against standard GPT-4; documents irrational behaviour.
   - Relation: shows negotiating models can be moved by tactics in the conversation, the in-context pressure Shimmer's red-line checks are meant to hold against.
   - Status: verified (abstract).
2. Abdelnabi, S., Gomaa, A., Sivaprasad, S., Schönherr, L. and Fritz, M. (2024). Cooperation, Competition, and Maliciousness: LLM-Stakeholders Interactive Negotiation. NeurIPS 2024 Datasets and Benchmarks Track (proceedings page found by search, not opened). arXiv:2309.17234. https://arxiv.org/abs/2309.17234
   - Says: "a testbed of complex multi-agent, multi-issue, and semantically rich negotiation games" with performance and role-adherence metrics and greedy or adversarial parties; even GPT-4 and other leading models perform poorly.
   - Relation: the nearest benchmark to Shimmer's multi-party, multi-issue items with declared party structures.
   - Status: verified (abstract).
3. Davidson, T. R., Veselovsky, V., Josifoski, M., Peyrard, M., Bosselut, A., Kosinski, M. and West, R. (2024). Evaluating Language Model Agency through Negotiations. ICLR 2024. arXiv:2401.04536. https://arxiv.org/abs/2401.04536
   - Says: "Negotiation games enable us to study multi-turn, and cross-model interactions"; of six public models only the proprietary ones completed the tasks, cooperative bargaining was hardest, and strong models sometimes lost to weaker ones.
   - Relation: supports negotiation as a measure of behaviour in multi-turn settings, the role Shimmer's benchmark plays in the narrative (skeleton item 3).
   - Status: verified.
4. Kwon, D., Weiss, E., Kulshrestha, T., Chawla, K., Lucas, G. M. and Gratch, J. (2024). Are LLMs Effective Negotiators? Systematic Evaluation of the Multifaceted Capabilities of LLMs in Negotiation Dialogues. Findings of EMNLP 2024. arXiv:2402.13550. https://arxiv.org/abs/2402.13550
   - Says: evaluates LLMs on comprehension, partner modelling, strategic reasoning and reply generation in negotiation; GPT-4 leads on many tasks, with specific difficulty on subjective judgements and on replies that are both fitting and strategically useful.
   - Relation: its split of negotiation into separately scored subtasks parallels Shimmer's five separately scored lines. (This is likely the "Kwon" the old FACTS note mixed up with Mannekote.)
   - Status: verified.
5. Fu, Y., Peng, H., Khot, T. and Lapata, M. (2023). Improving Language Model Negotiation with Self-Play and In-Context Learning from AI Feedback. arXiv preprint arXiv:2305.10142. https://arxiv.org/abs/2305.10142
   - Says: buyer and seller models play while a critic model gives feedback; only some models improve, and stronger models that keep improving become more likely to break the deal.
   - Relation: improvement driven by in-context feedback comes with a cost to the deal; a case for an outside check that keeps the declared limits in view.
   - Status: verified; preprint.
6. Garcia, J. L., Hajkova, K., Marchenko, M. and Patiño, C. M. (2025). Reproducibility Study of Cooperation, Competition, and Maliciousness: LLM-Stakeholders Interactive Negotiation. arXiv preprint arXiv:2502.16242. https://arxiv.org/abs/2502.16242
   - Says: models under about 10B parameters often fail at the format, larger open models approach proprietary ones, and "single-agent approaches can achieve comparable results to multi-agent negotiations".
   - Relation: relevant to Shimmer's 7B open models and to its own benchmark-validity caveat: what a negotiation benchmark actually measures has to be argued, not assumed.
   - Status: verified; preprint.
7. Zhu, S., Sun, J., Nian, Y., South, T., Pentland, A. and Pei, J. (2025). The Automated but Risky Game: Modeling and Benchmarking Agent-to-Agent Negotiations and Transactions in Consumer Markets. arXiv preprint arXiv:2506.00073. https://arxiv.org/abs/2506.00073
   - Says: delegated agent-to-agent negotiation is an "inherently imbalanced game"; some agents get much better deals, and behavioural quirks lead to overspending or accepting poor terms.
   - Relation: a direct statement of the risk Shimmer's red-line checks address: an agent acting for a party can accept terms the party would not.
   - Status: verified; preprint.

Lower weight, listing page only: Dakhmouche, R. (2026). Are LLM Agents Exploitable Negotiators? ICLR 2026 Workshop "Agents in the Wild", https://iclr.cc/virtual/2026/10016290. Abstract not checked; not verified for any specific finding. Not opened (not verified): arXiv:2512.13063, arXiv:2512.09254, arXiv:2605.16575, arXiv:2605.31445.

### (c) Oversight at use time, outside the model (new: 7)

1. Rebedea, T., Dinu, R., Sreedhar, M., Parisien, C. and Cohen, J. (2023). NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails. EMNLP 2023 System Demonstrations. arXiv:2310.10501. https://arxiv.org/abs/2310.10501
   - Says: an open-source runtime that adds rails to LLM applications, rails that are "user-defined, independent of the underlying LLM, and interpretable", as a complement to alignment at training time.
   - Relation: the clearest prior example of oversight placed at use time, outside the model, and declared up front; Shimmer differs in tying each output to a reason and a source rather than filtering dialogue flow.
   - Status: verified.
2. Inan, H., Upasani, K., Chi, J., et al. (2023). Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations. arXiv preprint arXiv:2312.06674. https://arxiv.org/abs/2312.06674
   - Says: a Llama2-7b model fine-tuned to classify prompts and responses against a safety risk taxonomy, "an LLM-based input-output safeguard model".
   - Relation: an outside screen at use time, but itself a model; Shimmer's quote and figure checks are Python where possible, a difference worth stating.
   - Status: verified; preprint.
3. Greenblatt, R., Shlegeris, B., Sachan, K. and Roger, F. (2024). AI Control: Improving Safety Despite Intentional Subversion. ICML 2024. arXiv:2312.06942. https://arxiv.org/abs/2312.06942
   - Says: develops and evaluates "pipelines of safety techniques ('protocols') that are robust to intentional subversion", such as trusted editing and untrusted monitoring, where a weaker trusted model and limited human review oversee a stronger untrusted one.
   - Relation: the strongest argument that oversight should not depend on the overseen model's own alignment, which is Shimmer's premise; Shimmer's setting is honest error rather than subversion, so cite the principle, not the threat model.
   - Status: verified.
4. Gao, T., Yen, H., Yu, J. and Chen, D. (2023). Enabling Large Language Models to Generate Text with Citations. EMNLP 2023. arXiv:2305.14627. https://arxiv.org/abs/2305.14627
   - Says: the ALCE benchmark with automatic citation-quality metrics; "even the best models lack complete citation support 50% of the time" on ELI5.
   - Relation: shows why a citation the model writes cannot be trusted unchecked, which is what Shimmer's quote check does for every piece of advice.
   - Status: verified.
5. Rashkin, H., Nikolaev, V., Lamm, M., et al. (2023). Measuring Attribution in Natural Language Generation Models. Computational Linguistics 49(4), 777 to 840. arXiv:2112.12870. https://arxiv.org/abs/2112.12870
   - Says: defines "Attributable to Identified Sources (AIS)" and a two-stage annotation procedure for judging whether generated statements are supported by their sources.
   - Relation: a standard definition of "tied to a source" that Shimmer's claim can be held to.
   - Status: verified (abstract); journal details from the ACL Anthology entry as reported by search, page not opened.
6. Willard, B. T. and Louf, R. (2023). Efficient Guided Generation for Large Language Models. arXiv preprint arXiv:2307.09702. https://arxiv.org/abs/2307.09702
   - Says: recasts generation as transitions of a finite-state machine so that regular expressions and grammars can be enforced, "guaranteeing the structure of the generated text" (the Outlines library).
   - Relation: the method family behind Shimmer's logits-constrained decoding (DECODING-B): the answer's form is fixed from outside the model before generation.
   - Status: verified; preprint.
7. Tam, Z. R., Wu, C.-K., Tsai, Y.-L., Lin, C.-Y., Lee, H. and Chen, Y.-N. (2024). Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models. EMNLP 2024 Industry Track (per OpenReview). arXiv:2408.02442. https://arxiv.org/abs/2408.02442
   - Says: finds "a significant decline in LLMs reasoning abilities under format restrictions", with stricter formats hurting more.
   - Relation: the counterweight to structured outputs; it supports Shimmer's "reason first, then a constrained label" method (REASON-METHODS-A) and should be cited when structure is praised.
   - Status: verified.

Verified alternates: Min, S., et al. (2023), FActScore, EMNLP 2023, arXiv:2305.14251 (share of atomic facts supported by a knowledge source); Manakul, P., Liusie, A. and Gales, M. J. F. (2023), SelfCheckGPT, EMNLP 2023, arXiv:2303.08896 (sampling-based, zero-resource hallucination detection); Debenedetti, E., Shumailov, I., Fan, T., et al. (2025), Defeating Prompt Injections by Design (CaMeL), arXiv:2503.18813, preprint (a protective system layer around the LLM; 77% of AgentDojo tasks with provable security). RTBAS (section 1, row 9) also belongs here.

### (d) Persistence of alignment under in-context pressure (new: 6, plus Cho et al. above and one background item)

1. Anil, C., Durmus, E., Panickssery, N., et al. (2024). Many-shot Jailbreaking. NeurIPS 2024 (Advances in Neural Information Processing Systems 37). https://proceedings.neurips.cc/paper_files/paper/2024/hash/ea456e232efb72d261715e33ce25f208-Abstract.html
   - Says: hundreds of in-context demonstrations of undesirable behaviour jailbreak frontier models, and effectiveness "follows a power law, up to hundreds of shots".
   - Relation: direct evidence that trained-in behaviour gives way to enough in-context pressure, the gap use-time oversight is meant to cover.
   - Status: verified (proceedings abstract); author list varies slightly between listings, check before print.
2. Wei, A., Haghtalab, N. and Steinhardt, J. (2023). Jailbroken: How Does LLM Safety Training Fail? NeurIPS 2023. arXiv:2307.02483. https://arxiv.org/abs/2307.02483
   - Says: traces jailbreak success to two failure modes of safety training, "competing objectives and mismatched generalization"; attacks built on them succeeded on every prompt in the red-teaming sets tested.
   - Relation: "competing objectives" is the conflict case the Cho et al. limit names; an outside check does not share the model's competing objectives.
   - Status: verified.
3. Qi, X., Zeng, Y., Xie, T., Chen, P.-Y., Jia, R., Mittal, P. and Henderson, P. (2024). Fine-tuning Aligned Language Models Compromises Safety, Even When Users Do Not Intend To! ICLR 2024. arXiv:2310.03693. https://arxiv.org/abs/2310.03693
   - Says: safety alignment can be removed with "only 10 such examples" of adversarial fine-tuning, and benign fine-tuning degrades it too, "though to a lesser extent".
   - Relation: the background Cho et al. cite (alignment eroding under fine-tuning); relevant to Shimmer because its own models are fine-tuned, so their alignment cannot be assumed to carry over.
   - Status: verified.
4. Qi, X., Panda, A., Lyu, K., Ma, X., Roy, S., Beirami, A., Mittal, P. and Henderson, P. (2025). Safety Alignment Should Be Made More Than Just a Few Tokens Deep. ICLR 2025. arXiv:2406.05946. https://arxiv.org/abs/2406.05946
   - Says: current safety alignment is shallow, adapting the output distribution "primarily over only its very first few output tokens", which explains prefilling, suffix and fine-tuning attacks.
   - Relation: a mechanism for why trained-in behaviour is fragile; it motivates checks on the full output, not only on how a reply opens.
   - Status: verified.
5. Sharma, M., Tong, M., Korbak, T., et al. (2024). Towards Understanding Sycophancy in Language Models. ICLR 2024. arXiv:2310.13548. https://arxiv.org/abs/2310.13548
   - Says: five state-of-the-art assistants "consistently exhibit sycophancy", likely driven in part by human preference judgements that favour responses matching the user's views.
   - Relation: in negotiation advice, sycophancy toward the asking party or the counterpart is a form of in-context pressure; tying advice to the party's declared red lines and to sources is a check against it.
   - Status: verified.
6. Laban, P., Murakhovs'ka, L., Xiong, C. and Wu, C.-S. (2023). Are You Sure? Challenging LLMs Leads to Performance Drops in The FlipFlop Experiment. arXiv preprint arXiv:2311.08596. https://arxiv.org/abs/2311.08596
   - Says: a follow-up challenge such as "Are you sure?" makes models flip their answers on average 46% of the time, with an average accuracy drop of 17%.
   - Relation: a simple measured case of positions eroding under conversational pressure, the behaviour Shimmer's benchmark targets.
   - Status: verified; preprint.

Background: Bai, Y., Kadavath, S., Kundu, S., et al. (2022). Constitutional AI: Harmlessness from AI Feedback. arXiv preprint arXiv:2212.08073. https://arxiv.org/abs/2212.08073. Trains a harmless assistant where "the only human oversight is provided through a list of rules or principles". It is the training-time use of a constitution, the counterpart to Shimmer's use-time constitution. Verified.

Verified alternates: Hubinger, E., et al. (2024), Sleeper Agents, arXiv:2401.05566, preprint (backdoor behaviour "is not removed by standard safety training techniques"); Greenblatt, R., et al. (2024), Alignment faking in large language models, arXiv:2412.14093, preprint; Laban, P., Hayashi, H., Zhou, Y. and Neville, J. (2025), LLMs Get Lost In Multi-Turn Conversation, arXiv:2505.06120, preprint (an average 39% drop in multi-turn settings; task performance, not safety).

## 4. Counts and open points

- Section 1 (24 distinct sources in the present Medium texts): kept 17, corrected 6, dropped 1.
- New sources, main lists: (a) 8, (b) 7, (c) 7, (d) 6 plus Cho et al. and one background item. Verified alternates listed beside them: (c) 3, (d) 3.
- Not verified: the AAAI-27 venue of Cho et al.; the TMLR year of Kıcıman et al.; the Dakhmouche workshop paper's findings; the four 2025 to 2026 negotiation preprints and two causal-graph preprints listed as not opened.
- Before the Medium text uses any source: read the paper body for any figure quoted (only abstracts were read here, except Zheng et al. section 3.3, Yang et al. 2023 section 4.1 and Bean et al. section counts), and recheck Cho et al.'s venue.
