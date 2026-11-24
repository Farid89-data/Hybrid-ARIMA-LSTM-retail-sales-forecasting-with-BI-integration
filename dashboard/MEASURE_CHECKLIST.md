# Measure checklist

Status: POST-AUDIT, updated 23 November 2026 (steps B1 to B11 applied in Power BI Desktop; section C filled). Pre-audit checklist kept in `superseded_pre_audit/MEASURE_CHECKLIST.md`.

Section A is the reconciliation of the pre-audit screenshot values and the Python reference values. Section B lists the DAX changes that were applied by hand in Power BI Desktop on 23 November 2026 (the `.pbix` is git-ignored and holds the Kaggle sales data). Section C records the re-test after those changes.

## A. Reconciliation (pre-audit screenshot, kept for the record)

Observed values were read from the exported pages (`Dashboard_screenshots.pdf`, M5, all stores, all origins). They are **not** DAX query results. Acceptance values are in `data/acceptance_values.json` (M5, store average over seeds).

| Measure | Model | Acceptance value | Observed (screenshot) | Result |
|---|---|---|---|---|
| MASE (store average) | Hybrid-Z (hyb_z) | 0.7458 | 0.746 | match |
| MASE (store average) | Hybrid-D (hyb_d) | 0.7979 | 0.798 | match |
| MASE (store average) | ARIMA | 0.8379 | 0.838 | match |
| MASE (store average) | Hybrid-MS (hyb_ms) | 0.8472 | 0.847 | match |
| MASE (store average) | FFNN | 0.8637 | 0.864 | match |
| MASE (store average) | ETS | 1.0368 | 1.037 | match |
| MASE (store average) | Seasonal naive | 1.1960 | 1.196 (benchmark on the forecast page) | match |
| MASE (store average) | LSTM | 1.0814 | not visible | passed (confirmed by the author) |
| Interval coverage | Seasonal naive | 0.9399 | 94.0% | match |
| Interval coverage | ETS | 0.9261 | 92.6% | match |
| Interval coverage | ARIMA | 0.9358 | 93.6% | match |
| Interval coverage | FFNN | 0.9285 | 92.8% | match |
| Interval coverage | LSTM | 0.9030 | 90.3% | match |
| Interval coverage | Hybrid-D | 0.9358 | 93.6% | match |
| Interval coverage | Hybrid-MS, Hybrid-Z | 0.9288, 0.9426 | not visible | passed (confirmed by the author) |
| Best Model (MASE) | all models | hyb_z | Hybrid-Z, MASE 0.746 | match |
| Forecast sales, risk days (M5, all models selected) | all models | **invalid: not a planning value** | 70,733,426; 1,044.7; 261.7 | **superseded by A06 fix (see section D)** |
| Mean absolute error, actual sales, forecast sales | one model | per model | not checked | passed (confirmed by the author) |

Interactive tests (slicers, relationships, sort orders, drill-down): passed (confirmed by the author). Colour-vision and greyscale checks A2 and A3 on the report of 24 November 2026: partly met, one chart depends partly on colour (simulated check by script, 24 Nov 2026; `docs/evaluation/accessibility_results.md`); the earlier author confirmation applied to the earlier palette. Keyboard use (A5, A6) and the high-contrast check (A8) have no recorded result. Results for the static checks (A1, A4, A5, A7) are in Appendix F of the report.

## B. DAX changes applied in Power BI Desktop (23 November 2026)

Applied from `dashboard/dax_measures.md` (POST-AUDIT).

| # | Step | Done |
|---|---|---|
| B1 | Create `Model Scope OK`, `Planning Scope OK`, `Planning Message` (new measures, section "Scope and seed measures"). | [x] 23 Nov 2026 |
| B2 | Replace `Seeds` with the `IF ( [Model Scope OK] = 1, DISTINCTCOUNT ( fact_forecast[seed] ) )` version. Delete the old `MAX ( 1, ... )` form. | [x] 23 Nov 2026 |
| B3 | Replace `Actual Sales (scored)`, `Forecast Sales (scored)`, `Forecast Upper 95% (scored)`, `Forecast Lower 95% (scored)` with the `[Planning Scope OK]` versions. Rename `Actual Sales (scored)` to `Recorded sales (scored)` (or keep the name and change the display label). | [x] 23 Nov 2026 |
| B4 | Replace `Stock-out Risk Days` with `Days Above Upper 95% Bound`; replace `Overstock Risk Days` with `Days Below Lower 95% Bound`. Both use `[Planning Scope OK]` and `[Seeds]`. | [x] 23 Nov 2026 |
| B5 | Replace `Safety Stock Proxy` with `Forecast Buffer above point forecast` (same formula, new name, `[Planning Scope OK]` guard). | [x] 23 Nov 2026 |
| B6 | Add `[Model Scope OK] = 1` guards to `MAE`, `RMSE`, `MAPE %`, `MASE`, `Interval Coverage %`, `Mean Interval Width`, and the store-average measures, as in the new file. | [x] 23 Nov 2026 |
| B7 | Replace `Best Model (MASE)` so that `ADDCOLUMNS` uses `CALCULATE ( [MASE (store average)] )`. | [x] 23 Nov 2026 |
| B8 | On every planning visual, set the Visual-level filter, or the page-level filter, so that a model must be selected. Remove any card or table that shows a planning measure with no model on rows or in a slicer. | [x] 23 Nov 2026 |
| B9 | Use a matrix with `dim_model[model_label]` on rows for per-model planning values. Confirm the matrix total row is BLANK for planning measures. | [x] 23 Nov 2026 |
| B10 | Rename visual titles and axis labels that still say "Safety stock", "Stock-out risk" or "Overstock risk" to the new names. | [x] 23 Nov 2026 |
| B11 | Save the `.pbix`. Keep the old file as a backup copy outside the repository. | [x] 23 Nov 2026 |

