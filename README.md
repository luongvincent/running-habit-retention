# running-habit-retention

Product data science project on lapse and retention in a weekly running panel of **36,412 Strava athletes over 2019–2020** (3.8M athlete-weeks). It asks the questions a product team asks about engaged users who go quiet: is a long break the same as churn, who lapses next, how would we test a win-back nudge, and did an external shock move engagement?

Data: Afonseca, Watanabe & Duarte (2022), *A public dataset on long-distance running training in 2019 and 2020*, Figshare [10.6084/m9.figshare.16620238](https://doi.org/10.6084/m9.figshare.16620238). Weekly distance and duration per athlete, scraped from Strava, for runners who finished at least one World Marathon Major. Lockdown policy data comes from Our World in Data / the Oxford COVID-19 Government Response Tracker, included in the same release.

## Results

| | Finding |
|---|---|
| **Churn definition** | No inactivity threshold works as a churn cutoff: **79%** of runners inactive for 8 weeks return within 6 months, and the return rate falls steadily (~2.5 pp per extra week) out to a year. So the outcome is a **lapse** (8+ inactive weeks), and win-back nudges should go out early. |
| **Lapse-risk model** | A Cox model on Jan–Feb behaviour ranks the rest of 2019: top-risk decile lapses at **50.6%** (**2.9×** the 17.6% base rate); the top 20% of scores captures **46%** of lapses. Test C-index **0.716** vs 0.683 for the best single-feature rule. Holds at 4- and 12-week lapse definitions (lift 2.1–3.1×). |
| **Post-goal lapse** | UK runners lapse 45% more (HR 1.45). Their lapse onsets double in the two weeks after the London Marathon (11.9% vs 5.8%). Descriptive, not causal. |
| **Experiment design** | A win-back A/B test on the top-20% risk segment (3,119/arm) detects a **3.5 pp** drop in lapse rate at 80% power. CUPED cuts variance **29%** across all users (**46%** with a 26-week pre-period) but only **~6%** in the targeted segment, because selecting on pre-period activity removes the variance CUPED uses. 4,000 simulated A/A and A/B tests confirm 4–5% false-positive rate and ~80% power. |
| **Lockdown effect** | **No reliable effect.** Staggered DiD gives +3.4 pp [−4.3, +10.1], but pre-trends fail, the US + UK hold 62% of athletes, and dropping the UK moves the estimate to +0.2 pp (the 2019 London Marathon isn't cancelled out by year-over-year differencing). Reported as a diagnosed null. |

## Notebooks

Run in order; each reads what the previous one saved in `data/processed/`.

| Notebook | Covers |
|---|---|
| [`01_data_and_lapse_definition.ipynb`](notebooks/01_data_and_lapse_definition.ipynb) | Download, panel sanity checks, weekly active rate, the return-rate curve that rules out a churn elbow, the lapse definition with sensitivity table, and the landmark outcome table (baseline weeks 0–7, follow-up weeks 8–51 of 2019). |
| [`02_lapse_risk_survival.ipynb`](notebooks/02_lapse_risk_survival.ipynb) | SQL (DuckDB) engagement features (frequency, recency, volume, consistency, trend), Kaplan-Meier curves, Cox proportional-hazards model with PH check, single-feature baselines, risk-decile lift, robustness (k = 4/8/12, selection-bias exclusion), UK post-race onset check, and 5-fold out-of-fold risk scores. |
| [`03_winback_experiment_design.ipynb`](notebooks/03_winback_experiment_design.ipynb) | Pre-registration of a win-back A/B test, power/MDE and sample sizes, CUPED variance reduction, why CUPED is weak in a targeted segment (population × pre-period grid), A/A and A/B simulation, SRM check. |
| [`04_lockdown_staggered_did.ipynb`](notebooks/04_lockdown_staggered_did.ipynb) | Staggered difference-in-differences (Callaway–Sant'Anna-style group-time ATTs, not-yet/never-treated controls) on year-over-year activity, event study with country-cluster bootstrap, pre-trend and leave-one-out checks, TWFE comparison, and the London Marathon diagnosis. |

Shared logic: [`src/lapse.py`](src/lapse.py) builds the landmark lapse outcome for any threshold *k*. Notebook 02 asserts it reproduces notebook 01's table exactly.

## Caveats

- **Selection.** Everyone finished a marathon major. These are committed runners, not new users, and the data starts on 1 Jan 2019 rather than at signup, so results describe engaged users lapsing, not new-user activation.
- **Logging, not running.** An inactive week means no logged Strava activity. For a product question that's the right outcome (disengagement from the product), but it isn't a measure of fitness.
- **No experiment was run.** Notebook 03 is a design: effect sizes are planning targets, and guardrails (opt-outs, uninstalls) aren't in the data.
- **Proportional hazards.** The PH test flags two covariates (`n_majors_pre2019`, `country_canada`), so their hazard ratios are time-averaged. Ranking performance is unaffected.

## Setup

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt        # macOS/Linux: .venv/bin/pip
.venv/Scripts/python -m ipykernel install --user --name running-habit-retention
```

Then open the notebooks with the `running-habit-retention` kernel and run 01 → 04. Raw data downloads automatically into `data/raw/` (~65 MB). Notebook 02 takes a few minutes; 04 about a minute (999 bootstrap draws).
