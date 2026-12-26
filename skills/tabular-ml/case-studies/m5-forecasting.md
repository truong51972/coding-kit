# M5 forecasting — does the gain survive another month and another aggregation level?

Use this case when decisions depend on forecasts at several levels, such as replenishment by item and staffing by store.

## Published evidence

Leading M5 entries pooled information across series, forecast individual item-store sales and summed those predictions up the hierarchy. A [follow-up robustness study](https://www.sciencedirect.com/science/article/pii/S0169207021001400) evaluated two LightGBM variants across five rolling 28-day test windows. Strong performance at the detailed level did not reliably carry through to aggregate forecasts across periods. The study tested implementations of this approach, not every competition entry.

## Why the ranking can reverse

Consider two items in a store on one day. Forecast error is prediction minus actual sales.

| Model | Item errors | Mean absolute item error | Absolute store error |
|---|---|---:|---:|
| A | +3, +3 | 3 | 6 |
| B | +4, −4 | 4 | 0 |

This illustrative example uses absolute error to show cancellation. A shared bias accumulates. Always aggregate predictions and actuals separately before computing the aggregate error.

## Proposed backtest

1. Choose the business horizon, refresh cadence, hierarchy and primary metric before scoring. For an M5-style replay forecast 28 days at each origin. Include ordinary and peak periods. Reserve a later untouched window if earlier windows guide model changes.
2. Rebuild histories at each origin using [time-aware validation](../references/validation.md). Use only promotions known then. At day 8 a seven-day lag falls inside the forecast horizon. Use a prior prediction, a direct horizon model or a scheduled update if the real process receives actuals by then.
3. Compare a seasonal naive baseline, a pooled bottom-up model and a direct model for the level driving the decision. Use common dates, eligible series and units. Flag any inconsistency between direct totals and component sums.
4. Score each origin and hierarchy level. For M5 replication use the competition's weighted root mean squared scaled error with origin-specific historical scales and weights. Record zero-scale series and the scoring convention. Plot candidate minus baseline loss by origin and level. Include signed bias, worst period and fraction of periods improved.

**Decision.** If item errors improve while store totals deteriorate, inspect common promotion or calendar residuals. Test reconciliation or a separate aggregate forecast against the same origins. Select using the declared business objective and guardrails. A single strong window provides limited evidence about future periods.
