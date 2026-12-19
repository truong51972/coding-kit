# Bound experiment cost

Record the design in [an experiment manifest](../assets/experiment-template.yaml) or the existing project tracker. Version raw inputs, code, feature definitions, split membership, environment, seeds, metric definitions, calibration and threshold policy. Keep private identifiers in the authorized environment.

Estimate raw combinations by multiplying family sizes. Count valid unique combinations after constraints. For each outer search and final development search, budget approximately inner folds × (screen candidates × screen settings + shortlisted candidates × tuning settings), plus refits, calibration and discovery. For example, 81,920 screens and six candidates with 35 settings require 82,130 evaluations per split if none are reused. Full tuning would require 2,867,200.

Time a representative pilot including expensive transformations and disk writes. Measure peak memory per worker and checkpoint size. Bound concurrent workers by memory and CPU. Limit inner estimator or BLAS threads when parallelizing outer jobs. Give a runtime range with assumptions. If constrained, reduce redundant transformations or sample configurations before sacrificing assessment quality.

Cache training-fitted transformations only within identical fit scopes. Key predictions by input and code fingerprints, row order, splits, parameters and seeds. Key derived summaries additionally by label and scoring policy. Write checkpoints atomically, validate shape, IDs and finite values on resume, and invalidate dependent outputs on changes. Compare a resumed subset with a clean run. Record convergence warnings, failures and missing candidates before ranking.
