# Audit raw sources and joins

Build a compact ledger per source with grain, key, row and unique-key counts, time range and timezone, missingness, invalid values, units and availability time. Read identifiers as strings. Inspect duplicate keys before resolving them, especially when duplicates are revisions.

For each join:

1. Establish the left prediction key, including cutoff for snapshots. Check null keys on both sides. Some libraries match nulls together.
2. Filter events to those visible at that prediction. Resolve dimension revisions as of the cutoff. Aggregate each child table separately before joining to avoid multiplying line items by calls.
3. Assert the intended relationship, for example pandas merge with validate="many_to_one" for a dimension. Check left key multiplicities, order where required, and totals of untouched measures. Equal row counts alone can hide replacements.
4. Measure unmatched left keys, orphan children and coverage by period and population. Preserve a match indicator before filling defaults. Trace a matched, unmatched and multi-event example.

Reconcile line totals with invoices using documented discounts, shipping, taxes and rounding. Investigate negative quantities as possible returns. Separate missing source, no event, unknown outcome and true zero. Compare train and scoring schemas, category novelty and timestamp precision. Report affected counts and the policy applied to each anomaly.

Which history should count most? See [Home Credit event-level versus loan-level aggregation](../case-studies/home-credit.md).
