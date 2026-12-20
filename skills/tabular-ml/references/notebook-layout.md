# Organize experiments around decisions

Start with the reader's question. A single baseline and one comparison can share a notebook. When hypotheses branch or reruns become expensive, give each research question a stable home. Follow existing project conventions and keep the required submission path intact.

## Choose the smallest layout that fits

| Scope | Use when | Reader path |
|---|---|---|
| Simple | A bounded question and inexpensive rerun | One notebook from decision through validation and limitations |
| Standard | A submission or a few related experiments | EDA, baseline, experiments, comparison, frozen evaluation. Combine adjacent steps when short |
| Research | Multiple hypotheses share a baseline, expensive runs or independent branches | Keep the standard reading path and add a registry, reusable code, versioned outputs and links to detailed investigations |

Default to one notebook per question. Split discovery, search or evaluation only when they have distinct inputs, costs or audiences. Keep holdout access explicit. A research project can still deliver one self-contained submission notebook.

```text
notebooks/
  baseline.ipynb
  experiments/
    v1_physics/experiment.ipynb
    v2_errors/01_diagnosis.ipynb
    v2_errors/02_correction.ipynb
  compare.ipynb
  assessment.ipynb
src/
runs/
  registry.csv
  <experiment_id>/<run_id>/
```

Use a short index or introductory cell for navigation. Add a per-version README when there are prerequisites or multiple entry points. Reuse project configuration and declare only overrides. Keep shared transformations and scoring in tested code, with the scientific change visible in the notebook.

## Track the decision separately from the run

Use the [registry header](../assets/experiment-registry.csv) for one row per hypothesis. An experiment ID is stable across seeds, folds and grid points. The parent is the investigation that motivated this question. The baseline is the actual comparator. For example, an error audit can motivate a feature change while the original HGB remains the baseline. Never infer either relationship from numbering.

- Before fitting, record the observation, proposed change, expected mechanism, validation protocol, minimum gain and guardrails in the [design](../assets/experiment-template.yaml). Mark retrospective designs explicitly.
- Save keyed predictions and run metadata under unique run IDs. Connect the [metric table](../assets/model-comparison.csv) to the registry using config_id as the experiment ID or an explicit mapping. Keep one row per run, split, policy and metric. Leave unavailable fields blank.
- Derive numeric comparisons from saved evidence. Check duplicate IDs, unresolved references and cycles in lineage, missing runs and incompatible splits. Verify row keys before counting paired errors. Keep scientific judgments separate from computed scores. Revisit them when results change.
- Close with accepted (meets criteria), rejected (fails a criterion), inconclusive (evidence insufficient) or deferred (blocked on specific data or resources). Record the reason, evidence link and next question. Preserve negative results.

## Version README and notebook flow

1. State the baseline, observed failure, hypothesis, single change or planned ablations, expected mechanism and potential regression.
2. Name the data scope, split IDs, metric, minimum worthwhile gain and guardrails before training. Explain any retrospective choices.
3. Link the ordered entry points. Document inputs, environment, runtime, outputs, cache behavior and explicit rebuild command. Each stage should run in a fresh kernel with its declared prerequisites on disk.
4. Begin each notebook with the question and navigation. Let each section explain why the next calculation matters. Follow each important table or figure with its interpretation. End with keep, reject or inconclusive, the evidence and the remaining uncertainty.

## Read-only comparison

Open with the recommendation and the decisive evidence. Read saved outputs without refitting, tuning or silently regenerating missing runs. Identify the producing stage for missing artifacts. Verify row keys, target definition, split membership, metric and policy compatibility before pairing. Separate incompatible protocols into different tables.

Show the baseline, candidate, paired change, variability across splits and operational consequences. For classification include errors fixed and introduced, false alarms and misses. For regression show changes in loss and tail errors. Distinguish a metric gain from a change in actions. Link detailed diagnostics from each conclusion.

Keep assessment separate from development. A development comparison must work without holdout labels. If assessment has already been published, label any retrospective section clearly and keep subsequent hypotheses separate. See [paired errors and transfer](transfer-and-errors.md).

## Moving existing work

Inventory notebooks, scripts, imports, external links, data paths, cached outputs and marking requirements. Preserve original evidence and filenames where practical. Resolve paths from the project root without changing global working directory. Update navigation and documentation. Check links, validate notebook structure and run from actual notebook directories in fresh kernels. Test expensive or destructive rebuilds separately from cached reading. Report exactly which paths were executed. Finish with [delivery checks](reporting.md).
