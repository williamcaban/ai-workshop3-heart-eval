---
title: AI Workshop 3 - How evaluation design changes conclusions (Heart Failure Prediction)
type: project-state
workspace: phd-aai
visibility: public
tokens: ~2000
tags: [coursework, evaluation-design, distribution-shift, cost-sensitive]
refs: []
updated: 2026-12-03
---

# Workshop 3 experiment design

**Question.** For one prediction task and one set of models, which conclusions change when only the evaluation design changes?

## Data
`heart.csv`, Kaggle `fedesoriano/heart-failure-prediction`, 918 rows, 11 features, SHA-256 `948420b0...7a67aa49b`. Not committed.

| Property | Value | Consequence |
|---|---|---|
| Target prevalence | 55.3% (508 positive) | Far above a screening population; "everyone positive" is a serious baseline |
| NaN / duplicate rows | 0 / 0 | The file looks clean, but see the next rows |
| `Cholesterol = 0` | 172 rows (18.7%); prevalence 88.4% vs 47.7% | Hidden missingness that predicts the label |
| `RestingBP = 0` / negative `Oldpeak` | 1 / 13 rows | The first is impossible; the second is left as recorded |
| Sex | 725 M (63.2% positive), 193 F (25.9%) | About 10 positive women in a 20% test split |
| Age <55 / >=55 | 471 (41.8% positive) / 447 (69.6%) | An age split also shifts prevalence by 28 points |
| Women >=55 / <55 positives | 33 / 17 | Age x sex cells are very small |

**Source blocks (inferred from row order, no source column exists).** Verify against the UCI files before citing site names.

| Block | Rows (0-based) | n | Prevalence | Male | Chol = 0 | Mean age | Likely origin |
|---|---|---|---|---|---|---|---|
| A | 0-292 | 293 | 36% | 73% | 0% | 47.8 | Hungary |
| B | 293-415 | 123 | 94% | 92% | 100% | 55.3 | Switzerland |
| C | 416-615 | 200 | 75% | 97% | 25% | 59.4 | Long Beach VA |
| D | 616-917 | 302 | 46% | 68% | 0% | 54.4 | Cleveland / Statlog |

## Fixed across scenarios
- Models, no tuning: L2 logistic regression (C=1), random forest (500 trees, min leaf 5), histogram gradient boosting (learning rate 0.05, 150 iterations, min leaf 20). Baseline: everyone positive.
- Preprocessing, fitted on training data only: zeros in `Cholesterol` and `RestingBP` become missing and get the training median, no missingness indicator; one-hot categoricals; standardised numerics. Sensitivity arm "raw": zeros left in place.

## Scenarios
**S1, standard.** Stratified random 80/20, accuracy at threshold 0.5, repeated over 200 seeds. One seed is what the workshop describes; 200 show how much that one number depends on the draw. Also: recall by sex.

**S2, age shift.** "Train <55, test >=55" against the S1 number confounds training population, test population, prevalence and training size. So the test patients are held fixed: 5-fold, 20 repeats over the target age group, with three training sources of equal size (80% of the target group's n, capped by availability):
- *within*: other folds of the target group
- *shifted*: sampled from the other age group
- *mixed*: sampled from everyone outside the test fold

Run in both directions. Report AUC, accuracy, recall, specificity, Brier, and observed minus mean predicted risk. The naive one-shot split is reported beside it.

**S3, cost-weighted.** Expected cost per patient = (r x FN + FP) / N, with r = 5 as primary and 1, 2, 10, 20 as sensitivity. Same 200 splits as S1. Thresholds: 0.5; theoretical 1/(1+r); tuned on 5-fold out-of-fold predictions inside the training set (never on test). Compared with everyone positive. Re-weighted to 10% prevalence as a deployment what-if (assumes sensitivity and specificity carry over).

**S4, extension: leave one source block out.** Train on three blocks, test on the fourth, both preprocessing arms.

## Hypotheses (written after data profiling, before any model was fitted)
| ID | Prediction | Rejected if |
|---|---|---|
| H1 | S1 accuracy depends heavily on the seed and no model dominates | the 95% seed range is under 0.07, or one model wins over 80% of seeds |
| H2 | On the same patients >=55, young-trained models lose little ranking but are miscalibrated (risk underestimated) | AUC loss over 0.05, or observed minus predicted risk under 0.05 |
| H3 | At r = 5 the threshold matters more than the model | cost saved by tuning the threshold is smaller than the best-to-worst model gap at 0.5 |
| H4 | At r >= 10 no model beats everyone positive by much | best model saves over 20% of that baseline's cost |
| H5 | Leave-block-out is worse than random split, and raw zeros help random split more than leave-block-out | mean block AUC is not below S1 AUC, or the raw-minus-clean AUC gain is not larger in S1 |
| H6 | Recall is lower for women than men under S1 | mean female recall is at or above male recall |

## Assumptions and limits
1. Labels mean the same thing in every source (angiographic criteria and referral practice may differ).
2. The cost ratio is a stated value judgement, not measured; hence the sensitivity range.
3. Zero cholesterol means "not recorded".
4. Rows are independent patients; no patient identifiers exist to check this.
5. The cohort is referred, symptomatic patients; nothing here supports a screening claim.
6. Seed and fold ranges describe resampling variability on these 918 rows. They are not confidence intervals for a new population.
7. Hypotheses came after profiling, so this is a structured exploration, not a preregistration.

## Deviations
- **2026-12-03, initial run at reduced size** (set before any results were seen): S1 and S3 use 30 seeds instead of 200; S2 uses 6 repeats of 5-fold (30 fits per cell) instead of 20. S4 is unchanged. Hypotheses and rejection rules are unchanged; verdicts from this run are provisional until the full run.
- **2026-12-03, full run completed** at the designed size (200 seeds; 20 x 5 folds). The H4 rule does not name a threshold rule for "best model"; both readings are reported in `results-full/RESULTS.md`.
