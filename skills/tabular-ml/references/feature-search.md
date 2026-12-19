# Screen feature combinations

Represent alternatives within a family as exclusive choices, including the original representation. Use optional switches for independent additions. Encode dependencies, forbidden combinations and equivalent outputs before enumeration. Give each valid configuration a stable ID. Combining feature blocks produces one design matrix. Blending model predictions requires separate validation.

Start with isolated ablations. For small spaces tune all feasible candidates. For larger spaces use the [budget guide](experiment-management.md). Screen on identical inner folds with a cheap compatible model and common scoring definitions. Inspect a sample of discarded candidates under a stronger model if screening bias could reverse rankings.

## Representative search

Optional binary ranking example, run within each inner search from the skill root:

```sh
python3 scripts/select_representatives.py screen.csv --baseline original --tolerance 0.002 > shortlist.csv
```

Use one row per unique id with auc_cv (mean fold ROC-AUC), cost (comparable mean validation loss), sd (fold AUC dispersion), features (positive integer count). Use the same cost policy and complexity definition across candidates. Set tolerance before looking at final results. With one fold omit stable via --roles auc cost simple pareto. Omit sd when stable is disabled.

Reserve baseline, then select distinct eligible IDs in requested role order. Default roles select highest AUC, lowest cost, least dispersion near peak AUC, fewest features near peak, and balanced Pareto performance. Near means within the absolute tolerance of the best AUC including baseline. Break ties by descending AUC, ascending cost, feature count and ID. Pareto candidates have no alternative at least as good on both axes and strictly better on one. Minimize Euclidean distance to best AUC and lowest cost after scaling each gap by its frontier range. Constant axes contribute zero. If a pool is exhausted, report the skipped role and retain fewer candidates.

Tune each retained representation including baseline under comparable budgets. Recompute cross-fitted predictions and thresholds. A shortlist can miss the global optimum. Report screened and tuned counts separately. For other objectives adapt directions, guardrails and role definitions before selection.
