# Methodology Passport Card

## 1. Project Information

| Field | Value |
|---|---|
| Title | Chatbot Personalization, 24/7 Availability and Repurchase Intention in Online Consumer Electronics |
| Authors | Mukhamedzhan Kubantov, Rakhimbek Baizhan |
| Course | Research Methods, Task 2 |
| GitHub | https://github.com/mukhamedzhankubantov/chatbot-repurchase-electronics |
| License | MIT |

## 2. Research Type

**Quantitative, explanatory, cross-sectional survey study.**

Justification: the research questions ask how strongly chatbot personalization and perceived 24/7 availability affect satisfaction, trust and repurchase intention, and whether tech-savviness and product price/complexity change these effects. These are questions about the size and direction of relationships between measurable constructs, so they require numeric Likert-scale data and statistical testing (regression and PLS-SEM), not interviews or thematic analysis. The design is observational (respondents are not assigned to conditions), so the results describe associations, not proven causation.

## 3. Hypotheses

| ID | H0 (null) | H1 (alternative) |
|---|---|---|
| H1 | Chatbot personalization has no effect on customer satisfaction | Chatbot personalization has a significant positive effect on customer satisfaction |
| H2 | Perceived 24/7 availability has no effect on brand trust | Perceived 24/7 availability has a significant positive effect on brand trust |
| H3a | The personalization x availability interaction has no effect on repurchase intention | The personalization x availability interaction has a significant positive effect on repurchase intention |
| H3b | Tech-savviness and price/complexity do not moderate the availability -> trust relationship | Tech-savviness and price/complexity significantly moderate the availability -> trust relationship |

## 4. Variables Matrix

| Role | Variable | Operationalization |
|---|---|---|
| Independent (what we vary / predict from) | Chatbot personalization (PERS) | Mean of 3 Likert items (1-5) |
| Independent | Perceived 24/7 availability and response speed (AVAIL) | Mean of 3 Likert items (1-5) |
| Independent | Personalization x availability | Product of standardized PERS and AVAIL |
| Mediator | Customer satisfaction (SAT) | Mean of 3 Likert items |
| Mediator | Brand trust (TRUST) | Mean of 3 Likert items |
| Moderator | Tech-savviness (TECH) | Mean of 3 Likert items |
| Moderator | Product price/complexity (COMPLEX) | Mean of 3 Likert items |
| Dependent (what we measure) | Satisfaction (H1), Brand trust (H2, H3b), Repurchase intention (REPUR, H3a) | Mean of 3 Likert items each |
| Controlled (held constant or adjusted for) | Age, purchase frequency | Included as control variables in every model. Income was planned but is not available in the dataset, so it is not used |
| Controlled (technical conditions) | Random seed 42, Python 3.12, pinned library versions, Docker image python:3.12-slim, 2000 bootstrap resamples | Fixed in `configs/config.yaml`, `requirements.txt`, `Dockerfile` |

## 5. Metrics and Baseline

| Type | Definition |
|---|---|
| Primary metric | Standardized regression coefficient (beta) of the key term in each model, with p-value (alpha = 0.05) and bootstrap 95% confidence interval; model R-squared |
| Guardrail metrics | Cronbach's alpha >= 0.70 for every construct (reliability); maximum VIF <= 5.0 among predictors (multicollinearity) |
| Baseline | Controls-only model (age, purchase frequency). A hypothesis model must explain more variance (R-squared) than this baseline to be considered informative |

## 6. Reproducibility Summary

- Pipeline: `src/benchmark.py`, configured by `configs/config.yaml`.
- Run: `docker build -t chatbot-repurchase .` then `docker run --rm -v "${PWD}/results:/app/results" chatbot-repurchase`.
- Data: the survey dataset (N = 115, no direct identifiers) was obtained from open data sources and was not collected by the authors; its original source, collection procedure and license are not documented here. It is tracked in `data/sample/survey_sample.csv`; the original file as obtained is kept locally in `data/raw/` (git-ignored). Column definitions: `docs/data_contract.md`.
- Analysis status: the results in `README.md` come from the OLS pipeline above. PLS-SEM, named as a target method in section 2, has not been run in this repository.

## 7. Data Quality and Limitations

- Reliability guardrail (Cronbach's alpha >= 0.70): met by 2 of 7 constructs (PERS, REPUR); not met by AVAIL, SAT, TRUST, TECH and COMPLEX. Values are in `README.md`.
- Multicollinearity guardrail (VIF <= 5.0): met in all four models.
- Attention check: 7 of 115 respondents failed it. They are retained in the main analysis; excluding them does not change any hypothesis decision.
- Sample: ages 19-30 (median 21); cross-sectional self-report from a single source; no income variable.
- Provenance: the data were not collected by the authors and their collection procedure is not documented, so representativeness and response quality cannot be assessed.
