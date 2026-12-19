# Test information availability

For each input record event time, known-at time, revision policy and source. Use the version actually visible to the scoring system. A backdated correction can pass an event-time filter and still leak. Exclude uncertain fields from the primary result until availability is established.

For a prediction at t, restrict historical events to the intended window, for example [t − 90 days, t), and require ingestion by t. Include ties only with a documented ordering. Exclude the current event from its own history. Outcome aggregates additionally require mature labels. A scheduled future date may be known at t while actual completion is unavailable.

Training labels must be observable at the simulated fit time. Prefer explicit label-ready timestamps. Otherwise justify a gap from horizon plus reporting delay and check sensitivity. Remove overlapping outcome windows when they can share future information. A gap cannot repair a feature computed from future records.

Fit imputation, scaling, bins, PCA, category vocabulary, resampling, supervised discovery and selection within training partitions. For target encoding, construct training rows from out-of-fold or strictly earlier mature labels using fold-local priors. Apply the training mapping to validation, backing off for unseen keys. Repeat inside nested search.

Probe the boundary by inserting a later event, delaying a label and changing a held-out target. Earlier feature vectors and training state must stay unchanged. Investigate implausibly strong single columns, post-event status codes, row order and identifiers that encode collection batches.
