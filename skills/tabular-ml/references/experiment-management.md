# Framework selection and experiment management

## Choose by the work removed

Inspect the dependency lock, existing tools and submission constraints. Identify which code a library would replace and what setup, runtime or storage it adds. Prefer an existing equivalent. Keep a short function or a table when it is simpler. Avoid a wrapper that recreates the library API.

| Need | First option | Keep explicit |
|---|---|---|
| Repeated preprocessing and fitting | scikit-learn Pipeline and ColumnTransformer | Feature availability, fold-local fitting and domain transforms |
| Small bounded search | GridSearchCV or RandomizedSearchCV | Splitter, scoring, refit policy and budget |
| Adaptive or conditional search | Optuna when the search warrants it | Run selection inside each outer training fold. Keep trial history separate across outer folds |
| Run history and artifact comparison | Existing tracker or local MLflow Tracking | Hypothesis, comparator, evaluation scope and keyed predictions |
| Parameterized notebook reruns | Papermill when the project needs distinct executed notebooks | Input parameters, output destination and read-only viewing |

For a migration, pilot one baseline and one representative complex run on identical rows and splits. Compare predictions, decisions, metrics, execution time and artifact volume. Verify saved results can be reopened and a failed rerun leaves prior evidence intact. Retire redundant code only after checking downstream readers. Preserve historical results with their original provenance.

## MLflow for repeated experiments

Use the configured project tracker when available. Otherwise prefer local storage for a pilot. Check the effective tracking destination and installed integration versions before enabling autologging. Keep sensitive records, examples and identifiers out of shared artifacts.

- For a simple supported fit, try targeted autologging. Inspect one run for missing or duplicated parameters, metrics and models.
- For nested CV, many seeds or parallel fits, default to explicit logging in the coordinating process. Record the search budget, score table and shortlist. Use child runs only for comparisons worth inspecting. Avoid saving a model per fit.
- Compute out-of-fold metrics from aligned predictions using the declared aggregation and threshold policy. Log them separately from training scores. Keep split identity, per-fold thresholds, seed, errors fixed and introduced where relevant. Verify these values against a recomputation from saved predictions.
- Keep the frozen assessment in a separate run linked to the selected development run. Log the final pipeline when needed for inference. Record code, data, environment and policy versions that automatic capture missed.
- Use the tracker as the run index. Generate CSV summaries only for a consumer that needs them. Retain the scientific decision and evidence link in a notebook or project record.

## Bound experiment cost

Record the design in [an experiment manifest](../assets/experiment-template.yaml) or the existing project tracker. Version raw inputs, code, feature definitions, split membership, environment, seeds, metric definitions, calibration and threshold policy. Keep private identifiers in the authorized environment.

Estimate raw combinations by multiplying family sizes. Count valid unique combinations after constraints. For each outer search and final development search, budget approximately inner folds × (screen candidates × screen settings + shortlisted candidates × tuning settings), plus refits, calibration and discovery. For example, 81,920 screens and six candidates with 35 settings require 82,130 evaluations per split if none are reused. Full tuning would require 2,867,200.

Time a representative pilot including expensive transformations and disk writes. Measure peak memory per worker and checkpoint size. Bound concurrent workers by memory and CPU. Limit inner estimator or BLAS threads when parallelizing outer jobs. Give a runtime range with assumptions. If constrained, reduce redundant transformations or sample configurations before sacrificing assessment quality.

Cache training-fitted transformations only within identical fit scopes. Key predictions by input and code fingerprints, row order, splits, parameters and seeds. Key derived summaries additionally by label and scoring policy. Write checkpoints atomically, validate shape, IDs and finite values on resume, and invalidate dependent outputs on changes. Compare a resumed subset with a clean run. Record convergence warnings, failures and missing candidates before ranking.
