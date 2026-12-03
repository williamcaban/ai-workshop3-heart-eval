# AGENTS.md - Workshop 3: how evaluation design changes conclusions

Instructions for any agent or harness that reuses or continues this experiment.

## Design intent

The coursework (AI Workshop 3) teaches that evaluation choices are research decisions. Hold the
prediction task and the models fixed, change only the evaluation design, and report which
conclusions change.

- **The comparison is the product.** This is not a leaderboard. Do not tune models to raise scores.
- **The workshop does not require running code.** It asks for LLM-assisted reasoning. The run adds
  evidence behind that reasoning.
- **One change at a time.** S2 keeps the test patients fixed and equalises training size, because a
  plain "train <55, test >=55" split also changes the test population, prevalence and sample size.
- **No test-set choices.** Imputation and scaling are fitted on training data; thresholds are tuned
  on out-of-fold training predictions.
- **Show variability.** A single split is reported as one draw among many.

| Scenario | Design | Question |
|---|---|---|
| S1 standard | Stratified 80/20, 200 seeds, threshold 0.5 | How much does one accuracy figure depend on the draw, and what does it hide? |
| S2 age shift | Same test patients; training from within, shifted or mixed age groups; both directions | Does ranking or calibration degrade across age groups? |
| S3 cost-weighted | FN:FP cost ratio 1, 2, 5 (primary), 10, 20; three threshold rules; all-positive baseline | Does the preferred model or threshold change? |
| S4 extension | Leave one inferred source block out | Does performance transfer to an unseen source? |

[design.md](design.md) is the authority for data profile, models, preprocessing, hypotheses H1-H6
and limits. Read it before changing anything. If this file and `run.py` disagree, report it.

## Files

| File | Role |
|---|---|
| `design.md` | Experiment design |
| `run.py` | All scenarios; writes CSVs and prints summaries |
| `pyproject.toml`, `.python-version`, `uv.lock` | Locked environment |
| `.venv/` | Local environment, git-ignored |

## How to run

Run every command from this folder. Use `uv` only; do not `pip install` into system Python.

```bash
uv sync --locked
```

**Data.** Kaggle `fedesoriano/heart-failure-prediction`, file `heart.csv` (918 rows). It is not in
the repository. Ask the author for it, or for permission before downloading. Never commit it
(`.gitignore` excludes `*.csv`); keeping it outside the repository is preferred. Verify it:

```bash
shasum -a 256 /path/to/heart.csv
```

Expected: `948420b084d8a3a0ca42b8419fce9aee175879e43f8aedf712377899a67aa49b`

**Sizes.** Initial runs add `--seeds 30 --repeats 6`; omit both for the full design (200 and 20).
The sizes used are written to `config.json` in the output folder. `log.txt` prints every 5th seed.

**Run.** Check first that no other run is active (`pgrep -fl run.py`). The output folder must exist
and should be outside the repository.

```bash
mkdir -p /tmp/heart-out && uv run --locked python run.py /path/to/heart.csv /tmp/heart-out > /tmp/heart-out/log.txt 2>&1
```

Runtime is long (well over 30 minutes observed while two runs shared one laptop), mostly from the
500-tree forest refitted across 200 seeds. `log.txt` shows seed progress, then `age ...`.
CSVs are written only at the end. Thread oversubscription is a suspected, untested cause; setting
`OMP_NUM_THREADS=1` is worth timing. Run it in the background.

To limit thread contention, prefix the run with
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 LOKY_MAX_CPU_COUNT=4`.
Its effect on runtime has not been measured yet.

To add a dependency, use `uv add <package>==<version>` and keep `uv.lock` with the change.

## Outputs

| File | One row per | Key columns |
|---|---|---|
| `s1.csv` | seed, model, preprocessing arm | `acc`, `auc`, `recall`, `spec`, `brier`, `obs_minus_pred`, `recall_F`, `recall_M`, `npos_F`, `npos_M` |
| `s2.csv` | target age group, training source, model, fold | `n_train` plus the metrics above |
| `s2_naive.csv` | one-shot age split, model | metrics |
| `s3.csv` | seed, model, cost ratio `r`, threshold rule | `t`, `cost`, `acc`, `fnr`, `fpr`, `cost10` (10% prevalence what-if) |
| `s4.csv` | held-out block, arm, model | `n`, `prev`, metrics |

Arms: `clean` (zero cholesterol and blood pressure treated as missing) and `raw`. S2 and S3 use
`clean` only. `all_pos` in `s3.csv` is the everyone-positive baseline.

## Status (2026-12-03)

- Done: design, `run.py`, locked environment.
- **Not done:** no completed run has been checked, no results recorded, no figures, no written
  interpretation. Treat every hypothesis as untested.
- This folder is its own public git repository. Do not add data, credentials, machine paths or
  personal details.

## Next steps

1. Finish one run and confirm the data checksum.
2. Plot, from the CSVs, with a `plot.py` in this folder:
   - S1: distribution of accuracy over seeds per model, with the all-positive baseline; recall by sex.
   - S2: AUC and observed-minus-predicted risk by training source, for each target group.
   - S3: cost against ratio `r` by model and threshold rule, with the all-positive baseline.
   - S4: AUC per held-out block against the S1 mean.
3. Mark each of H1-H6 as supported or rejected using the rejection rules in `design.md`.
4. Write the workshop deliverables: three scenarios with rationale, a comparison table (metric,
   rewards, penalises, conclusion), one paragraph of interpretation per scenario, and a short
   reflection on which scenario to use clinically and why.

## Rules for interpretation

- Report numbers only from output files of a run you can point to. Label examples as hypothetical.
- Seed and fold ranges describe resampling variation on 918 rows. They are not confidence intervals
  for a new population.
- Source blocks are inferred from row order. Do not name sites as fact without checking the UCI files.
- Hypotheses were written after data profiling: call this structured exploration, not preregistration.
- The cohort is referred patients. Make no screening or clinical-readiness claim.
- Female positives per test split are about 10. Show counts beside any recall by sex.
- Do not edit hypotheses or rejection rules after seeing results; add a dated deviation note instead.
