# Rossmann — do learned category vectors improve future predictions?

Use this case when stores, products or other repeated entities have many distinct IDs and enough history to learn patterns across categories.

## Published evidence

Guo and Berkhahn trained a neural network to learn dense vectors for categorical values and also used these vectors as inputs to other estimators. [Entity Embeddings of Categorical Variables, Tables III–IV](https://arxiv.org/pdf/1604.06737#page=7) reports the following MAPE values on Rossmann data. Lower is better.

| Estimator | Shuffled test, original → embedding | Latest 10%, original → embedding |
|---|---:|---:|
| Random forest | 0.167 → 0.089 | 0.158 → 0.108 |
| Gradient boosted trees | 0.122 → 0.071 | 0.152 → 0.115 |
| Neural network | 0.070 → 0.070 | 0.101 → 0.093 |

These are the paper's experimental comparisons, not leaderboard scores. The neural network tied at the displayed precision on shuffled rows and improved on the chronological split. A future date can still contain familiar stores. The table alone cannot establish performance for newly opened stores.

## Proposed experiment

1. Specify whether deployment predicts later sales for existing stores, new stores or both. Use [rolling origins](m5-forecasting.md) for future dates. Hold out entire stores for a cold-start test. Report support and loss separately for frequent, rare and unseen IDs.
2. Compare a no-ID baseline with store metadata, one-hot encoding, native categorical handling and fold-safe target encoding. Keep other inputs, split keys and assessment rows fixed. Fit vocabulary, rarity thresholds and unknown-category fallback on training data only.
3. Test an end-to-end embedding model. For a downstream tree, use a clean initial experiment with three partitions. Learn the supervised encoder on earlier data, freeze it, fit the tree on a disjoint later block and score both on a final untouched block. Repeat by origin. Give comparators the same access to history and report how many rows each stage uses.
4. Never use assessment outcomes to learn vectors. Independently trained embedding spaces can rotate or permute. Avoid stacking their raw coordinates across folds into one training matrix without alignment. Combining scalar predictions from separate pipelines avoids this problem.
5. Compare the same downstream estimator with and without embeddings. Track paired errors, unknown-ID frequency, seed sensitivity and the cost of refreshing the vocabulary. Define how zero sales are handled before using percentage errors. Preserve the actual task metric.

**Decision.** If gains rely on familiar IDs, route new stores through a validated metadata fallback. If a simpler encoding matches performance across the required cohorts, keep it. Save the fitted vocabulary, unknown mapping and embedding weights together and verify prediction parity after reload.
