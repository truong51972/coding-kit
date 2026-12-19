# Define the prediction contract

Work backwards from an action. Record who acts, what can change, the cost of acting and doing nothing, available capacity per decision period, and any mandated evaluation metric. A probability feed for another team may have no threshold.

Define the key, observation cutoff, target event, forecast horizon, censoring rule and earliest time a negative label becomes trustworthy. Spell out exclusions and the denominator for every rate. For repeat events, distinguish predicting a new event for a known entity from predicting a never-seen entity.

Example: a staffing forecast at booking and a dispatch review several hours later can share a target. Calls made in between belong only to dispatch. Build separate feature views if both decisions are requested.

Choose an estimand before selecting a model.

| Need | Primary evidence | Useful comparator |
|---|---|---|
| Rank limited outreach | Precision or value at capacity per period | Current queue |
| Estimate risk | Log loss, Brier score and reliability near the action boundary | Historical prevalence fitted on train |
| Assign a class | Per-class errors and expected action loss | Majority class or current rule |
| Forecast a quantity | Loss matching the downstream penalty | Seasonal naive, training median for MAE or mean for MSE |

If a mandated score and business utility disagree, identify which controls selection and report both. Record practical improvement and acceptable degradation in guardrails before search. Historical outcomes under an existing intervention may confound its estimated benefit. Label simulated savings with their assumptions.
