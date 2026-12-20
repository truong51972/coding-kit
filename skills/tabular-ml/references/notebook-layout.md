# Organize experiments around decisions

Start with the reader's question. A single baseline and one comparison can share a notebook. When hypotheses branch or reruns become expensive, give each research question a stable home. Follow existing project conventions and keep the required submission path intact.

## Example for a multi-stage project

```text
README.md
notebooks/
  00_data_init.ipynb
  experiments/
    compare.ipynb
    v0/
      README.md
      v0.yaml
      01_prepare.ipynb
      02_train.ipynb
      03_eval.ipynb
    v1/
      README.md
      v1.yaml
      01_experiments.ipynb
      02_prepare.ipynb
      03_train.ipynb
      04_eval.ipynb
    assessment/
      evaluate_frozen.ipynb
src/
runs/<version>/<run_id>/
reports/
```

- The root index links the submission, comparison and research paths. Give each version a descriptive title, prerequisite links and a one-line decision. Explain which branches depend on which baseline. Version order alone cannot express dependencies.
- Use a version for a change in scientific question or recipe. Seeds, folds and grid points belong to runs. Keep unsuccessful branches discoverable. Combine short stages and omit unused ones.
- Keep common data definitions and split policy in one place. Each version references one executable recipe or [manifest](../assets/experiment-template.yaml). Existing Python configuration can own this. Avoid maintaining a second copy of parameters in prose.
- Shared code owns transformations, fitting and scoring. Notebooks explain choices and show evidence. Store run-specific metrics, keyed predictions, fitted objects and provenance separately. Use [cache checks](experiment-management.md) before reuse.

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
