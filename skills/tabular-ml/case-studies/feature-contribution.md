# Which predictions did the new features improve?

MLE501 CNC maintenance, exploratory extension of Group 3's final notebook. Separate three claims. A transformation can be implemented correctly, improve distributional balance and still hurt prediction.

## Check the transformation

Verify row alignment, units, missing values and values exactly at the cutoff. Here each flag must equal its signed distance > 0, including at zero. Check flag support by fold and cohort. Plot rates on both sides of training-derived cutoffs with counts and held-out outcomes when available.

For population weighting, overlay empirical CDFs of A, weighted A and B, or report the largest vertical gap. For each numeric feature use Fw(t) = sum(w_i × I[x_i ≤ t]) / sum(w_i). Compute max |Fw(t) − FB(t)| over all observed values. With unit weights this gives the unweighted comparison. Zero means equal empirical distributions for this variable only. A zero mean gap alone permits very different tails. For categories compare aligned shares including missing values and report half the sum of absolute share differences.

With [the RF weights](source-trimming.md), the ambient temperature gap shrank from 0.42771 to 0.11242, the engineered temperature difference from 0.22698 to 0.15051 and power from 0.06076 to 0.02862. Tool wear worsened from 0.00921 to 0.01539. Check joint support and subgroup failures before interpreting closer marginals as better transfer.

## Test incremental predictive value

Use Group 3's physical_frame, PhysicalFeatures and boost() from cells 22 and 25. Refit the same HGB on the same three stratified shuffled folds of A (seed 501). Learn limits on each training fold. Compare predictions on all 14,000 held-out A rows at a fixed 0.50 cutoff. The baseline includes raw inputs, category indicators and three mechanical features. Report pooled average precision (AP), F1 and F1 with the same frozen population weights. B labels are excluded.

| Added to baseline | AP | F1 | Weighted F1 |
|---|---:|---:|---:|
| Nothing | 0.64670 | 0.73477 | 0.76210 |
| Five signed distances | 0.65455 | 0.76036 | 0.77745 |
| Five flags | 0.67083 | 0.77130 | 0.78854 |
| Both | 0.65944 | 0.76992 | 0.78956 |

Adding flags to baseline corrected 109 mistakes and introduced 15. Adding them to distances corrected 42 and introduced 18. Adding distances to flags corrected 12 and introduced 15. The last change slightly improved weighted F1 while lowering ordinary F1 and AP. Decide using the declared objective.

## Challenge each flag

Remove one flag from the full model, retain its distance and retrain. Count changes when restoring the flag. Match predictions by row ID. A correction is a wrong decision becoming correct. A regression is the reverse.

| Flag restored | Corrected | Regressions | F1 change | Folds with higher F1 |
|---|---:|---:|---:|---:|
| Low power | 12 | 13 | −0.00084 | 1/3 |
| High power | 24 | 8 | +0.00585 | 3/3 |
| Insufficient cooling | 29 | 12 | +0.00646 | 3/3 |
| Wear | 10 | 7 | +0.00115 | 1/3 |
| Overload | 18 | 13 | +0.00168 | 2/3 |

High power and cooling show the most consistent gains. Test dropping low power on fresh folds. Removing both the low-power flag and its distance raised F1 to 0.77423 in this screen. Removing both overload columns reduced F1 to 0.75512. A redundant encoding can conceal the value of the underlying signal. These contrasts depend on the other columns and cannot be added together.

## Reuse the test

- Name the expected improvement and affected population before fitting. Compare a refitted baseline, the added family and targeted removals. Check interactions and alternatives for correlated features. Domain RF importance measures origin separability. Held-out grouped permutation on the outcome model measures fitted reliance. Refitting measures incremental value after substitutes can adapt.
- Save paired scores and decisions. Separate recovered misses, new misses, avoided false alarms and new false alarms. For probability outputs compare proper losses, for ranking compare top-k changes, and for regression compare paired losses and tails. A score change alone does not establish utility.
- Keep the decision rule fixed to isolate the feature effect. If thresholds will be retuned, repeat selection inside training and assess the full policy separately. Use rolling backtests when reliable dates and label availability permit them. This example uses cross-validation without chronology.
- Prefer evidence of reproducible benefit on the intended objective or a prespecified critical subgroup. Treat weak or contradictory results as unresolved. Confirm any selected subset on fresh data or with nested selection. Consider runtime after establishing value.
