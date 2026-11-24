# Accessibility results: simulated checks by script

Run: 24 November 2026, `scripts/check_colour_vision.py`, on the exported page images `outputs/figures/dashboard_p1_forecast.png`, `dashboard_p2_models.png` and `dashboard_p3_planning.png` (export of 24 November 2026). Simulated images: `outputs/accessibility/`.

Method: colour-vision deficiency simulated with the matrices of Machado, Oliveira and Fernandes (2009) at severity 1.0 in linear RGB; greyscale as CIE relative luminance. Colour differences are CIEDE2000; a pair used to tell two categories apart is flagged below 10. Text contrast is the WCAG 2.1 ratio of colours sampled from the rendered pages (anti-aliased text, so the sampled colour can be slightly lighter than the colour set in the report). These are simulations: they do not replace a check by people with colour-vision deficiencies, and they do not cover keyboard or high-contrast use (A5, A6, A8: no recorded result).

## Colour pairs that tell categories apart

| Pair | Normal | Deuteranopia | Protanopia | Tritanopia | Greyscale | Below 10? |
|---|---|---|---|---|---|---|
| blue #0072B2 / orange #E69F00 | 55.3 | 62.7 | 55.6 | 51.4 | 22.2 | no |
| vermilion #D55E00 / dark blue #1F4E79 | 48.9 | 55.7 | 46.8 | 59.7 | 20.4 | no |
| orange #E69F00 / reddish purple #CC79A7 | 49.0 | 36.3 | 43.4 | 10.9 | 7.8 | greyscale |
| dark blue #1F4E79 / grey | 40.1 | 41.8 | 37.9 | 39.0 | 36.0 | no |

| Pair | Where it carries meaning | Other cue on the page |
|---|---|---|
| blue #0072B2 / orange #E69F00 | Models page, interval coverage by model: inside vs outside the 93-97% band | value labels (percentages), the band named in the subtitle and dotted lines at 93% and 97% |
| vermilion #D55E00 / dark blue #1F4E79 | Forecast page, daily chart: points outside the band vs the forecast line | marker (dot) vs dashed line, and the legend |
| orange #E69F00 / reddish purple #CC79A7 | Planning page, bias by store: under- vs over-forecast | bar direction left or right of 0 and the axis labels |
| dark blue #1F4E79 / grey | Models page, store-average MASE by model: best model vs others | sort order (best at the top) and the value labels |

## Other palette pairs (card accents; each card also has a text title)

| Pair | Normal | Deuteranopia | Protanopia | Tritanopia | Greyscale | Below 10? |
|---|---|---|---|---|---|---|
| blue #0072B2 / bluish green #009E73 | 38.4 | 34.6 | 38.4 | 12.4 | 11.6 | no |
| blue #0072B2 / vermilion #D55E00 | 49.6 | 56.6 | 50.0 | 65.7 | 8.2 | greyscale |
| blue #0072B2 / reddish purple #CC79A7 | 41.1 | 25.2 | 12.2 | 56.2 | 14.6 | no |
| blue #0072B2 / dark blue #1F4E79 | 13.4 | 12.1 | 14.2 | 14.4 | 12.1 | no |
| blue #0072B2 / grey | 29.6 | 32.0 | 26.7 | 27.0 | 20.3 | no |
| bluish green #009E73 / vermilion #D55E00 | 54.4 | 20.5 | 18.2 | 62.7 | 3.3 | greyscale |
| bluish green #009E73 / orange #E69F00 | 42.9 | 26.5 | 17.9 | 55.5 | 10.7 | no |
| bluish green #009E73 / reddish purple #CC79A7 | 63.4 | 15.9 | 27.9 | 55.4 | 2.9 | greyscale |
| bluish green #009E73 / dark blue #1F4E79 | 41.7 | 36.6 | 41.7 | 26.0 | 24.3 | no |
| bluish green #009E73 / grey | 26.2 | 13.1 | 14.8 | 24.8 | 8.8 | greyscale |
| vermilion #D55E00 / orange #E69F00 | 22.2 | 12.5 | 18.2 | 15.5 | 14.0 | no |
| vermilion #D55E00 / reddish purple #CC79A7 | 37.0 | 34.0 | 40.9 | 13.9 | 6.2 | greyscale |
| vermilion #D55E00 / grey | 30.6 | 27.4 | 30.7 | 30.3 | 12.1 | no |
| orange #E69F00 / dark blue #1F4E79 | 60.3 | 66.3 | 58.4 | 57.2 | 38.3 | no |
| orange #E69F00 / grey | 28.2 | 27.9 | 27.2 | 24.4 | 1.9 | greyscale |
| reddish purple #CC79A7 / dark blue #1F4E79 | 42.1 | 34.1 | 23.3 | 54.6 | 28.1 | no |
| reddish purple #CC79A7 / grey | 24.4 | 7.4 | 15.2 | 24.4 | 5.8 | deuteranopia, greyscale |

Grey sampled from the rendered bars: #A6A6A6.

## Text contrast (WCAG 2.1)

