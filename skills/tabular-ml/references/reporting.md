# Reconcile the deliverables

Map each requested deliverable to a concrete check. Follow the actual rubric for filenames, page limits, allowed dependencies, ordering and rounding.

1. Organize the notebook around the decision, raw data checks, integration, split, EDA, feature hypotheses, baseline, experiments, selection, policy, assessment, explanation, limitations and export. Keep research runs separate when useful. Include the exact final feature list and transformations.
2. Restart and run in a clean environment with only documented inputs. Check that a missing local cache has a supported rebuild path. Record dependency versions, seeds and elapsed time. Disclose partial or cached runs. Inspect rendered tables, axes, page breaks and readable labels.
3. Derive report tables from saved keyed predictions and metric definitions. Recompute confusion counts, policy costs and workload at the stated threshold. Distinguish a tuned baseline from a previously published model. Separate development, outer evaluation, retrospective holdout and unlabeled deployment volume. Never report accuracy for unlabeled rows.
4. Freeze choices before final refit. Verify feature alignment, positive class, export order and serialized precision. Check that rounding does not flip actions. Reopen the exported file. Deliver only requested artifacts.

## Binary CSV check

```sh
python3 scripts/validate_predictions.py expected.csv predictions.csv --id key --prob risk --flag action --threshold 0.4
```

Expected input can contain extra columns. Prediction headers must match the specified ID and probability, then optional flag in that order. Use --flag and --threshold together for p ≥ threshold. The helper requires unique nonblank string IDs in matching order, finite probabilities in [0,1], and binary flags. Use --unordered only when the external contract permits it. For repeated entities use a unique prediction key. For multiclass additionally verify class columns, sums and label mapping. For regression check numeric finiteness, units and any domain bounds.