## C. Re-test after B1 to B11 (23 November 2026)

**Source of each value is stated.** "DAX query" means the live model was queried with DAX in Power BI Desktop on 23 November 2026. "From PDF" means the value was read from `PowerBI/Dashboard.pdf` (export of 23 November 2026), which shows one forecast origin on the Forecast and Planning pages.

### C1. DAX validation of the live model (all 16 dataset and model rows)

The live model was queried with DAX for all 16 dataset and model rows (two datasets, eight models; one dataset and one model at a time, all stores and origins). Every value matched `dashboard/data_planning_fix/planning_totals.csv` (planning measures) and `dashboard/data/acceptance_values.json` (accuracy measures). The M5 and Rossmann rows other than the example below are in those two files; no value differed.

| Check | Expected (planning_totals.csv / acceptance_values.json) | Observed | Source | Result |
|---|---|---|---|---|
| M5, Hybrid-Z: Forecast Sales (scored) | 15,346,343.45 | 15,346,343.45 | DAX query | match |
| M5, Hybrid-Z: Days Above Upper 95% Bound | 159.6 | 159.6 | DAX query | match |
| M5, Hybrid-Z: Days Below Lower 95% Bound | 64.8 | 64.8 | DAX query | match |
| All 16 dataset and model rows: planning measures and accuracy measures | per row in the two files | equal to the files | DAX query | match |
| All models selected: planning measures | blank | blank | DAX query | match |
| All models selected: pooled MASE | blank | blank | DAX query | match |

Not recorded in this re-test: the case of exactly two models selected, and the blank total row of a matrix with models on rows.

### C2. Values read from the PDF (M5, one forecast origin: origin 1 of 14, 27 April 2015, 28 days)

These are values for one origin, not for the full test period. The full-test totals are the DAX values in C1.

| Page | Selection | Value | Source |
|---|---|---|---|
| Forecast | M5, all stores, Hybrid-Z, origin 1 | MASE 0.746 (seasonal naive 1.196) | from PDF, origin 1 |
| Forecast | same | Interval coverage 96.9% | from PDF, origin 1 |
| Forecast | same | MAE 222.1 units per day | from PDF, origin 1 |
| Forecast | same | Bias -0.7% | from PDF, origin 1 |
| Models | M5, all models, all origins | Best model Hybrid-Z, store-average MASE 0.746 | from PDF (all origins) |
| Models | same | Hybrid-D 0.798; ARIMA 0.838; Hybrid-MS 0.847; FFNN 0.864; ETS 1.037 (visible rows) | from PDF (all origins) |
| Planning | M5, all stores, Hybrid-Z, origin 1 | Forecast sales 1,022,193 units | from PDF, origin 1 |
| Planning | same | Forecast buffer above point forecast 242,861 (23.8% of forecast sales) | from PDF, origin 1 |
| Planning | same | Days above upper 95% bound 6.4; days below lower 95% bound 2.4 | from PDF, origin 1 |

The Models page rows for LSTM and seasonal naive are not visible in the static PDF (scrollable visual); they were checked through the DAX query in C1.

## D. What the old numbers were

The screenshot values 70,733,426 (forecast sales) and 1,044.7 (stock-out risk days) are not planning values. With all eight models selected, the old measure divided the sum over all models by `DISTINCTCOUNT ( fact_forecast[seed] )`, which counts the seed labels 0 to 5 (six). Recomputed from `dashboard/data/fact_forecast.csv` (scored rows, M5):

| Quantity | Sum over all models | Divided by 6 | Old screenshot |
|---|---|---|---|
| Forecast sales | 424,400,555.2 | 70,733,425.9 | 70,733,426 |
| Days above upper bound | 6,268 | 1,044.67 | 1,044.7 |
| Days below lower bound | 1,570 | 261.67 | 261.7 |

Each model's own value is different (see `dashboard/data_planning_fix/planning_totals.csv`). The full changelog is `dashboard/CHANGELOG_planning_fix.md`.
