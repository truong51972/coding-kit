# Can a second model catch the failures we missed?

MLE501 CNC maintenance. A is the training line, B the target line. Four flags describe wear, cooling, power and overload. A simple rule raises an alert when any flag fires.

## Group 6, sections 4.3–4.5 — compare actual decisions

The selected random forest and the four-flag rule disagreed on zero of 6,000 B rows. Both achieved F1 0.7826. Switching between these two frozen decisions cannot rescue a single miss on this batch. Scores may still differ enough to matter under another capacity constraint.

The MLP achieved F1 0.7723 at its A-selected threshold. Its best retrospective B threshold gave 0.7830. This is a diagnostic of threshold sensitivity. Deploying the retrospective optimum would use evaluation labels. Repeat training across seeds and estimate any threshold change on independent calibration data. A paired bootstrap of fixed predictions omits training variability.

## Groups 1 and 5, sections 4.3 and 4.2 respectively — test the unflagged region

Group 1 found 258 failures among 13,044 unflagged A rows and reported ROC-AUC 0.518 ± 0.050 there. Group 5's fold-fitted residual MLP and XGBoost achieved A ROC-AUC 0.500 and 0.510. Their precision-recall areas were near the local failure prevalence of roughly 2%. This weak evidence supports stopping with the available features. It does not prove the misses are random or mislabeled.

To reproduce the decision on another task:

1. Define the route using inputs available at prediction time. Compare correct and incorrect decisions within each predicted class. Report counts, local rates and direction on held-out data. Check for multiple subgroup searches.
2. Relearn the gate in each training split. For a learned stack, generate training scores out of fold. Keep stage-two validation rows out of stage-one training, threshold selection, neighbor statistics and supervised feature discovery for that split. Separate discovery, calibration and assessment sets can simplify this.
3. Compare the frozen rule, a score-only policy and a specialist at equal workload. Measure both the routed subset and the whole pipeline. Count newly caught failures, lost detections and new false alarms. Keep assessment labels intact. Investigate suspicious records with independent evidence.

## Group 5, section 4.7 — price the next detection

Group 5 repeatedly inspected B during development. Use its workload calculation as a retrospective illustration. Two XGBoost thresholds chosen on A targeted 75% and 80% recall. On B they required 471 and 977 inspections and caught 360 and 371 failures. The second reached only 371/477 = 77.8% recall.

For these nested alert sets, 506 extra checks caught 11 extra failures, or **46 checks per additional detection**. The other 495 were false alarms. With nonnested sets, report gained and lost cases separately. If net detections do not increase, report that fact instead of dividing by zero.

Compare marginal workload with inspection capacity, prevention effectiveness and missed-failure cost. If the extra alerts offer little value, prioritize a new measurement or a separate maintenance policy and validate it prospectively.
