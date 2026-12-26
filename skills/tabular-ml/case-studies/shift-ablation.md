# Which change helped under distribution shift?

MLE501 CNC maintenance. A is the labeled source line and B is the target. These are saved notebook results from different pipelines. Compare variants within each experiment. Treat previously inspected B results as descriptive.

## Group 1, sections 3.4 and 5 — isolate representation

On B, raw inputs gave F1 0.627 at 0.5 and 0.667 after threshold adjustment. Mechanical features gave 0.776 and 0.782 respectively. With mechanical features and threshold adjustment, adding reweighting gave 0.777. Group 1 disclosed early inspection of B labels.

Start with engineering units. Compare temperature difference, power (torque × rpm × 2π/60) and tool wear × torque against raw readings. Fit any failure cut points inside each training fold. Keep a simple rule using the same features as a comparator. Here the largest difference came from representation. The value of threshold tuning depended on that representation.

## Group 2, sections 3.1–3.2 — preserve support

OOF domain AUC fell from 0.8151 to 0.7055 with the physics-based representation. Relative effective sample size rose from 41.59% to 60.41%. Raising the latter weights to power 0.35 gave 94.35% for fitting. The group retained full-strength physics weights for scoring.

A smaller exponent moves weights toward uniformity. Even constant weights maximize ESS. Check residual imbalance and failure prediction together. Removing raw temperatures changes what the ratio adjusts for. Verify that absolute temperature has no important residual effect at fixed temperature difference. Compare exponents on the same validation objective and keep weight scale consistent when regularization depends on it.

## Group 4, sections 3.2–4.2 — decide where weights enter

The group used 11,200 A training rows and 2,800 A validation rows. Training ESS was 3,042. Their selected strategy S2 kept population weights out of model fitting and used them for OOF threshold selection. The final RF threshold was 0.65. This is a useful option when weighted fits are unstable. The validation set participated in selection.

For a new comparison freeze the representation, splits and class weighting. Cross ordinary and weighted fitting with ordinary and weighted OOF threshold selection. Add a fixed threshold reference. Reuse scores across threshold policies for each fit. Evaluate every policy on the same untouched rows with both ordinary and common target-weighted metrics. Record calibration, recall, alert count and effective sample size. Introduce tempering or [source trimming](source-trimming.md) separately. Retain a simpler policy when improvements depend on a single split.
