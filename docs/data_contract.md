# Data Contract

Schema of every data file that the repository reads or writes. CSV files are UTF-8, comma-separated, with one header row. JSONL files hold one JSON object per line.

| File | Role | Written by | Tracked in git |
|---|---|---|---|
| `data/sample/survey_sample.csv` | Survey data, input of the Task 2 pipeline | converted from the original file as obtained | yes |
| `data/raw/Online_Shopping_Chatbot_Survey.csv` | Original survey file as obtained | open data source (not documented here) | no (git-ignored) |
| `data/raw/test_run.jsonl` | Raw Task 3 timing log | `src/run_experiment.py` | yes |
| `data/processed/metrics_summary.csv` | Task 3 summary table | `src/process_data.py` | yes |
| `results/results.csv`, `results/reliability.csv`, `results/summary.json`, `results/run.log` | Task 2 outputs | `src/benchmark.py` | no (git-ignored) |

## 1. Survey data: `data/sample/survey_sample.csv`

The dataset was obtained from open data sources: the authors did not collect it, and its original source, collection procedure and license are not documented in this repository. It has 115 rows (one per respondent) and 25 columns. No missing values and no duplicate rows. The file contains no names, e-mail addresses or other direct identifiers.

| Column | Type | Values | Content (English version of the item) |
|---|---|---|---|
| respondent_id | string | R001-R115, unique | Sequential label in file order; not linked to any personal identifier |
| PERS1 | int | 1-5 | The chatbot's answers fit my needs. |
| PERS2 | int | 1-5 | The chatbot took my earlier requests into account. |
| PERS3 | int | 1-5 | The chatbot suggested products I was looking for. |
| AVAIL1 | int | 1-5 | I could reach the chatbot at any time, even at night. |
| AVAIL2 | int | 1-5 | The chatbot answered quickly. |
| AVAIL3 | int | 1-5 | I did not have to wait for a human operator. |
| SAT1 | int | 1-5 | Overall, I am satisfied with this chatbot. |
| SAT2 | int | 1-5 | The chatbot solved my problem or answered my question. |
| SAT3 | int | 1-5 | Using the chatbot was a good decision. |
| TRUST1 | int | 1-5 | I trust this store. |
| TRUST2 | int | 1-5 | This store is honest with customers. |
| TRUST3 | int | 1-5 | This store keeps its promises (warranty, returns). |
| REPUR1 | int | 1-5 | I plan to buy electronics from this store again. |
| REPUR2 | int | 1-5 | Next time, I will choose this store first. |
| REPUR3 | int | 1-5 | I will probably buy here again within 12 months. |
| TECH1 | int | 1-5 | I learn new apps and gadgets quickly. |
| TECH2 | int | 1-5 | I feel comfortable with new technologies. |
| TECH3 | int | 1-5 | Friends ask me for tech advice. |
| COMPLEX1 | int | 1-5 | The product I bought was expensive for me. |
| COMPLEX2 | int | 1-5 | It was hard to compare product specifications. |
| COMPLEX3 | int | 1-5 | I needed a lot of information before buying. |
| attn_check | int | 1-5 | Attention check: "Select 4 here." The respondent passed if the value is 4. Not used by the pipeline. |
| age | int | 19-30 in this file | "Your age", in years |
| purchase_freq | int | 1-5 in this file | "How many times a year do you buy electronics online?" Stored as the integer codes of the file; the meaning of each code is defined by the questionnaire and is not recoded here. |

Constructs (set in `configs/config.yaml`): PERS, AVAIL, SAT, TRUST, REPUR, TECH and COMPLEX, each the mean of its three items. All items are worded in the direction of their construct, so no reverse coding is applied. The scale anchors of the 1-5 codes are defined by the questionnaire and are not stored in the CSV. The original file contains every question in Kazakh, Russian and English.

Origin: derived from `data/raw/Online_Shopping_Chatbot_Survey.csv` by renaming the columns by position and adding `respondent_id`. No value was changed and no row was removed.

What the code checks (`build_scores` in `src/benchmark.py`):

- A `ValueError` is raised if a construct item or a control column named in the config is missing.
- A construct score is the mean of the non-missing items of that construct. Rows where a construct score or a control is missing are dropped, and a warning is logged.
- Values are **not** range-checked, and `attn_check` is not used to filter rows.

## 2. Raw benchmark log: `data/raw/test_run.jsonl`

770 records = 2 methods x 7 loads x (5 warm-up + 50 evaluation runs). The benchmark input is synthetic and independent of the survey data.

| Field | Type | Values | Content |
|---|---|---|---|
| run_id | int | 1-770, unique | Running number over the whole log |
| method | string | `baseline`, `proposed` | Bootstrap implementation under test |
| n_respondents | int | 50, 100, 200, 500, 1000, 2000, 5000 | Load: number of simulated respondents |
| phase | string | `warmup`, `evaluation` | Warm-up runs are discarded in the analysis |
| latency_ms | float or null | >= 0 | Wall-clock time of one run in milliseconds; `null` if the run raised an exception |
| peak_mem_mb | float | >= 0 | Peak Python memory of one run in MB, measured in a separate pass |
| error | bool | true, false | True if the run failed or returned non-finite values |
| seed | int | 42 + run_id | Seed of the bootstrap random generator of this run |

## 3. Processed summary: `data/processed/metrics_summary.csv`

14 rows (2 methods x 7 loads) and 14 columns, rounded to 4 decimals. It is computed on the evaluation runs only.

| Column | Type | Content |
|---|---|---|
| method | string | `baseline` or `proposed` |
| n_respondents | int | Load |
| n_runs | int | Number of evaluation runs (50) |
| median_ms, mean_ms, sd_ms | float | Median, mean and standard deviation of latency (ms) over the runs without error |
| p25_ms, p75_ms, p95_ms, p99_ms | float | Latency percentiles (ms) |
| ci_low_ms, ci_high_ms | float | 95% percentile bootstrap confidence interval of the median (2000 resamples, seed 42) |
| error_rate | float | Share of evaluation runs with `error = true` |
| peak_mem_mb_median | float | Median peak memory (MB) over the runs without error |

## 4. Survey results: `results/` (written by `src/benchmark.py`)

`results.csv`: one row per model term.

| Column | Content |
|---|---|
| hypothesis, dv | Model name (H1, H2, H3a, H3b) and its dependent variable |
| term | Model term; `A:B` is the interaction of the standardized A and B |
| role | `predictor` (named in the config) or `control` |
| std_beta, std_error, p_value | Standardized OLS coefficient, its standard error and p-value |
| ci_low, ci_high | Bootstrap 95% confidence interval of the coefficient |
| vif | Variance inflation factor of the term |
| r_squared, baseline_r_squared | R-squared of the full model and of the controls-only model |
| n | Number of respondents used |

`reliability.csv`: `construct`, `n_items`, `cronbach_alpha`, `meets_threshold` (alpha >= `metrics.guardrail.cronbach_alpha_min` in the config).

`summary.json`: `n_respondents`, `seed`, `runtime_sec`, `peak_python_memory_mb`, `python`, `platform`, `versions`, `hypotheses` (key terms, decision, R-squared, maximum VIF among predictors, `vif_ok`) and `reliability`. `run.log` is the log of the run.
