# Compare candidates fairly

Use a naive reference and a credible tuned baseline. Separate changes to features, model and decision policy. Compare on shared rows under comparable budgets. Predeclare the selection criterion and tie breakers. Reject inadmissible candidates before ranking.

- **Binary classification** — compare ROC-AUC, average precision, calibration and realized costs. Name the PR integration method. Average precision and trapezoidal PR area differ. Include prevalence and error counts at the operating point.
- **Multiclass** — lock class ordering, validate probability sums, report class support, per-class recall, macro and weighted scores and confusion matrix. Evaluate log loss when probabilities matter. State one-vs-rest or one-vs-one and averaging for AUC.
- **Regression** — compare MAE, RMSE and signed residuals by segment and time. Choose pinball loss for quantile decisions. Avoid percentage errors near zero. Evaluate on the original business scale. Inverting a log-scale conditional mean can bias original-scale means. Estimate corrections on training data and validate them.

For regularized linear models fit scaling inside folds, inspect coefficient paths and tune penalty strength and mixture with compatible solvers. Verify convergence before ranking. For trees tune complexity and apply early stopping within training partitions. If using class weights or resampling, evaluate probability quality on natural prevalence.

## Ensembles

Compare against the strongest single model. Inspect paired errors and residual correlation. Align sample keys and class order, then test a simple average before learning weights. Train a stacker only on cross-fitted base predictions. Repeat base selection inside the cross-fitting process when estimating the full procedure. Respect chronology and exclude warm-up rows without valid predictions. Reassess calibration, thresholds, latency and complexity on independent data.

Record paired results with [the comparison header](../assets/model-comparison.csv). Use one row per candidate, assessment split, policy and metric. Keep only gains large enough to justify complexity under the stated constraints.
