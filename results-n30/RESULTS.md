# Initial run (30 seeds; 6 x 5 folds) - provisional

| ID | Verdict | Evidence |
|---|---|---|
| H1 seed dependence, no dominant model | Borderline | 95% range of accuracy: boosting 0.077, forest 0.074, logistic 0.069 (limit 0.07). No model wins over 40% of seeds on accuracy |
| H2 age shift keeps ranking, miscalibrates | Not rejected | Patients >=55: no AUC loss; young-trained models underestimate risk by 0.070-0.085 |
| H3 threshold matters more than model at 5:1 | Not rejected | Model gap at 0.5: 0.058; tuning saves 0.091-0.127 |
| H4 no model much beats everyone positive at >=10:1 | Rejected | Best tuned saving 28% at 10:1 and 20.9% at 20:1 (limit 20%) |
| H5 source shift is harder; raw zeros help random split more | Not rejected, weakly | Mean block AUC 0.83-0.87 vs 0.92-0.93; raw-zero effects are all under 0.007 |
| H6 lower recall for women | Not rejected | 0.66-0.76 vs 0.90-0.92, with about 10 positive women per test split |

Ranges are resampling spread on 918 rows, not confidence intervals. S4 is one fit per block and model.
