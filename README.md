# How evaluation design changes conclusions

A coursework experiment on the Kaggle Heart Failure Prediction dataset
(`fedesoriano/heart-failure-prediction`, 918 rows). The prediction task and models stay fixed;
only the evaluation design changes.

> **Preliminary.** Results come from a reduced initial run (30 seeds; 6 x 5 folds). Hypothesis
> verdicts are provisional until the full-size run.

| Scenario | Design |
|---|---|
| Standard | Repeated stratified 80/20 splits, accuracy and related metrics |
| Age shift | Same test patients, training drawn from within or across age groups |
| Cost-weighted | Missed cases cost more than false alarms; three threshold rules |
| Source shift (extension) | Leave one inferred source block out |

## Initial results

[Provisional verdicts](results-n30/RESULTS.md)

![Scenario 1](results-n30/s1_standard.png)
![Scenario 2](results-n30/s2_age_shift.png)
![Scenario 3](results-n30/s3_cost.png)
![Scenario 4](results-n30/s4_source_shift.png)

## More

- [DELIVERABLES.md](DELIVERABLES.md): draft written interpretation (provisional)
- [design.md](design.md): data profile, models, scenarios, hypotheses and limits
- [AGENTS.md](AGENTS.md): how to run and continue the work

The dataset is not included. Nothing here supports a clinical or screening claim.
