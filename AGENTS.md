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
| `plot.py` | Figures and hypothesis numbers from a run folder |
| `results-n30/`, `results-full/` | Initial and full runs: figures, verdicts, logs and per-split metric CSVs |
| `pyproject.toml`, `.python-version`, `uv.lock` | Locked environment |
| `.venv/` | Local environment, git-ignored |

## How to run

Run every command from this folder. Use `uv` only; do not `pip install` into system Python.

```bash
uv sync --locked
```

**Data.** Kaggle `fedesoriano/heart-failure-prediction`, file `heart.csv` (918 rows). It is not in
the repository. Ask the author for it, or for permission before downloading. Never commit it
(`.gitignore` excludes `*.csv` except the run metrics in `results-*/`); keeping it outside the repository is preferred. Verify it:

```bash
shasum -a 256 /path/to/heart.csv
```

Expected: `948420b084d8a3a0ca42b8419fce9aee175879e43f8aedf712377899a67aa49b`

**Rebuild figures without the data:** `uv run --locked python plot.py results-full <figdir>`
(the folder must exist).

**Sizes.** Initial runs add `--seeds 30 --repeats 6`; omit both for the full design (200 and 20).
The sizes used are written to `config.json` in the output folder. Progress bars (one per stage) go
to stderr; omit the `2>&1` redirect to watch them in the terminal.

**Run.** Check first that no other run is active (`pgrep -fl run.py`). The output folder must exist
and should be outside the repository.

```bash
mkdir -p /tmp/heart-out && uv run --locked python run.py /path/to/heart.csv /tmp/heart-out > /tmp/heart-out/log.txt 2>&1
```

With the thread limits below, the full run took about 20 minutes on a 10-core laptop that was
also running another copy; without them it was far slower. Most time is the 500-tree forest. With `2>&1`, the bars are written into `log.txt`.
CSVs are written only at the end. Run it in the background.

To limit thread contention, prefix the run with
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 LOKY_MAX_CPU_COUNT=4`.
Load from other processes also varied, so the exact speed-up is not measured.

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

## Key results (full run)

Authority: [results-full/RESULTS.md](results-full/RESULTS.md) and the CSVs beside it.

| ID | Verdict | Headline numbers |
|---|---|---|
| H1 | Not rejected | Accuracy 0.858-0.865; 95% of seeds span 0.082-0.092 |
| H2 | Not rejected | Patients 55+: no AUC loss; young-trained models underestimate risk by 0.071-0.086 |
| H3 | Not rejected | At 5:1, model gap at 0.5 is 0.063; tuning saves 0.089-0.133 |
| H4 | Rejected (on 10:1) | Best tuned saving 26.6% at 10:1; at 20:1 the reading depends on the threshold rule |
| H5 | Not rejected, weakly | Block AUC 0.83-0.87 vs 0.92-0.93; raw-zero effects under 0.007 |
| H6 | Not rejected | Recall women 0.69-0.79, men 0.90-0.92 |

## Status (2026-12-03)

- Done: design, `run.py`, `plot.py`, locked environment, initial run (`results-n30/`) and full run
  (`results-full/`: figures and verdicts).
- Drafted: workshop deliverables in [DELIVERABLES.md](DELIVERABLES.md), updated to the full run;
  the author has not yet reviewed them.
- This folder is its own public git repository. Do not add data, credentials, machine paths or
  personal details.

## Next steps

1. Finish the author review of `DELIVERABLES.md`. Open points, for the author: agreement with
   the clinical reflection, how to justify the 5:1 ratio, submission format, and the AI-use
   disclosure. Scenario 2's feature discussion is hypothesis only (not analysed).
2. Optional: verify the inferred source blocks against the original UCI files; give S4 a spread
   (for example by bootstrapping each held-out block); state which threshold rule H4 refers to as
   a dated deviation note.

## Rules for interpretation

- Report numbers only from output files of a run you can point to. Label examples as hypothetical.
- Seed and fold ranges describe resampling variation on 918 rows. They are not confidence intervals
  for a new population.
- Source blocks are inferred from row order. Do not name sites as fact without checking the UCI files.
- Hypotheses were written after data profiling: call this structured exploration, not preregistration.
- The cohort is referred patients. Make no screening or clinical-readiness claim.
- Female positives per test split are about 10. Show counts beside any recall by sex.
- Do not edit hypotheses or rejection rules after seeing results; add a dated deviation note instead.
