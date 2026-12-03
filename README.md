# How evaluation design changes conclusions

A coursework experiment on the Kaggle Heart Failure Prediction dataset
(`fedesoriano/heart-failure-prediction`, 918 rows). The prediction task and models stay fixed;
only the evaluation design changes.

> **Coursework exploration.** A team class exercise, delivered and presented on 2026-12-03.
> Results come from the full design (200 seeds; 20 x 5 folds). The reduced initial run is kept in
> `results-n30/`.

| Scenario | Design |
|---|---|
| Standard | Repeated stratified 80/20 splits, accuracy and related metrics |
| Age shift | Same test patients, training drawn from within or across age groups |
| Cost-weighted | Missed cases cost more than false alarms; three threshold rules |
| Source shift (extension) | Leave one inferred source block out |

## Results

| Evaluation | What it shows |
|---|---|
| Random split | Mean accuracy 0.86-0.87, but 95% of splits span 8-9 points. Recall 0.69-0.79 for women against 0.90-0.92 for men (about 10 diseased women per test set) |
| Age shift (patients 55+) | Training on younger patients does not lower AUC, but underestimates risk by 7-9 points |
| Cost-weighted (miss = 5 x false alarm) | At threshold 0.5 models cost 0.34-0.40 per patient (everyone positive: 0.45); tuning the threshold saves 0.09-0.13 |
| Unseen source block | Mean AUC 0.83-0.87 against 0.92-0.93 on random splits; one fit per block, blocks inferred |

Of six hypotheses, five were not rejected and one (no model much beats calling everyone positive
at cost ratios of 10:1 and above) was rejected: see the [verdicts](results-full/RESULTS.md).

## Rebuild the figures

No dataset is needed:

```bash
mkdir -p /tmp/heart-figs && uv run --locked python plot.py results-full /tmp/heart-figs
```

## Figures

![Scenario 1](results-full/s1_standard.png)
![Scenario 2](results-full/s2_age_shift.png)
![Scenario 3](results-full/s3_cost.png)
![Scenario 4](results-full/s4_source_shift.png)

## More

- [DELIVERABLES.md](DELIVERABLES.md): written interpretation
- [design.md](design.md): data profile, models, scenarios, hypotheses and limits
- [AGENTS.md](AGENTS.md): how to run and continue the work

The dataset is not included. Nothing here supports a clinical or screening claim.
