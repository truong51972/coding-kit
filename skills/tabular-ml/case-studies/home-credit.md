# Home Credit — what should count as one observation in a history feature?

Use this case when a prediction row has several accounts, orders or visits and each has its own event history.

## Competition evidence

The [Home Credit Default Risk first-place write-up](https://www.kaggle.com/competitions/home-credit-default-risk/discussion/64821) describes aggregating different slices of historical data. One example filters installment records by a relative due-date window, averages paid amount minus scheduled amount within each previous loan (SK_ID_PREV), then averages loan summaries for each current application (SK_ID_CURR). The team also reported a useful estimated interest-rate feature. The write-up does not isolate the incremental gain of each feature on a new population.

## Why the grouping matters

Suppose one loan has nine settled installments with zero payment gap. A second has one settled installment with a gap of −100. The event-weighted mean is −10. The equal-loan mean is −50. The former describes a typical installment, the latter a typical loan. This example is synthetic. Keep both hypotheses separate and retain the support counts.

## Proposed experiment

1. Start with a frozen application-only baseline. Define the application key and prediction cutoff. Restrict historical facts by event time **and** availability time. A past due date does not establish that a later payment was known. Compare mature installments under a common observation rule. Track overdue, pending and missing records separately.
2. Verify the grain before subtracting amounts. If multiple rows represent partial payments, sum eligible payments per scheduled installment and count the scheduled amount once. Check revisions, reversals and currency. Reconcile an example by hand.
3. Aggregate each child table independently. Compare event-weighted summaries, equal-loan summaries and recent versus older history. Choose windows inside development data. Preserve counts, recency and match indicators. For an applicant without history, a missing rate carries different information from zero late payments.
4. [Audit every join](../references/data-audit.md). Require one feature row per application and unchanged application keys, labels and row counts after each left join. Adding an unrelated bureau record must leave payment summaries unchanged. Adding a payment posted after cutoff must leave the earlier prediction unchanged.
5. On identical eligible rows, add each source separately and remove it from the full model. Compare paired changes in the primary metric, probability quality and decisions for sparse versus rich histories. Use chronological splits for future applications and grouped splits when deployment requires unseen borrowers.

**Decision.** Retain a source when it improves held-out outputs under realistic coverage. If gains appear only for long histories, benchmark a fallback for new applicants. Investigate any gain that disappears after correcting duplicated joins or enforcing reporting delays.
