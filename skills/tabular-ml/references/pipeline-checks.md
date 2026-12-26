# Verify a pipeline change

Use relevant rows only. State the hypothesis and minimum useful improvement first. Compare keyed predictions on unchanged validation rows. Keep final assessment labels sealed during iteration.

| Change | Check the implementation | Test the consequence |
|---|---|---|
| Cleaning, joins, outlier filters | Reconcile keys, multiplicity, missingness and removed events by cohort. Inspect tails before and after. | Compare coverage and error on the original eligible population, including rare cases. |
| Feature engineering | Recalculate examples, boundaries and missing cases. Plot supported ranges or report rates by bin. | [Refit with and without the feature](../case-studies/feature-contribution.md). Count corrected and introduced errors or compare paired losses. |
| Distribution adaptation | Check [permission](leakage-prevention.md), overlap, weighted CDF gaps, subgroup balance, effective sample size and discarded weight mass. | Compare ordinary and weighted metrics under the [deployment split](validation.md). A lower distribution gap alone cannot validate a predictor. |
| Resampling or class weighting | Verify training-only application and unchanged validation prevalence. | Compare calibration, minority recall and alert burden on the original population. |
| Model or tuning | Check convergence, train-validation gap and fold dispersion. Use learning curves to investigate a gap. | Compare against the frozen baseline on outer folds and inspect regressions by time and group. |
| Decision threshold | Recompute confusion counts, costs, ties and capacity near the selected cutoff. | Compare frozen policies at the intended workload. Keep weighted utility separate from physical volume. |
| Delivery | Replay historical cutoffs when timestamps support a backtest. Reload the artifact and check feature order and prediction parity. | [Reconcile](reporting.md) exported actions with the frozen evaluation and disclose missing evidence. |

Record the evidence location, unresolved risks and keep/revert decision in the existing experiment log. Investigate failed invariants before interpreting gains. Preserve mandatory data corrections even when they remove an apparent gain from leakage.
