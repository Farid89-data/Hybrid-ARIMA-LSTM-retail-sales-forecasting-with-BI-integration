# Measure checklist

Status: POST-AUDIT (16 November 2026). Pre-audit checklist kept in `superseded_pre_audit/MEASURE_CHECKLIST.md`.

Section A is the reconciliation of the pre-audit screenshot values and the Python reference values. Section B lists the DAX changes that must be applied by hand in Power BI Desktop, because the `.pbix` cannot be edited programmatically (it is git-ignored and holds the Kaggle sales data). Section C is the re-test after those changes.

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

Interactive tests (slicers, relationships, sort orders, drill-down) and the colour-vision and greyscale checks A2 and A3: passed (confirmed by the author). Keyboard use (A5, A6) and the high-contrast check (A8) have no recorded result. Results for the static checks (A1, A4, A5, A7) are in Appendix F of the report.

## B. Manual DAX changes to apply in Power BI Desktop

Apply in `dashboard/dax_measures.md` (POST-AUDIT). Tick each step when done.

| # | Step | Done |
|---|---|---|
| B1 | Create `Model Scope OK`, `Planning Scope OK`, `Planning Message` (new measures, section "Scope and seed measures"). | [ ] |
| B2 | Replace `Seeds` with the `IF ( [Model Scope OK] = 1, DISTINCTCOUNT ( fact_forecast[seed] ) )` version. Delete the old `MAX ( 1, ... )` form. | [ ] |
| B3 | Replace `Actual Sales (scored)`, `Forecast Sales (scored)`, `Forecast Upper 95% (scored)`, `Forecast Lower 95% (scored)` with the `[Planning Scope OK]` versions. Rename `Actual Sales (scored)` to `Recorded sales (scored)` (or keep the name and change the display label). | [ ] |
| B4 | Replace `Stock-out Risk Days` with `Days Above Upper 95% Bound`; replace `Overstock Risk Days` with `Days Below Lower 95% Bound`. Both use `[Planning Scope OK]` and `[Seeds]`. | [ ] |
| B5 | Replace `Safety Stock Proxy` with `Forecast Buffer above point forecast` (same formula, new name, `[Planning Scope OK]` guard). | [ ] |
| B6 | Add `[Model Scope OK] = 1` guards to `MAE`, `RMSE`, `MAPE %`, `MASE`, `Interval Coverage %`, `Mean Interval Width`, and the store-average measures, as in the new file. | [ ] |
| B7 | Replace `Best Model (MASE)` so that `ADDCOLUMNS` uses `CALCULATE ( [MASE (store average)] )`. | [ ] |
| B8 | On every planning visual, set the Visual-level filter, or the page-level filter, so that a model must be selected. Remove any card or table that shows a planning measure with no model on rows or in a slicer. | [ ] |
| B9 | Use a matrix with `dim_model[model_label]` on rows for per-model planning values. Confirm the matrix total row is BLANK for planning measures. | [ ] |
| B10 | Rename visual titles and axis labels that still say "Safety stock", "Stock-out risk" or "Overstock risk" to the new names. | [ ] |
| B11 | Save the `.pbix`. Keep the old file as a backup copy outside the repository. | [ ] |

## C. Re-test after B1 to B11 (single model, all stores, all origins)

Compare against `dashboard/data_planning_fix/planning_totals.csv` (one row per model) and `dashboard/data/acceptance_values.json` (accuracy measures).

| Check | Expected | Observed (to be filled by the author) | Result |
|---|---|---|---|
| M5, hyb_z: Forecast Sales (scored) | 15,346,343.4 (planning_totals.csv) | | |
| M5, hyb_z: Days Above Upper 95% Bound | 159.6 | | |
| M5, hyb_z: Days Below Lower 95% Bound | 64.8 | | |
| M5, ARIMA: Forecast Sales (scored) | 15,329,327.6 | | |
| M5, ARIMA: Days Above Upper 95% Bound | 163.0 | | |
| M5, LSTM: Days Above Upper 95% Bound | 358.8 (mean over 5 seeds) | | |
| M5, two models selected: planning measures | Planning message, no number | | |
| M5, matrix with models on rows: planning total row | BLANK | | |
| M5, all models selected: any planning total | BLANK | | |
| M5, MASE (store average), hyb_z | 0.7458 | | |
| Rossmann, hyb_ms: Forecast Sales (scored) | 23,255,061.9 | | |

## D. What the old numbers were

The screenshot values 70,733,426 (forecast sales) and 1,044.7 (stock-out risk days) are not planning values. With all eight models selected, the old measure divided the sum over all models by `DISTINCTCOUNT ( fact_forecast[seed] )`, which counts the seed labels 0 to 5 (six). Recomputed from `dashboard/data/fact_forecast.csv` (scored rows, M5):

| Quantity | Sum over all models | Divided by 6 | Old screenshot |
|---|---|---|---|
| Forecast sales | 424,400,555.2 | 70,733,425.9 | 70,733,426 |
| Days above upper bound | 6,268 | 1,044.67 | 1,044.7 |
| Days below lower bound | 1,570 | 261.67 | 261.7 |

Each model's own value is different (see `dashboard/data_planning_fix/planning_totals.csv`). The full changelog is `dashboard/CHANGELOG_planning_fix.md`.
