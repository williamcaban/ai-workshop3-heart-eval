# How evaluation design changes conclusions

A coursework experiment on the Kaggle Heart Failure Prediction dataset
(`fedesoriano/heart-failure-prediction`, 918 rows). The prediction task and models stay fixed;
only the evaluation design changes.

> **Preliminary.** The design and code are here. There are no results yet: no run has been
> completed and checked, and no hypothesis has been tested.

| Scenario | Design |
|---|---|
| Standard | Repeated stratified 80/20 splits, accuracy and related metrics |
| Age shift | Same test patients, training drawn from within or across age groups |
| Cost-weighted | Missed cases cost more than false alarms; three threshold rules |
| Source shift (extension) | Leave one inferred source block out |

- [design.md](design.md): data profile, models, scenarios, hypotheses and limits
- [AGENTS.md](AGENTS.md): how to run and continue the work

The dataset is not included. Nothing here supports a clinical or screening claim.
