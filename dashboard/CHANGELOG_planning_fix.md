# Changelog: planning totals fix (POST-AUDIT, A06 / A08 / A31)

POST-AUDIT EXPLORATORY: this changelog records a correction to a dashboard calculation. It is not a new result.

Date: 16 November 2026. Scope: dashboard planning totals and their definitions. Forecasts, models, the frozen test set and the existing tables in `dashboard/data/` were not changed.

## 1. The defect

Before the fix, the planning measures summed forecast rows across **every selected model** and divided by `DISTINCTCOUNT ( fact_forecast[seed] )`. With all models selected, that count is 6 (seed labels 0, 1, 2, 3, 4, 5), not the number of seeds of any one model. The result mixed eight different models and used the wrong divisor. The formula reproduces the screenshot exactly from `dashboard/data/fact_forecast.csv` (scored rows):

| Quantity (M5) | Sum over all eight models | Divided by 6 | Screenshot value |
|---|---|---|---|
| Forecast sales (scored) | 424,400,555.22 | **70,733,425.87** | 70,733,426 |
| Days above upper bound (stock-out risk days) | 6,268 | **1,044.67** | 1,044.7 |
| Days below lower bound (overstock risk days) | 1,570 | **261.67** | 261.7 |

Rossmann has the same defect. Its old all-model values, recomputed the same way, were forecast sales 109,188,440.80, days above 520.33 and days below 229.50. No Rossmann value appeared in the screenshot.

Where the defect lives:
- `dashboard/dax_measures.md` (old `Seeds`, `Forecast Sales (scored)`, `Stock-out Risk Days`, `Overstock Risk Days`, and the other planning measures). These are the cause.
- `src/export_powerbi.py`: no combined total was written. The Python export was already per model. The old export had no planning table, so nothing there was wrong.
- The screenshot `dashboard/Dashboard_screenshots.pdf` and the checklist entry for planning totals (ignored by git for the PDF).

## 2. Code changes

| File | Change | Reason |
|---|---|---|
| `src/export_powerbi.py` | Added `planning_totals()` (one row per dataset and model, each divided by that model's own seed count), `assert_no_combined_total()` (rejects combined labels and repeated model rows), `planning_totals.csv` export, and an `out_dir` argument on `export()`. The default is unchanged. | A06 |
| `scripts/export_dashboard.py` | Added `--out` to write to a new folder. Without it, the script behaves as before. | Re-run without overwriting |
| `tests/test_export_powerbi.py` | 8 new tests (see section 4). | A06 acceptance |
| `dashboard/dax_measures.md` | Rewritten. Planning measures return BLANK unless one model and one dataset are selected. `Seeds` counts seeds for one model only. Accuracy measures that pool rows need one model. Renamed the interval-exceedance and buffer measures (A08) and "Actual Sales" to "Recorded sales" (A31). | A06, A08, A31 |
| `dashboard/MEASURE_CHECKLIST.md` | Rewritten with section A (old reconciliation kept), section B (manual DAX steps for the `.pbix`), section C (re-test table) and section D (old values explained). | A06 |
| `dashboard/superseded_pre_audit/` | Copies of the pre-audit `dax_measures.md`, `MEASURE_CHECKLIST.md` and `acceptance_values.json`. | Auditability |
| `dashboard/data_planning_fix/` | New export folder: all existing fact and dimension tables (byte-identical to `dashboard/data/`) plus `planning_totals.csv`. | Re-run export |
| `dashboard/CHANGELOG_planning_fix.md` | This file. | Deliverable |

`dashboard/data/` (the original export) was not overwritten.

## 3. Before and after values

**Before (pre-audit, all models summed, divided by 6, M5):**

| Measure | Value |
|---|---|
| Forecast sales (scored) | 70,733,425.87 (screenshot 70,733,426) |
| Stock-out risk days (days above upper bound) | 1,044.67 (screenshot 1,044.7) |
| Overstock risk days (days below lower bound) | 261.67 (screenshot 261.7) |

**After (per model, one row each, M5), from `dashboard/data_planning_fix/planning_totals.csv`:**

| Model | Seeds | Forecast sales (scored) | Days above upper bound | Days below lower bound |
|---|---|---|---|---|
| ARIMA | 1 | 15,329,327.56 | 163.0 | 88.0 |
| ETS | 1 | 15,344,644.27 | 190.0 | 99.0 |
| Seasonal naive | 1 | 15,358,337.00 | 132.0 | 103.0 |
| FFNN | 5 | 15,069,387.91 | 239.4 | 40.2 |
| LSTM | 5 | 14,765,906.23 | 358.8 | 20.6 |
| Hybrid (direct, one-step) | 5 | 15,344,814.64 | 171.6 | 79.4 |
| Hybrid (direct, multi-step) | 5 | 15,147,197.05 | 227.2 | 51.0 |
| Hybrid (recursive, one-step), hyb_z | 5 | 15,346,343.45 | 159.6 | 64.8 |

Recorded sales (scored) are 15,577,474 for every M5 model, so the "actual" total is the same for all models. The scored-day count is 3,910 rows per seed.

**After (Rossmann), per model:** see `planning_totals.csv`, Rossmann rows. Hybrid (recursive) forecast sales 23,477,575.96; hybrid (direct, multi-step) 23,255,061.85. Recorded sales are 23,429,473 for every model.

**What the new numbers mean.** The old 70,733,426 was roughly 8 model totals divided by 6. Each per-model total is close to recorded sales (15.58 million for M5), as expected. The old figure was about 4.6 times the largest single-model total (seasonal naive, 15.36 million). No single model total gives 70.7 million. The old risk-day count of 1,044.7 is a sum of eight models' counts with a wrong divisor. It is not a number of days for any model.

## 4. Tests

`pytest tests/test_export_powerbi.py`: 13 passed, 1 skipped before the post-fix export existed. After the export was written, the skipped test runs and checks `dashboard/data_planning_fix/planning_totals.csv`. See `outputs/tests/` for the full run.

- Combined total across models is rejected when a combined label appears (`assert_no_combined_total`).
- A duplicate model row (for example, one row per seed label) fails.
- Each per-model total equals that model's rows divided by its own seed count.
- The old all-model divisor value does not equal any per-model value.
- The post-fix export file contains no combined label and has all 8 models for both datasets.

## 5. Explanation of the change

- The per-model values change because the old sum mixed models and divided by the wrong count. The new values are one model's sum divided by that model's seed count, so they are consistent with `acceptance_values.json`.
- The risk-day counts go from a mixed sum to a per-model count, which can be fractional for the five-seed models (mean over seeds).
- Scored rows, forecasts, intervals and the frozen test set are unchanged. The fact tables in `dashboard/data_planning_fix/` are byte-identical to `dashboard/data/`.

## 6. Still to do by hand

The `.pbix` was not changed. Apply `MEASURE_CHECKLIST.md` section B in Power BI Desktop, then complete section C. Until then the dashboard file still shows the old totals. Do not rely on any PBIX screenshot made before that.
