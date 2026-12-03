# Full run (200 seeds; 20 x 5 folds)

| ID | Verdict | Evidence | Initial run (30 seeds) |
|---|---|---|---|
| H1 seed dependence, no dominant model | Not rejected | 95% range of accuracy 0.082-0.092 (limit 0.07); no model wins over 43% of seeds | Borderline |
| H2 age shift keeps ranking, miscalibrates | Not rejected | Patients >=55: no AUC loss; young-trained models underestimate risk by 0.071-0.086 | Same |
| H3 threshold matters more than model at 5:1 | Not rejected | Model gap at 0.5: 0.063; tuning saves 0.089-0.133 | Same |
| H4 no model much beats everyone positive at >=10:1 | Rejected, because of 10:1 | Best tuned saving 26.6% at 10:1 (limit 20%). At 20:1: 17.7% tuned, but about 21% for the forest at the theoretical threshold | Rejected (28%, 20.9%) |
| H5 source shift is harder; raw zeros help random split more | Not rejected, weakly | Mean block AUC 0.83-0.87 vs 0.92-0.93; raw-zero effects all under 0.007 | Same |
| H6 lower recall for women | Not rejected | 0.69-0.79 vs 0.90-0.92, about 10 positive women per test split | Same |

The H4 rule does not say which threshold rule defines "best model"; at 20:1 that choice decides
which side of the limit the result falls on. Ranges are resampling spread on 918 rows, not
confidence intervals. S4 is one fit per block and model, so it is unchanged from the initial run.
