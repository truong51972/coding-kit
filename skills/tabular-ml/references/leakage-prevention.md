# Test information availability

## Separate access from permitted use

A source A and a target B can both arrive as fully labeled files. Determine what the task allows for each operation and what would be available at that time in deployment. Record the permitted inputs, fitting population and purpose for each step. Check the task instructions and any explicit clarifications before judging leakage.

| Permission for B | What the pipeline may do |
|---|---|
| Evaluation only | Freeze the pipeline on A, predict on B and use B outcomes for final scoring. |
| Distribution analysis | Describe permitted B inputs and compare them with A. Check whether those observations may guide changes before using them for adaptation. |
| Unlabeled adaptation | Use B inputs for the specified operations, such as fitting an origin classifier, weighting A or selecting A rows. Document every downstream decision affected by B. |

Permission to inspect B does not automatically authorize a fitted transformation or auxiliary model. If the scope is unclear, continue with an A-only baseline and resolve the specific permission before adapting. A known batch at adaptation time supports a claim about that batch. For future arrivals, replay the procedure using only information available by each cutoff.

### Audit the two fits

In the [MLE501 example](../case-studies/source-trimming.md), B inputs are authorized for distribution adaptation and B outcomes are reserved for evaluation.

- **Origin classifier** — stack X_A and X_B with an origin indicator as the response. Exclude outcomes, outcome-derived fields and identifiers that reveal the file. Estimate weights for A out of fold.
- **Outcome predictor** — fit on A rows with y_A. Use permitted weights to adjust fitting, select source rows or choose a threshold on held-out A predictions. Keep B rows out of outcome fitting, including pseudo-labeled copies. Evaluate on all eligible B rows.
- **Evaluation** — load only allowed input columns during development. Freeze features, model, cutoffs and predictions before joining y_B. Record earlier access, including score feedback. If B outcomes influenced development, disclose that reuse and obtain fresh assessment data for an independent claim.

Test the boundary by rerunning development with y_B removed or shuffled. With fixed seeds, weights, selected A rows, features, model decisions and B predictions should stay unchanged. This test cannot detect prior manual tuning from B scores. Also inspect row provenance at each fit and review the experiment history.

## Check time and fold boundaries

For each input record event time, known-at time, revision policy and source. Use the version actually visible to the scoring system. A backdated correction can pass an event-time filter and still leak. Exclude uncertain fields from the primary result until availability is established.

For a prediction at t, restrict historical events to the intended window, for example [t − 90 days, t), and require ingestion by t. Include ties only with a documented ordering. Exclude the current event from its own history. Outcome aggregates additionally require mature labels. A scheduled future date may be known at t while actual completion is unavailable.

Training labels must be observable at the simulated fit time. Prefer explicit label-ready timestamps. Otherwise justify a gap from horizon plus reporting delay and check sensitivity. Remove overlapping outcome windows when they can share future information. A gap cannot repair a feature computed from future records.

Fit imputation, scaling, bins, PCA, category vocabulary, resampling, supervised discovery and selection within training partitions. For target encoding, construct training rows from out-of-fold or strictly earlier mature labels using fold-local priors. Apply the training mapping to validation, backing off for unseen keys. Repeat inside nested search.

Probe the boundary by inserting a later event, delaying a label and changing a held-out target. Earlier feature vectors and training state must stay unchanged. Investigate implausibly strong single columns, post-event status codes, row order and identifiers that encode collection batches.
