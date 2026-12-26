# Convert predictions into actions

Define C(action, outcome) for every combination. With calibrated probabilities choose the action minimizing the sum of probability × loss across outcomes. For binary actions let d0 = C(act,0) − C(skip,0) and d1 = C(skip,1) − C(act,1). When both are positive, act at p ≥ d0/(d0+d1), subject to the tie policy. For other signs compare expected losses directly. For regression with positive underprediction and overprediction unit costs u and o, the corresponding optimal quantile is u/(u+o).

A review paid on every flag costs r for both TP and FP. If a missed event costs m and TN costs zero, the break-even risk is r/m under successful prevention. Validate assumptions about intervention efficacy. Historical labels alone cannot prove prevented losses.

## Binary policy search

Use inner out-of-fold probabilities with exactly one prediction per assessment unit. Compare incumbent, break-even and learned thresholds on the same outer observations. Inspect a cost curve, near-minimum range, workload and sensitivity to cost assumptions. Prefer a stable policy when a narrow empirical optimum does not transfer.

```sh
python3 scripts/threshold_search.py oof.csv --tp 3 --fp 3 --fn 45 --tn 0 --fixed 0.07 --curve curve.csv
```

Input columns are y (0 or 1) and p (probability). For cost minimization supply all four per-observation costs. Optional --capacity limits total flags for this batch. The JSON result includes the best feasible threshold and any repeated --fixed comparisons, including infeasible ones. The optional curve is written to a new file. The helper sweeps distinct scores with p ≥ threshold, handles equal scores together, and prefers fewer flags on equal loss. A null threshold represents the explicit never-act policy. Apply it separately, including when p equals one. Use a fixed comparison to evaluate a frozen policy. Never select from a final assessment curve.

For periodic capacity, evaluate each queue separately. Rank by expected savings per case under equal effort, stop at capacity or nonpositive savings, and define deterministic ties. With variable effort solve the relevant resource allocation problem. A global cutoff cannot enforce daily capacity.

## Calibration

Check predicted vs observed risk in supported bins near the decision boundary and by time and segment. Compare log loss, Brier score and reliability before and after calibration. Fit sigmoid or isotonic mappings on predictions independent of base fitting. Flexible isotonic mappings need sufficient support. Use a separate validation partition or cross-fit the calibrated pipeline before tuning a threshold. Evaluate calibration again after refitting. For multiclass verify normalization and classwise reliability.

Worked example — [Measure extra inspections per additional failure detected](../case-studies/missed-failures.md).

## Population-weighted decisions

```sh
python3 scripts/threshold_search.py oof.csv --objective f1 --weight importance
```

The helper uses weight or sample_weight automatically, unit weights if neither exists, and --weight for a custom or ambiguous column. Check the reported weight field. Require finite nonnegative weights with positive sum. The default cost objective requires all four costs. F1 accepts either all four for reporting or none. Weighted cost sums weight times realized cost and its mean divides by total weight. Weighted F1 uses weighted TP, FP and FN and returns zero for a zero denominator. Raw counts, f1 and capacity use actual rows, including zero-weight rows. Ties favor fewer flags. Keep population weights distinct from training class penalties. Use the same fixed evaluation weights across candidates.
