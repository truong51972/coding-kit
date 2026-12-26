# Estimate generalization

Match the split to the future population. Use stratified random splits for exchangeable classification rows, group splits for unseen entities, and forward windows for future deployment. Combine time and group restrictions when both are required. Fit ordinary preprocessing on training rows only. Specify any permitted adaptation separately. Save indices or immutable split keys.

For temporal validation, simulate the actual retraining cadence. Choose expanding or rolling history, label maturity gap, assessment horizon and policy refresh frequency. Check timestamp ties, overlap, group separation where required, label counts and class support in every fold. AUC is undefined with only one observed class. Redesign windows or disclose missing metrics.

## Replay the information available at deployment

Check [permitted data uses](leakage-prevention.md) per operation. Keep outcomes of the assessment rows sealed in both designs.

- **Inductive** — simulate predicting unseen rows. Refit domain models, source weights and trimming rules inside each training split using only permitted reference inputs available then. Score held-out source rows with a domain model that excluded them. Never adapt to unseen future inputs.
- **Transductive** — simulate the actual known target batch. If allowed, expose only that batch’s permitted covariates to the adaptation step. Recreate the batch size, grouping and timing. For a fixed external B, reuse its permitted inputs across source folds and cross-fit domain probabilities on training A. For simulated batches expose only the corresponding validation inputs. Recompute adaptation when the available batch changes. Report results conditional on that batch.
- Compare against an A-only baseline on identical assessment rows. Use common evaluation weights for proxy comparisons. Keep weighted A estimates distinct from measured B performance. Freezing domain weights computed across all A folds is exploratory for an unseen-source claim.

## Nested assessment

For each outer fold:

1. Restrict supervised search to eligible outer training records. Replay permitted adaptation at each level. Build inner splits under the same availability rules. Verify inner train and validation indices are subsets of outer train.
2. Repeat feature discovery, screening, representative choice, tuning, calibration and policy selection using inner data. Do the same for the baseline. For each inner prediction exclude its row from outcome fitting, supervised transformations and calibration. Only explicitly authorized adaptation may see its covariates.
3. Freeze choices, refit on eligible outer training data and apply the policy once to outer validation. Save keyed predictions and paired metrics.

Aggregate paired differences. Use a mean across periods for equal period weight or pooled sums for per-observation cost. A pooled AUC compares scores across models and periods and can differ from mean fold AUC. Identify which is reported. Use paired resampling at independent entity or time-block level where defensible. Overlapping training windows induce dependence. A few fold standard deviations do not establish significance.

Repeat selection on all development data before a single locked assessment. If assessment results drove further edits, describe them as retrospective. Seek a fresh prospective period. Without nested CV, a genuinely untouched holdout can assess a frozen workflow. Report best inner scores as selection evidence only.

## Worked backtest for monthly shop revenue

At June 30 predict July for existing shops. If final revenue arrives ten days after month end, May is the latest mature training target and the latest final monthly revenue available as a feature. June final revenue arrives July 10. July actual refunds are unavailable. A June provisional total is eligible only if historical snapshots can reproduce it.

Reconstruct every earlier row with the same rule at its own origin. With 18 months, one possible backtest forecasts months 13 through 18 from origins 12 through 17, subject to enough history and mature evaluation labels. Hold shops for each forecast month together, allowing earlier observations of those shops in train. Compare monthly and pooled shop-month MAE with the latest finalized value and a trailing shop median. If months 17 and 18 informed changes, reserve a new month for prospective confirmation.

Will a forecasting gain survive another period? See [M5 rolling backtests across hierarchy levels](../case-studies/m5-forecasting.md).
