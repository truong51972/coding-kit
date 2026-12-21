# Organize experiments around decisions

Start with the reader's question. A single baseline and one comparison can share a notebook. When hypotheses branch or reruns become expensive, give each research question a stable home. Follow existing project conventions and keep the required submission path intact.

## Choose the smallest layout that fits

| Scope | Use when | Reader path |
|---|---|---|
| Simple | A bounded question and inexpensive rerun | One notebook from decision through validation and limitations |
| Standard | A submission or a few related experiments | EDA, baseline, experiments, comparison, frozen evaluation. Combine adjacent steps when short |
| Research | Multiple hypotheses share a baseline, expensive runs or independent branches | Keep the standard reading path and add a registry, reusable code, versioned outputs and links to detailed investigations |

For a multi-step assignment, start with Standard. Use Research practices such as nested validation, paired error analysis or a run history independently of folder count. Retain one clear reading path even when research branches.

```text
notebooks/       # Reader path, e.g. EDA, baseline, comparison, final
experiments/     # One named notebook per question
src/             # Reused transformations, fitting, evaluation
runs/            # Saved evidence and a derived comparison table
tests/           # Split, leakage, metric and export checks
```

Combine short steps. Split a notebook only at a meaningful dependency, expensive independent stage or audience change. A title and introductory cell usually suffice. Add a directory and local README when several artifacts require navigation. Use a Python dictionary for a few settings. Move to shared configuration when variants multiply. Prefer the existing project tooling. Check [framework options](experiment-management.md) before adding automation. Use tracker-native run IDs and artifact paths when available.

## Pick a narrative

- Exploration — question, data limitations, evidence, interpretation, next hypothesis.
- Experiment — motivating failure, change, comparator, evaluation plan, results, errors, decision.
- Report — recommendation, population and data, methods, decisive evidence, limitations, action.

Adapt the order to the reader. Explain what changed after each important result. Avoid copying historical conclusions into newly trained reports without rechecking them.

## Track the decision separately from the run

Record each hypothesis in the existing tracker or use the [registry header](../assets/experiment-registry.csv) for a lightweight alternative. An experiment ID is stable across seeds, folds and grid points. The parent is the investigation that motivated this question. The baseline is the actual comparator. For example, an error audit can motivate a feature change while the original HGB remains the baseline. Never infer either relationship from numbering.

- Before fitting, record the observation, proposed change, expected mechanism, validation protocol, minimum gain and guardrails in the [design](../assets/experiment-template.yaml). Mark retrospective designs explicitly.
- Save keyed predictions and run metadata under unique run IDs. Connect the [metric table](../assets/model-comparison.csv) to the registry using config_id as the experiment ID or an explicit mapping. Keep one row per run, split, policy and metric. Leave unavailable fields blank.
- Derive numeric comparisons from saved evidence. Check duplicate IDs, unresolved references and cycles in lineage, missing runs and incompatible splits. Verify row keys before counting paired errors. Keep scientific judgments separate from computed scores. Revisit them when results change.
- Close with accepted (meets criteria), rejected (fails a criterion), inconclusive (evidence insufficient) or deferred (blocked on specific data or resources). Record the reason, evidence link and next question. Preserve negative results.

## File-based fallback

When files suffice and no tracker manages artifacts, write a fresh `runs/<experiment_id>/<run_id>/`. Often three files suffice.

- `config.json` — resolved settings, seeds, code and environment versions, input and split fingerprints, parent artifacts and decision policy.
- `metrics.json` — metric definitions or version, split, sample size, values, threshold and guardrails.
- `predictions.csv` — unique evaluation key, fold, prediction or score, decision and permitted labels or a secure reference. For repeated observations use a composite key.

Publish only completed runs. Derive the run index from saved metadata. Keep the curated experiment decisions distinct from run history. An existing CSV and script are sufficient when they meet these needs. Mark missing historical metadata as unknown. Never assign today's environment to old results.

## Notebook flow

1. State the baseline, observed failure, hypothesis, single change or planned ablations, expected mechanism and potential regression.
2. Name the data scope, split IDs, metric, minimum worthwhile gain and guardrails before training. Explain any retrospective choices.
3. Link the ordered entry points. Document inputs, environment, runtime, outputs, cache behavior and explicit rebuild command. Each stage should run in a fresh kernel with its declared prerequisites on disk.
4. Begin each notebook with the question and navigation. Let each section explain why the next calculation matters. Follow each important table or figure with its interpretation. End with keep, reject or inconclusive, the evidence and the remaining uncertainty.

## Read-only comparison

Separate viewing from rebuilding. A missing cache in view mode should explain how to rebuild and stop. Do not trigger training, assessment or CSV writes as a fallback. Verify by executing in fresh kernels and comparing artifact hashes and modification times before and after. Exercise a rebuild in a new directory and check that failure leaves earlier results intact.

Open with the recommendation and the decisive evidence. Read saved outputs without refitting, tuning or silently regenerating missing runs. Identify the producing stage for missing artifacts. Verify row keys, target definition, split membership, metric and policy compatibility before pairing. Separate incompatible protocols into different tables.

Show the baseline, candidate, paired change, variability across splits and operational consequences. For classification include errors fixed and introduced, false alarms and misses. For regression show changes in loss and tail errors. Distinguish a metric gain from a change in actions. Link detailed diagnostics from each conclusion.

Keep assessment separate from development. A development comparison must work without holdout labels. If assessment has already been published, label any retrospective section clearly and keep subsequent hypotheses separate. See [paired errors and transfer](transfer-and-errors.md).

## Moving existing work

Inventory notebooks, scripts, imports, external links, data paths, cached outputs and marking requirements. Preserve original evidence and filenames where practical. Resolve paths from the project root without changing global working directory. Update navigation and documentation. Check links, validate notebook structure and run from actual notebook directories in fresh kernels. Test expensive or destructive rebuilds separately from cached reading. Report exactly which paths were executed. Finish with [delivery checks](reporting.md).
