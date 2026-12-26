---
name: tabular-ml
description: Build, investigate, optimize, or review supervised ML on tabular data. Use for leakage audits, feature experiments, distribution shift, error-driven refinement, temporal and grouped validation, model comparison, cost-sensitive thresholds, experiment tracking with MLflow, reducing ML boilerplate, versioned notebooks, reproducible predictions and reports. Covers binary and multiclass classification and regression.
---

# Tabular ML

Keep the project simple and the evaluation rigorous. Default to a compact Standard layout for multi-step projects. Use one notebook for a small question. Add infrastructure only for demonstrated needs. Research-level validation works in either layout.

Start from the decision the prediction supports. Read the task, existing pipeline, data dictionary and evaluation contract before proposing changes. Preserve required models, metrics and submission formats. Use the project's tooling. Keep reviews read-only unless asked to implement.

**Framework first.** Before writing a runner, tracker, search loop or preprocessing framework, check what the project and established libraries already handle. Prefer the smallest supported solution that removes maintenance work. Keep domain logic, validation and decision rules explicit. Read [framework selection and tracking](references/experiment-management.md) when adding or replacing infrastructure.

## Choose the smallest useful path

Read only the references needed for the requested work. Combine paths for an end-to-end build.

- **Build** — establish the [decision contract](references/problem-framing.md), [audit and join data](references/data-audit.md), check [information availability](references/leakage-prevention.md), and [design validation](references/validation.md) before exploring labels. Establish a reproducible baseline.
- **Organize experiments** — choose a [project size and notebook flow](references/notebook-layout.md). For branching research, track hypotheses, lineage and decisions in an [experiment registry](assets/experiment-registry.csv) or the existing tracker.
- **Explore** — turn [EDA](references/exploratory-analysis.md) into falsifiable [feature hypotheses](references/feature-engineering.md). Verify the transformation with a plot or numerical check. Compare each change on identical held-out observations.
- **Investigate a plateau or distribution shift** — use [paired error analysis and transfer checks](references/transfer-and-errors.md) when a strong baseline stalls, a correction stage is proposed, or deployment inputs differ.
- **Optimize** — estimate the [experiment budget](references/experiment-management.md), [screen feature combinations](references/feature-search.md) when justified, [compare tuned models](references/model-selection.md), then evaluate [decision policies](references/decision-optimization.md).
- **Review** — trace one prediction from raw records to action. Inspect joins, availability, split indices, fitted transformations, selection, threshold and export. Use the build and optimization references where evidence is missing. Lead with findings, impact, evidence and the smallest useful correction. Separate verified failures from untested risks.
- **Deliver** — [explain predictions and errors](references/explainability.md), then [reconcile the notebook, report and export](references/reporting.md). Check the actual deliverables against the requested contract.

## Verify material changes

For each consequential change, record the intended effect, a check that it worked and the paired impact on the final objective. Follow [pipeline checks](references/pipeline-checks.md) during development and review. Use a numeric check or a plot suited to the claim.

## Case studies by decision

Use these worked examples when the corresponding question arises. Re-estimate all cutoffs for the current data.

- **Does a feature change outcomes for the better?** [Check distributions and measure what threshold flags add](case-studies/feature-contribution.md).
- **Can unlabeled target inputs help?** [RF domain weights, threshold selection and source trimming](case-studies/source-trimming.md). Check how many rows and events a proposed cutoff actually removes.
- **Which change earned the gain?** [Mechanical features, weight tempering and decision thresholds](case-studies/shift-ablation.md). Separate representation, fit and policy effects.
- **Is another model worth building?** [Shared misses and marginal inspection workload](case-studies/missed-failures.md). Test a specialist and quantify the price of extra recall.
- **Will a forecasting gain survive another period?** [M5 rolling backtests across hierarchy levels](case-studies/m5-forecasting.md).
- **Which history should count most?** [Home Credit event-level versus loan-level aggregation](case-studies/home-credit.md).
- **Should the model learn vectors for category IDs?** [Rossmann embeddings for known and unseen stores](case-studies/rossmann-embeddings.md).

## Decision rules

1. Write down the prediction unit, time, target horizon, label delay, generalization population, primary metric and operational constraints. Resolve uncertainties that change validity. State reversible assumptions.
2. Protect assessment labels before exploration. Distinguish access to a target dataset from [permitted uses of its inputs](references/leakage-prevention.md). Fit within training partitions except for explicitly permitted adaptation steps. Record prior evaluation-label use.
3. Compare against a credible baseline under the same splits and decision rules. Distinguish improved ranking, probability quality and realized utility. Report material regressions alongside gains.
4. Keep selection and assessment separate. Repeat adaptive search inside each outer training partition when estimating the search procedure. Disclose shortcuts and any hypotheses informed by assessment data.
5. Prefer the simpler viable option when gains are fragile. A valid outcome is to keep the baseline. Explain what evidence would change the decision.
6. Require evidence of incremental predictive or decision value for new feature families. Trace changes in held-out outputs to gains and regressions against a refitted baseline. Challenge individual features and redundant groups before retaining them. Treat runtime as a secondary consideration.
7. Report what ran, what remains unverified, and where to reproduce the result. Keep private rows and credentials out of shared examples.

## Optional resources

Use [the experiment template](assets/experiment-template.yaml) to record a design and [the comparison header](assets/model-comparison.csv) for paired results. Adapt both to the task. The three CSV helpers use Python 3.10+ and the standard library. Run them from this skill directory or resolve their paths relative to this file. Their references specify input contracts and limitations. Run the synthetic checks with `python3 -m unittest discover -s tests` from this directory.
