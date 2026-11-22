# POST-AUDIT EXPLORATORY: sensitivity summary (audit A10, A11, A09)

Not confirmatory. The saved test set was examined before these analyses. No model was retrained and no existing table was overwritten.

## Origin-level paired MASE (primary hybrid minus comparator; negative favours the hybrid)

### m5 (primary hybrid: hyb_z)

| Comparator | Origins | Mean diff | Bootstrap 95% CI (origins) | Median diff | Primary better / worse / tied | Sign test p |
|---|---|---|---|---|---|---|
| arima | 14 | -0.0924 | [-0.1274, -0.0602] | -0.0708 | 14 / 0 / 0 | 0.0001 |
| ffnn | 14 | -0.1178 | [-0.1478, -0.0844] | -0.1277 | 13 / 1 / 0 | 0.0018 |
| lstm | 14 | -0.3355 | [-0.4369, -0.2376] | -0.3440 | 14 / 0 / 0 | 0.0001 |

### rossmann (primary hybrid: hyb_ms)

| Comparator | Origins | Mean diff | Bootstrap 95% CI (origins) | Median diff | Primary better / worse / tied | Sign test p |
|---|---|---|---|---|---|---|
| arima | 7 | -0.0394 | [-0.0675, -0.0099] | -0.0375 | 5 / 2 / 0 | 0.4531 |
| ffnn | 7 | -0.0066 | [-0.0293, 0.0151] | -0.0092 | 4 / 3 / 0 | 1.0000 |
| lstm | 7 | -0.0427 | [-0.0666, -0.0227] | -0.0293 | 7 / 0 / 0 | 0.0156 |

## Files

- `origin_paired/` origin-level tables and summaries
- `horizon_dm/` horizon-stratified DM tests (new; existing `outputs/tables/*_dm_tests.csv` untouched)
- `coverage/` interval coverage by horizon bucket, with the calibration note

Caveats: 14 (M5) and 7 (Rossmann) origins only; origin bootstrap is coarse. Day-level DM within a horizon bucket uses a subsequence of days. Interval calibration used validation forecasts from a different predictor and seed (A09).
