# Design feature families

Start with the simplest available representation. Change one family at a time, then test plausible interactions and removals on shared folds. Keep a map from source columns to derived features, fit scope, missing policy and dimensions.

## Correlated inputs

For correlated distance, fee and promised duration, compare regularized raw values, a representative such as log1p(distance), removal of the group, and training-standardized PCA. Check retained signal, interpretability and drift. PCA preserves variance and may discard target signal. A fold-fitted residual such as promised duration minus duration predicted from distance can isolate service differences. Learn any weights inside validation. Document domain weights and units before testing them.

## Shape and discretization

- Check domain before log or log1p. Treat refunds and undefined ratios explicitly. Compare continuous, polynomial or spline terms and discrete versions.
- Quantiles target similar bin counts. Merge duplicate edges and report effective bins. Equal widths preserve absolute intervals but can leave sparse tails.
- For Freedman–Diaconis use h = 2 × IQR(x) / n^(1/3) on finite training observations, optionally after a justified log transform. For positive h use ceil(range / h) bins, subject to a documented cap and minimum support. If IQR vanishes, use a constant bin for constant data or a coarser fallback. Handle all-missing columns explicitly.
- Freeze edges per fit, extend outer edges for unseen extremes, keep missingness distinct and verify boundary inclusion. Compare one-hot bins with ordered codes, which impose a linear step effect in linear models.

## Events and history

- Aggregate repeated SKUs before computing shares. For nonnegative values with positive total, compute top share and concentration as the sum of squared shares. Distinguish price dispersion, units per SKU, discount depth and net value.
- Define eligible history before counting. Compare recency, rolling counts, valid denominator n, coverage flags and a smoothed rate (events + m × prior)/(n + m) with m positive. Estimate the prior within train or document its external origin. A prior-only estimate carries less evidence than the same rate from many observations.
- Sort visible events by timestamp and a reliable tie breaker. Test first and last states, runs, transitions, elapsed time and rates. Distinguish no contact attempt from failed contact. Check changes in contact policy.
- Define local time, holidays and sale windows from calendars available at prediction. Use elapsed time only when both endpoints are available.

## Discovery

A tree can suggest cut points, interactions and segments for a constrained linear model if the task permits exploratory models. Discover them inside training partitions, translate them to explicit terms, and validate the final allowed estimator. Check interactions against their main effects. Inspect coefficient instability and grouped ablations before attributing importance to one correlated feature.

Worked example — [Separate physical features from weighting effects](../case-studies/shift-ablation.md).

[Verify a transformation and test its incremental value](../case-studies/feature-contribution.md) before promoting a feature.

Should the model learn vectors for category IDs? See [Rossmann embeddings for known and unseen stores](../case-studies/rossmann-embeddings.md).
