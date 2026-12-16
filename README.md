# Chatbot Personalization, 24/7 Availability and Repurchase Intention in Online Consumer Electronics

**Authors:** Kubantov Mukhamedzhan, Rakhimbek Baizhan  
**Course:** Research Methods (Task 2 and Task 3)
## Overview

This repository accompanies a quantitative survey study on how AI chatbot personalization and perceived 24/7 availability affect customer satisfaction, brand trust and repurchase intention in online consumer electronics. It contains the methodology card, configuration, an open survey dataset (N = 115) and a reproducible analysis pipeline.

## System Requirements

- Docker (recommended), or Python 3.12 with the packages in `requirements.txt`
- Git
- About 500 MB of free disk space for the Docker image; no GPU needed

## Research Question

How do AI chatbot personalization and perceived 24/7 availability, individually and jointly, influence customer satisfaction, brand trust and repurchase intention in the online consumer electronics segment, and how is this moderated by tech-savviness and product price/complexity?

| ID | Hypothesis (alternative) | Dependent variable |
|----|--------------------------|--------------------|
| H1 | Chatbot personalization positively affects satisfaction | Satisfaction |
| H2 | Perceived 24/7 availability positively affects brand trust | Brand trust |
| H3a | Personalization x availability interaction positively affects repurchase intention | Repurchase intention |
| H3b | Tech-savviness and price/complexity moderate availability -> trust | Brand trust |

## Methodology Note

