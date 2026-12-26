# Investigating stalled models and changing populations

Choose only the relevant sections. Keep the original metric and split contract visible throughout.

## Find out what would have to change

Freeze a baseline pipeline and assemble a keyed table of out-of-fold scores, decisions, cutoffs and errors. Reproduce those decisions before comparing alternatives. For binary classification, count false positives and false negatives corrected, newly introduced errors of each kind, and how many decisions change. Check whether a ranking improvement changes an action at the chosen threshold or capacity. For regression, inspect signed errors separately from absolute loss and compare paired changes in loss.

When candidate classifiers mostly agree, count their shared misses and false alarms. An oracle choosing correctly on every disagreement bounds the potential of choosing among those fixed decisions on those observations. It says nothing about new score combinations, unseen features or the population optimum.

## Choose the next investigation

- For recurring misses, follow [the specialist and workload case](../case-studies/missed-failures.md). Check whether the candidate corrects errors at an affordable false-alarm rate.
- For a population change, establish which target inputs are available and permitted before fitting. Record prior label access. When adaptation is unavailable or prohibited, use source-only stress tests that respect time and group constraints. For [permitted distribution adaptation](leakage-prevention.md), follow [the domain weighting case](../case-studies/source-trimming.md) and [the controlled comparison](../case-studies/shift-ablation.md).

A target-like holdout drawn from source data remains a proxy. Document its label-free sampling rule, residual mismatch and overlap across repeats. Freeze candidates before benchmarking. Separate primary results from exploratory comparisons.
