# Investigating stalled models and changing populations

Choose only the relevant sections. Keep the original metric and split contract visible throughout.

## Find out what would have to change

Freeze a baseline pipeline and assemble a keyed table of out-of-fold scores, decisions, cutoffs and errors. Reproduce those decisions before comparing alternatives. For binary classification, count false positives and false negatives corrected, newly introduced errors of each kind, and how many decisions change. Check whether a ranking improvement changes an action at the chosen threshold or capacity. For regression, inspect signed errors separately from absolute loss and compare paired changes in loss.

When candidate classifiers mostly agree, count their shared misses and false alarms. An oracle choosing correctly on every disagreement bounds the potential of choosing among those fixed decisions on those observations. It says nothing about new score combinations, unseen features or the population optimum.

## Explore errors before specifying a specialist

Compare correct and incorrect decisions within each predicted class. Record support, baseline rate and absolute error counts. Model attributions explain score contributions. Test a suspected failure mechanism with a paired ablation or held-out comparison. Check if regions discovered on training data retain excess error and direction on validation. Account for searching many regions, including small groups. A high relative error rate alone may still leave most original decisions correct.

If a correction model is justified, derive hypotheses from recurring errors, then compare new features, estimators and action policies against the frozen baseline. Include a simple score-only comparator. A useful gate must be computable at prediction time. Evaluate both the correction and the entire routed pipeline. For a stacked model, generate stage-one training scores out of fold within each outer training set. When tuning stage two, keep its validation rows out of stage-one fits for its training features as well. Apply the same exclusion to learned thresholds, neighbor error statistics and supervised feature discovery. If this is too costly, reserve separate discovery, calibration and assessment partitions.

Disagreement with a learned rule cannot identify mislabeled records. Simulations conditional on fitted rules assess plausibility. Keep original assessment labels and describe what independent evidence could distinguish label errors from genuine variation.

## Transfer to a different population

Establish which target covariates are available before fitting and whether their use is allowed. Record any previous target-label access. If target inputs are unavailable, use source-only stress tests based on plausible deployment conditions. Respect group and time constraints.

- Use held-out domain classification to measure separability. Check overlap and balance before and after weighting, including tails, important interactions and event counts. Domain AUC alone does not establish that the outcome mechanism changed.
- For source-to-target importance weighting, estimate out-of-fold target membership probability q and multiply q/(1−q) by the source-to-target sample count ratio under the domain classifier's sampling scheme. Account for altered class priors. Check calibration, extreme weights, clipping sensitivity and effective sample size (sum w)² / sum(w²). A close match in means can coexist with poor support. Weighting assumes adequate overlap and an approximately stable conditional outcome distribution.
- Compare unweighted fitting, weighted fitting and weighted decision selection separately on the same observations. Keep class weighting distinct from population weighting. Tune inside the training partition. Report ordinary source metrics alongside any reweighted estimates.
- A target-like holdout sampled from source data is a proxy. Specify how it was sampled without outcome labels, quantify remaining mismatch and disclose overlap across repeats. Do not report proxy performance as measured target performance.
- If changes are fragile across splits, summarize the tradeoff and retain a simpler viable baseline. An explicit request to benchmark can still be fulfilled by freezing candidates before scoring, recording primary versus exploratory results and disclosing previous label use.
