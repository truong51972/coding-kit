# Turn exploration into tests

Use development data for label-driven exploration. Reserve the final evaluation period. If exploring outer-fold labels by hand, record that later outer scores are conditional on those choices. Use a fresh assessment for confirmation.

- Profile event volume, target prevalence or quantiles, tails, missingness and source coverage by time and operational segment. Check the denominator and maturity of each cohort.
- Plot binned outcomes with counts and uncertainty. Inspect raw and transformed scales. A sparse jump suggests a candidate breakpoint, not a known business threshold.
- Compare feature distributions over time, including unseen categories and joint coverage. Use training-defined bins. Check whether changes reflect policy, instrumentation or population mix. Respect restrictions on using unlabeled test inputs.
- Compare correlations with conditional relationships and grouped ablations. Check whether apparently independent variables are derived from the same source.

Record each hypothesis as observation → plausible mechanism → available inputs → transformation → competing explanation → paired test → retention criterion. For example, a high-value basket may reflect unit price or volume. Compare adding log unit price against retaining total value and units alone. Inspect low-value errors separately and report subgroup size. Preserve negative results.