The study analyses a survey dataset with Likert items; the methodology card names PLS-SEM as the target method. This repository contains a lightweight, fully reproducible pipeline: construct scores (mean of items), reliability check (Cronbach's alpha), and one OLS model per hypothesis with standardized betas, bootstrap confidence intervals, VIF and a controls-only baseline. PLS-SEM is not implemented here, so every survey result below is an OLS estimate.

The file `data/sample/survey_sample.csv` holds the **survey dataset analysed in this study** (N = 115): 21 Likert items (7 constructs x 3 items, scale 1-5), one attention-check item, age and purchase frequency. It contains no names, e-mail addresses or other direct identifiers (`respondent_id` is a sequential label, R001-R115). Income is not available in the dataset, so it is not used as a control variable. The dataset was obtained from open data sources: the authors did not collect it, and its original source, collection procedure and license are not documented in this repository. The original file as obtained (with the multilingual question headers) is kept locally in `data/raw/` and is git-ignored. Column definitions are in [docs/data_contract.md](docs/data_contract.md).

## Repository Structure

    .
    |-- configs/config.yaml          # all settings
    |-- data/
    |   |-- sample/                  # survey_sample.csv: open survey dataset, N = 115 (tracked)
    |   |-- raw/                     # original survey file as obtained (git-ignored) and benchmark log
    |   |   `-- test_run.jsonl       # raw benchmark log (tracked)
    |   `-- processed/               # metrics_summary.csv
    |-- docs/                        # methodology card, domain model, data contract
    |-- notebooks/                   # 01_data_analysis.ipynb
    |-- reports/figures/             # fig1, fig2 (PDF and PNG)
    |-- results/                     # Task 2 outputs (git-ignored)
    |-- src/
    |   |-- benchmark.py             # Task 2 survey analysis pipeline
    |   |-- run_experiment.py        # generates the raw benchmark log
    |   |-- process_data.py          # warm-up filtering and aggregation
    |   |-- visualize.py             # publication-ready figures
    |   `-- revision_checks.py       # additional checks added after the peer review
    |-- Dockerfile
    |-- requirements.txt             # pinned dependencies
    `-- LICENSE                      # MIT

## Quickstart

**With Docker (recommended):**

```bash
docker build -t chatbot-repurchase .
docker run --rm -v "$(pwd)/results:/app/results" chatbot-repurchase
```

(PowerShell: replace `$(pwd)` with `${PWD}`.)

**Without Docker (Python 3.12):**

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/benchmark.py --config configs/config.yaml
```

Outputs are written to `results/`: `results.csv` (coefficients), `reliability.csv`, `summary.json` (including runtime and memory) and `run.log`.

## Benchmarks

Run on the survey data (N = 115, `seed: 42`, 2000 bootstrap resamples). Metrics: R-squared of the full model versus the controls-only baseline (age, purchase frequency); the guardrail is the maximum VIF among predictors (threshold 5.0).

| Hypothesis | Key term | R2 (full) | R2 (baseline) | Max VIF |
|---|---|---|---|---|
| H1 | PERS | 0.293 | 0.001 | 1.00 |
| H2 | AVAIL | 0.203 | 0.005 | 1.01 |
| H3a | PERS:AVAIL | 0.429 | 0.013 | 2.02 |
| H3b | AVAIL:TECH, AVAIL:COMPLEX | 0.223 | 0.005 | 1.32 |

Runtime: 0.926 s, peak Python memory: 0.51 MB (Python 3.12.10, N = 115 respondents). Runtime depends on the machine; the statistical outputs are deterministic for a fixed seed.

All four models pass the VIF guardrail (maximum 2.02), and each hypothesis model explains clearly more variance than the controls-only baseline (baseline R2 <= 0.013).

### Survey results

Standardized OLS coefficients of the key terms (all variables z-scored, controls included; 95% CI from 2000 bootstrap resamples):

| Hypothesis | Key term | Std. beta | 95% bootstrap CI | p | Decision (alpha = 0.05) |
|---|---|---|---|---|---|
| H1 | PERS | 0.541 | [0.399, 0.698] | <0.001 | Supported |
| H2 | AVAIL | 0.447 | [0.246, 0.644] | <0.001 | Supported |
| H3a | PERS:AVAIL | 0.107 | [-0.030, 0.242] | 0.164 | Not supported |
| H3b | AVAIL:TECH | 0.038 | [-0.215, 0.245] | 0.664 | Not supported |
| H3b | AVAIL:COMPLEX | 0.059 | [-0.144, 0.292] | 0.498 | Not supported |

H1 and H2 are supported; H3a and H3b are not supported at alpha = 0.05. The data are cross-sectional and self-reported, so the coefficients describe associations, not causal effects.

### Reliability

| Construct | Items | Cronbach's alpha | Meets 0.70 |
|---|---|---|---|
| PERS | 3 | 0.755 | yes |
| AVAIL | 3 | 0.562 | no |
| SAT | 3 | 0.608 | no |
| TRUST | 3 | 0.620 | no |
| REPUR | 3 | 0.700 | yes |
| TECH | 3 | 0.559 | no |
| COMPLEX | 3 | 0.485 | no |

Five of the seven constructs are below the 0.70 guardrail, and REPUR passes only marginally (0.7002). The pipeline logs this but does not stop.

### Limitations of the survey data

- **Measurement reliability.** With Cronbach's alpha below 0.70 for 5 of 7 constructs, coefficients that involve these constructs (especially the interaction terms) are likely attenuated by measurement error.
- **Sample.** Respondents are aged 19-30 (median 21); 41 of 115 are 19 years old. The results cannot be generalized to all online electronics shoppers.
- **Secondary data.** The dataset was obtained from open data sources and was not collected by the authors. Its collection procedure, sampling and consent are not documented here, so representativeness and response quality cannot be assessed.
- **Statistical power.** H3a and H3b have 7 regressors (5 predictors and 2 controls) for 115 respondents. For a small effect (partial f2 = 0.02, Cohen's convention) the test of one coefficient at alpha = 0.05 has a power of about 0.32 (noncentral F, lambda = f2 x N); for a medium effect (f2 = 0.15) it is about 0.98. Small interaction effects are therefore unlikely to be detected, and a non-significant result is not evidence of no effect.
- **Common-method bias.** All constructs were self-reported by the same respondent at the same time. Common-method bias was not tested and may inflate the associations.
- **Attention check.** 7 of 115 respondents failed the attention-check item (`attn_check` is not 4). They are kept in the main analysis. A sensitivity run without them (N = 108) leads to the same decision for every hypothesis. To reproduce it, copy the CSV, keep the rows with `attn_check == 4`, and point `paths.data` and `paths.results_dir` of a copy of the config to the copies.
- **Controls.** Income is not available in the dataset; the controls are age and purchase frequency (`purchase_freq`, integer codes 1-5 as provided).

## Reproducibility

- Random seed fixed in `configs/config.yaml`.
- Dependency versions pinned in `requirements.txt`; base image `python:3.12-slim`.
- Every parameter is in the config file; no values are hard-coded in the script.
- The survey results above are reproduced by `python src/benchmark.py --config configs/config.yaml`; two consecutive runs give identical `results.csv` and `reliability.csv`.

## Revision checks (peer-review follow-up)

`src/revision_checks.py` produces the additional numbers reported in the final paper. Run it from the repository root with the pinned dependencies:

```bash
python src/revision_checks.py all
```

A single step can be run with `env`, `speedup-ci`, `equivalence`, `real` or `bstab`. Outputs are written to `data/processed/`.

| Step | Output | Content |
|---|---|---|
| `env` | `environment.json` | CPU, RAM, OS, Python and NumPy versions, BLAS and thread settings of the machine that runs it |
| `speedup-ci` | `speedup_ci.csv` | 95% bootstrap CI of the speed-up S and of the p95 difference, and peak memory per load; computed from `data/raw/test_run.jsonl`, no re-measurement |
| `equivalence` | `equivalence_check.csv` | Both bootstrap implementations on identical resamples: maximum coefficient difference; two stress cases (nearly collinear and duplicated column) |
| `real` | `real_data_benchmark.csv` | The benchmark protocol (5 warm-up and 50 evaluation runs, B = 200) on the design matrices of the four survey models (N = 115) |
| `bstab` | `b_stability.csv` | Stability of the survey bootstrap intervals for B = 200, 1000, 2000 and 5000 |

`env` and `real` depend on the machine (`env` describes the machine that runs it, which is the machine of the paper's benchmark only if the benchmark log was recorded on it). `speedup-ci`, `equivalence` and `bstab` are deterministic for the fixed seed. `bstab` uses a fresh random generator (seed 42) for every model, so for the models after H1 its B = 2000 intervals differ slightly from the main survey table above, which draws all models from one generator.

## Task 3: Performance Benchmark of the Bootstrap Pipeline

### Goal

Measure how the bootstrap step of the analysis pipeline (the core of Task 2) behaves under growing load, and compare a baseline implementation with a proposed vectorized one. The measurements describe the performance of the pipeline, not the results of the survey study. The benchmark input is synthetic (generated by `src/run_experiment.py`) and is independent of the survey data.

### Methods compared

- **Baseline:** one least-squares fit per bootstrap resample inside a Python loop.
- **Proposed:** all resamples are solved in one vectorized batch (resample counts and two matrix products).

Both methods use the same seed and the same data. A formal description is in [docs/domain_model.md](docs/domain_model.md).

### Experimental protocol

- Load: 50, 100, 200, 500, 1000, 2000 and 5000 respondents (6 predictors, 200 bootstrap resamples per run).
- For every method and load: 5 warm-up runs (discarded in the analysis) and 50 evaluation runs.
- Latency is wall-clock time of one run in milliseconds; peak memory is measured in a separate pass so that memory tracing does not distort latency.
- A run counts as an error if it fails or returns non-finite values.
- Random seed: 42.

### Reproduce

```bash
python src/run_experiment.py --out data/raw/test_run.jsonl
python src/process_data.py
python src/visualize.py
```

### Data and outputs

| File | Content |
|---|---|
| `data/raw/test_run.jsonl` | Raw log, one JSON object per run, warm-up and evaluation phases |
| `data/processed/metrics_summary.csv` | Median, mean, SD, p25, p75, p95, p99, bootstrap 95% CI of the median, error rate, peak memory per method and load |
| `reports/figures/fig1_latency_vs_load.pdf` / `.png` | Median latency vs load with 95% CI |
| `reports/figures/fig2_distribution_boxplot.pdf` / `.png` | Latency distribution per method and load |
| `docs/data_contract.md` | Exact schema of the survey, raw benchmark and processed files |

## Results & Discussion

All numbers below come from `notebooks/01_data_analysis.ipynb` and `data/processed/metrics_summary.csv`. The benchmark input data are synthetic (independent of the survey data) and were measured on one machine: 5 warm-up runs (discarded) and 50 evaluation runs per method and load, 200 bootstrap resamples per run, seed 42.

### Summary benchmark table (Baseline vs Proposed)

Latency is reported as the median with the interquartile range (p25-p75) in milliseconds; the speed-up is the baseline median divided by the proposed median. The full table with mean, SD, p99, 95% CI of the median, error rate and peak memory is in `data/processed/metrics_summary.csv`.


| Respondents | Baseline median (p25-p75), ms | Proposed median (p25-p75), ms | Speed-up (x) | Baseline p95, ms | Proposed p95, ms |
|---|---|---|---|---|---|
| 50 | 5.98 (5.69-6.91) | 0.69 (0.67-0.90) | 8.61 | 8.43 | 1.23 |
| 100 | 6.47 (6.18-7.28) | 1.42 (1.39-1.51) | 4.56 | 9.19 | 1.67 |
| 200 | 7.10 (6.96-8.07) | 2.59 (2.49-2.79) | 2.75 | 9.66 | 3.06 |
| 500 | 9.87 (9.57-10.97) | 6.52 (6.38-6.95) | 1.51 | 12.92 | 7.95 |
| 1000 | 14.07 (13.90-15.12) | 12.22 (11.91-12.95) | 1.15 | 18.51 | 14.14 |
| 2000 | 32.60 (31.81-38.47) | 23.70 (23.43-24.47) | 1.38 | 47.27 | 27.16 |
| 5000 | 74.50 (72.61-76.16) | 59.29 (57.02-63.04) | 1.26 | 84.76 | 86.56 |


### Figures

![Latency Plot](reports/figures/fig1_latency_vs_load.png)

*Figure 1. Median latency (ms) versus load (number of respondents) with 95% bootstrap confidence intervals, log-log axes.*

![Latency Distribution](reports/figures/fig2_distribution_boxplot.png)

*Figure 2. Distribution of evaluation-run latency (ms) at 100, 1000 and 5000 respondents; boxes show p25-p75, whiskers 1.5 x IQR.*

### Discussion

The baseline fits the 200 bootstrap resamples one by one in a Python loop. The proposed method replaces the loop with two matrix products and one batched solve, which removes the per-resample Python overhead but builds a larger intermediate array. The key findings, computed in the notebook:

1. The proposed method is 1.1x to 8.6x faster than the baseline (median latency) across all loads.
2. Maximum error rate over all methods and loads: 0.0%.
3. The very first run is up to 12.86x slower than the evaluation median, which confirms that warm-up runs must be discarded.
4. The proposed method uses 11x to 43x more peak memory than the baseline: speed is bought with memory.

### Limitations

The benchmark input data are synthetic and the measurements come from a single machine, so absolute times depend on the hardware. The benchmark describes the performance of the analysis pipeline, not the conclusions of the survey study.

### Domain model

The model, loss function and metrics are defined formally in [docs/domain_model.md](docs/domain_model.md).

## Citation

Kubantov, M., & Baizhan, R. (2026). *Chatbot personalization, 24/7 availability and repurchase intention in online consumer electronics* [Computer software]. GitHub. https://github.com/mukhamedzhankubantov/chatbot-repurchase-electronics

## License

MIT, see [LICENSE](LICENSE).