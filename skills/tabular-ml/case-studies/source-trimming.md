# Should we discard training rows that look unlike deployment?

MLE501 CNC maintenance, Group 3. Line A supplies 14,000 labeled rows. The 6,000-row B file includes outcomes. The [permitted use](../references/leakage-prevention.md) here allows B inputs for distribution adaptation and reserves B outcomes for final scoring. The original pipeline used population weights to choose a failure threshold. The trimming experiment below extends that pipeline.

## Build the weights

1. Confirm that the evaluation contract permits transductive use of B. Keep failure labels for B sealed. Stack shared inputs for a separate domain classifier with origin A = 0, B = 1. Exclude IDs, file artifacts and outcomes. Train the failure predictor only on labeled A.
2. Group 3 used one-hot categories and a random forest with 100 trees, minimum leaf size 15 and seed 501. A 25% holdout gave domain ROC-AUC 0.8146. This shows distinguishable inputs. It cannot establish a change in failure risk conditional on inputs.
3. Estimate q = P(B | x) out of fold for each A row. Use the domain training prior odds P(A)/P(B), accounting for resampling or class weights. With natural sampling the notebook used the following calculation.

```python
q = np.clip(oof_probability_B_on_A, 0.001, 0.999)
w = np.minimum(10, q / (1 - q) * len(A) / len(B))
ess = w.sum() ** 2 / (w @ w)
```

Check domain probability calibration, overlap, tail mass, events and balance of key interactions before and after weighting. The density ratio assumes adequate support and stable conditional outcomes. No weight recovers target regions absent from A. Here ESS was 4,290 and median weight 0.470. Even the probability floor implies a weight of about 0.00234 or higher. The observed minimum was 0.02588.

## Test the proposed cut

A low weight means a source row represents little target mass. It may still teach a rare failure boundary. Drop rows only from the training portion of A. Keep every validation and B row. Filtering B would change coverage and the question being scored.

The counts below describe all A rows before splitting. F1 pools outer predictions over exactly the same 14,000 rows. Weighted F1 uses the same original weights for every candidate.

| Drop if w below | Rows removed | Failures removed | Share of weight removed | F1 A | Weighted F1 A |
|---|---:|---:|---:|---:|---:|
| No cut | 0 | 0 | 0% | 0.77705 | 0.79763 |
| 0.0001 | 0 | 0 | 0% | identical | identical |
| 0.05 | 13 | 0 | 0.0045% | 0.77644 | 0.79562 |
| 0.10 | 282 | 5 | 0.1924% | 0.77705 | 0.79836 |
| 0.20 | 2,042 | 96 | 2.4446% | 0.77559 | 0.79802 |

**Reproduction.** Use Group 3's final notebook cells 3, 8, 13, 16, 22 and 25 (one-based). Freeze three-fold OOF domain weights on all available inputs. Use shuffled stratified three-fold outer and inner splits with seed 501. For each fixed cut and outer split:

- For each inner split, filter inner training indices by weight, refit PhysicalFeatures and boost() from scratch and score every inner validation row. Keep the original balanced class weights. Population weights enter the threshold search only, apart from the cut.
- Pass pooled inner scores, labels and original outer-training weights to threshold() in notebook order (labels, scores, weights). It searches 0.05 through 0.95 by 0.05 and favors proximity to 0.5 within 0.001 of best F1.
- Refit on retained outer training rows and apply the chosen threshold to all outer validation rows. Compare paired decisions and per-fold changes.

**Decision.** Keep all rows. At 0.10 the weighted F1 changes by fold were −0.00260, +0.00238 and +0.00213. The pooled unweighted confusion counts were unchanged. The 0.20 cut lost 96 source failures. These are exploratory estimates conditional on known inputs and an existing feature design. No B outcomes were used in this extension.

For a fresh assessment, select the cut inside training, include no cut and [soft weighting](shift-ablation.md), and use independent outer data. Refit the domain estimator inside each training partition for inductive validation, using only permitted target covariates and scoring held-out source inputs separately. Recompute cutoffs after changing weight normalization. Reject cuts that remove critical subgroup support or fail to improve the deployment metric consistently.
