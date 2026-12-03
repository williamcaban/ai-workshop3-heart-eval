# Workshop 3: How evaluation design changes conclusions

**Task.** Predict heart disease (`HeartDisease`) from 11 clinical features, 918 patients, 55.3% positive.
**Models, untuned.** Logistic regression, random forest, histogram gradient boosting.
**Run.** Full design: 200 random splits (Scenarios 1 and 3), 20 x 5 folds (Scenario 2). Ranges describe resampling spread, not confidence intervals.

## 1. Three evaluation scenarios

| Scenario | Design | Rationale |
|---|---|---|
| S1 Standard | Stratified random 80/20, accuracy at threshold 0.5, repeated over 200 seeds | The common default. Repetition shows how much one figure depends on the split |
| S2 Age shift | Test patients of one age group (split at 55) with models trained on the same group, the other group, or mixed ages, at equal training size | Asks whether a model carries across ages without also changing the test patients or training size |
| S3 Cost-weighted | Cost per patient = (r x FN + FP) / N, r = 5 (also 1, 2, 10, 20); thresholds 0.5, 1/(1+r), or tuned inside the training data | A missed case is worse than an extra test. The ratio is a value judgement, so a range is reported |

An extension (S4) trains on three of four source blocks, inferred from row order, and tests on the fourth.

## 2. How the same model is judged

Random forest, followed across the scenarios:

| Scenario | Metric | Rewards | Penalises | Ignores or hides | Result | Conclusion one would draw |
|---|---|---|---|---|---|---|
| S1 | Accuracy (AUC, recall alongside) | Correct labels on a familiar mix | Any error, equally | Error type, subgroups, transfer | Accuracy 0.87, AUC 0.93, recall 0.91 | "A good model" |
| S2 | AUC and calibration, patients 55+, trained under 55 | Ranking and honest risk estimates | Mis-ordered patients and mis-stated risk | Costs, sites | AUC 0.88; risk underestimated by 0.086; recall 0.87 against 0.93 when trained on 55+ | "Ranks well, but its probabilities and threshold do not carry over" |
| S3 | Cost at 5:1, threshold 0.5 | Avoiding missed cases | A miss, five times more than a false alarm | Calibration, subgroups | Cost 0.34, against 0.45 for calling everyone positive | "Only modestly better than no model" |
| S3 | Cost at 5:1, threshold 1/6 | Same | Same | Same | Cost 0.26; accuracy falls from 0.87 to 0.78; false alarm rate rises from 0.19 to 0.48 | "Lower accuracy, better decisions under this cost" |

## 3. Interpretation

**Scenario 1.** Mean accuracy was 0.858 to 0.865 across models, far above the 0.55 of calling everyone positive. The figure is less stable than it looks: the central 95% of splits spanned about 8 to 9 points, and no model won more than 43% of splits on accuracy. The average also hid a large gap: recall was 0.69 to 0.79 for women against 0.90 to 0.92 for men. With only about 10 diseased women in each test set, the size of the gap is uncertain, but the headline number gives no hint of it. Nor does it reveal a data trap: 172 patients have cholesterol recorded as zero, and 88% of them have heart disease against 48% of the rest. Treating the zeros as real values raised accuracy only slightly (under 1 point), but any such gain would reflect how data were recorded, not physiology.

**Scenario 2.** A simple "train under 55, test 55 and over" split gave accuracy of 0.81 to 0.83 and AUC of about 0.88, which looks like a failure to generalise. The controlled comparison changes that reading. On the same older patients, models trained on older patients reached AUC of only 0.84 to 0.87, no better than models trained on younger ones: older patients are harder to rank whatever the training source. What did not transfer was calibration. Models trained on younger patients underestimated older patients' risk by 7 to 9 points, and recall at 0.5 fell by about 6 to 7.5 points. In the reverse direction they tended to overestimate risk. A likely contributor is the difference in prevalence between the groups (42% against 70%), though this design does not isolate it. Features that might also fail to carry over include maximum heart rate (which normally declines with age), cholesterol and resting blood pressure, whose relation to disease may differ between age groups. These are untested hypotheses: the experiment did not analyse individual features.

**Scenario 3.** At threshold 0.5 and a 5:1 cost ratio, the models cost 0.34 to 0.40 per patient, only 9 to 23% less than the 0.45 of calling everyone positive; at 10:1 and 20:1 they were worse than that baseline. Lowering the threshold changed the verdict: tuning it saved 0.09 to 0.13, more than the 0.06 gap between the best and worst model at 0.5. The gain is bought with false alarms. It also depends on prevalence: re-weighted to 10% disease, the random forest costs 0.21 at threshold 0.5 and 0.44 at 1/6. A threshold chosen on this referred population should not be carried to screening without recalibration. This re-weighting assumes sensitivity and specificity stay the same.

A model with lower accuracy can also be the better one. At a 10:1 ratio with the theoretical threshold 1/11, the random forest was less accurate than gradient boosting (0.72 against 0.82) but cheaper (0.31 against 0.34 per patient). This depends on the threshold rule: with tuned thresholds the two were nearly tied on both.

**Extension (source shift).** Mean AUC on held-out blocks was 0.83 to 0.87, against 0.92 to 0.93 on random splits, and ranged from 0.76 to 0.96 by block and model. Logistic regression had the highest mean, although the random forest led the random-split AUC. Each cell is a single fit and the blocks are inferred, so this is indicative only.

## 4. Reflection: which scenario in a real clinical setting?

I would not choose only one. The decision metric should be cost-weighted (S3), because it is the only one that states what an error is worth, with the ratio set by clinicians and the threshold chosen on local data. It should be measured on a hospital or period the model has not seen, and reported with recall by sex and age, with counts, and with calibration. A random split with accuracy remains useful as a development check. Nothing here supports clinical use: the cohort is small, pooled and referred, women are scarce, and no external validation was done.

## 5. Limitations

- At a 20:1 cost ratio, whether the best model saves more than 20% over calling everyone positive depends on how its threshold is chosen (see [RESULTS.md](results-full/RESULTS.md)).
- Zero cholesterol and blood pressure were treated as missing and median-imputed.
- Models were not tuned.
- Hypotheses were written after data profiling, so this is exploration, not preregistration.

## AI-use disclosure

An AI assistant (Claude) helped design the experiment, write the code, run it, plot the results and draft this text. The author is responsible for reviewing and verifying the content.