| Page | Text | Text colour | Background | Ratio | Size | Required | Result |
|---|---|---|---|---|---|---|---|
| Forecast | Header title (white on navy) | #FFFFFF | #0A1F33 | 16.71:1 | large | 3.0:1 | pass |
| Forecast | Header subtitle | #D0D5DA | #0A1F33 | 11.31:1 | normal | 4.5:1 | pass |
| Forecast | Chart subtitle (grey) | #4A5462 | #FFFFFF | 7.68:1 | normal | 4.5:1 | pass |
| Forecast | Card title MASE (dark blue) | #173B5B | #FFFFFF | 11.58:1 | large | 3.0:1 | pass |
| Forecast | Card title INTERVAL COVERAGE (green) | #3F6128 | #FFFFFF | 7.11:1 | large | 3.0:1 | pass |
| Forecast | Card title BIAS (orange) | #C45911 | #FFFFFF | 4.39:1 | large | 3.0:1 | pass |
| Forecast | Bias value -0.7% (red) | #BF0000 | #FFFFFF | 6.53:1 | large | 3.0:1 | pass |
| Forecast | Card note 'Seasonal naive 1.196' | #4A5462 | #FFFFFF | 7.68:1 | normal | 4.5:1 | pass |
| Forecast | Daily detail cell on light green | #212933 | #C4DFB4 | 10.19:1 | normal | 4.5:1 | pass |
| Forecast | Coverage card note '(target band 93-97%)' | #4A5462 | #FFFFFF | 7.68:1 | normal | 4.5:1 | pass |
| Forecast | Footer | #4A5462 | #F2F4F5 | 6.96:1 | normal | 4.5:1 | pass |
| Models | Coverage chart subtitle | #4A5462 | #FFFFFF | 7.68:1 | normal | 4.5:1 | pass |
| Models | Card title BEST MODEL (dark blue) | #173B5B | #FFFFFF | 11.58:1 | large | 3.0:1 | pass |
| Models | Metric button MASE (white on dark grey) | #FFFFFF | #333333 | 12.63:1 | normal | 4.5:1 | pass |
| Models | Bar value label (grey) | #616161 | #FFFFFF | 6.19:1 | normal | 4.5:1 | pass |
| Models | Heatmap cell 2.991 (on mid blue) | #111726 | #6AAED5 | 7.35:1 | normal | 4.5:1 | pass |
| Models | Navigation button 'Models' (white on navy) | #FFFFFF | #122E49 | 13.88:1 | normal | 4.5:1 | pass |
| Planning | Card title FORECAST SALES (dark blue) | #173B5B | #FFFFFF | 11.58:1 | large | 3.0:1 | pass |
| Planning | Card title FORECAST BUFFER (green) | #538134 | #FFFFFF | 4.61:1 | large | 3.0:1 | pass |
| Planning | Card title DAYS ABOVE BAND (orange) | #C45911 | #FFFFFF | 4.39:1 | large | 3.0:1 | pass |
| Planning | Card title DAYS BELOW BAND (purple) | #37174F | #FFFFFF | 15.02:1 | large | 3.0:1 | pass |
| Planning | Card note '23.8% of forecast sales' | #4A5462 | #FFFFFF | 7.68:1 | normal | 4.5:1 | pass |

## Inspection of the simulated pages (24 November 2026)

- Models page, interval coverage by model: inside or outside the 93-97% band is shown by bar colour (blue or orange), and also by the printed percentages, the band named in the subtitle and dotted lines at 93% and 97%. Blue and orange stay apart under every simulation (22.2 or more). The two dotted lines sit close together at this scale. Meaning does not depend on colour alone.
- Models page, MASE by days ahead: every model has its own combination of line style and marker, but FFNN and Hybrid-MS both use a triangle and seasonal naive and Hybrid-Z both use a circle (they differ by line style: dotted against solid). The legend shows markers only, so in greyscale the FFNN and Hybrid-MS legend entries look the same, and the Hybrid-Z entry is behind the legend's scroll arrow. **Matching those lines to the legend depends partly on colour.**
- Planning page, bias by store: reddish purple and orange differ by 7.8 in greyscale, but under- and over-forecast are also shown by the bar direction left or right of 0, so meaning does not depend on colour alone.
- Forecast page: points outside the band are dots, the forecast is dashed and the actual is solid, so the chart survives every simulation. The daily-detail table shows 1 or 0 in the 'Inside' column as well as the cell colour. The coverage card note now reads '(target band 93-97%)'.
- Cards on all pages: the accent bars change colour under every simulation, but every card has a text title, so no meaning is lost.

## Results by checklist item

| Check | Method | Result |
|---|---|---|
| A1 Text contrast | Simulated check by script: WCAG 2.1 ratio of sampled text colours | Meets WCAG 2.1: 22 of 22 samples; normal text 6.2:1 to 13.9:1; orange card titles 4.4:1, below 4.5:1 but above 3:1 for large bold text |
| A2 Readable in greyscale and under colour-vision deficiency | Simulated check by script: Machado et al. (2009) deuteranopia, protanopia, tritanopia; greyscale; CIEDE2000 | Partly met: colour-vision simulations keep every meaningful pair at 10.9 or more; in greyscale the coverage bars differ by 22.2 and the bias bars by 7.8 (direction also differs); the FFNN and Hybrid-MS legend entries look the same in greyscale |
| A3 No information by colour alone | Inspection of the simulated pages | Partly met: coverage bars now have other cues; in MASE by days ahead two pairs of models share a marker shape and the legend shows markers only |
| A4 Alt text | Static check of the report file by script (`scripts/check_pbix_static.py`) | Met: 77 of 77 visuals |
| A5 Tab order | Needs a person in Power BI Desktop (tab-order values are set for 77 of 77 visuals) | No recorded result |
| A6 Slicers by keyboard | Needs a person in Power BI Desktop | No recorded result |
| A7 Font sizes | Static check of the report file by script (`scripts/check_pbix_static.py`) | Partly met: no setting below 10 pt; 62 of 108 settings at 10 or 10.5 pt (meets 10 pt for axis labels, not 12 pt for text) |
| A8 High-contrast theme | Needs a person in Power BI Desktop | No recorded result |
