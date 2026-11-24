# Accessibility test script: dashboard (Okabe-Ito colour measures)

For: Farid. Time: about 30 to 40 minutes. File: `PowerBI/Dashboard.pbix` (the canonical copy), opened in Power BI Desktop.

Until the results table below is filled in from real checks, the report and the README say that these checks have **no recorded result** for the current palette. Do not change that wording to "passed" without a filled row.

A simulated colour-vision, greyscale and text-contrast check by script was run on 24 November 2026 (`scripts/check_colour_vision.py`, results in `docs/evaluation/accessibility_results.md`). On the report of 24 November 2026 it found one chart that depends partly on colour. It does not replace the keyboard and high-contrast checks (A5, A6, A8), which still have no recorded result.

## Before you start

- Note the Power BI Desktop version (Help > About): __________
- Select M5, all stores, Hybrid-Z, origin 1 on the Forecast and Planning pages; M5, all models, all origins on the Models page (the state of the PDF export of 23 November 2026).

## A5 and A6: keyboard

1. Click once on the report canvas, then use only the keyboard.
2. Press Ctrl+F6 to move focus into the report, Tab to move between visuals and Shift+Tab to move back. On each page, write down the order in which visuals receive focus.
3. Pass A5 if the order follows the reading order (header, slicers left to right, cards, charts, table, footer) and no visual is skipped.
4. For each slicer (dataset, store, model, origin): Tab to it, press Enter to open, use the arrow keys to choose a value, press Enter or Space to select, then Esc. Pass A6 if every slicer can be set without the mouse.
5. On the Models page, select a metric button (MASE, RMSE, MAE, MAPE) with the keyboard.

## A8: high contrast

1. Windows Settings > Accessibility > Contrast themes > choose "Night sky" (or "Aquatic") > Apply.
2. Reopen the report in Power BI Desktop. Pass A8 if every title, card value, axis label, slicer and table cell is readable and no information disappears.
3. Switch the contrast theme back to None afterwards.

## A2 and A3: colour vision and greyscale

Use a simulator on an exported image of each page (File > Export > PDF, then the page images), for example the free Coblis simulator or the colour filters built into Windows (Settings > Accessibility > Color filters).

1. Deuteranopia (red-green, green weak): check each page.
2. Protanopia (red-green, red weak): check each page.
3. Tritanopia (blue-yellow): check each page.
4. Greyscale: Windows colour filter "Grayscale", or a greyscale export.

For each page and view, pass if: the forecast and actual lines can be told apart (line style); points outside the band can be found; the best-model bar differs from the others; coverage and bias bars can be read with their labels; the planning card accents do not carry meaning by colour alone (each card has a text label).

## Results (fill in; leave a cell empty if not run)

| Check | Page | Date | Result (pass / fail) | Notes (what failed, where) |
|---|---|---|---|---|
| A5 Tab order | Forecast | | | |
| A5 Tab order | Models | | | |
| A5 Tab order | Planning | | | |
| A6 Slicers by keyboard | All pages | | | |
| A8 High contrast | Forecast | | | |
| A8 High contrast | Models | | | |
| A8 High contrast | Planning | | | |
| A2/A3 Deuteranopia | Forecast | | | |
| A2/A3 Deuteranopia | Models | | | |
| A2/A3 Deuteranopia | Planning | | | |
| A2/A3 Protanopia | Forecast | | | |
| A2/A3 Protanopia | Models | | | |
| A2/A3 Protanopia | Planning | | | |
| A2/A3 Tritanopia | Forecast | | | |
| A2/A3 Tritanopia | Models | | | |
| A2/A3 Tritanopia | Planning | | | |
| A2 Greyscale | Forecast | | | |
| A2 Greyscale | Models | | | |
| A2 Greyscale | Planning | | | |

When the table is complete, give it to the assistant: the accessibility table in Appendix F (A2, A3, A5, A6, A8), test TP-14 in Appendix E, Chapter 4 and the README will be updated from it.
