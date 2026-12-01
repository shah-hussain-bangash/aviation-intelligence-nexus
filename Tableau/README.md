# Tableau — Aviation Intelligence Studio

One interactive Tableau dashboard for historical US domestic flight performance. Improved and visually checked in Tableau Desktop 2026.3 on **1 December 2026**.

[Download the packaged workbook](Aviation_Intelligence_Studio_Final.twbx?raw=true) · [Opening guide](GUIDE.txt) · [Validation results](validation.json)

![Actual Tableau dashboard: six KPI cards, airline ranking, volume versus reliability, daily trend and weekday/month on-time matrix](assets/aviation-intelligence-studio.png)

## Open and explore

1. Download `Aviation_Intelligence_Studio_Final.twbx` and open it in Tableau Desktop 2026.3. The aggregate data is embedded; no database login is required.
2. Press **F7** for presentation mode. The workbook contains one dashboard and ten supporting worksheets.
3. Use **Explore** to compare airlines, origin airports, destination airports or directional routes.
4. Choose **Metric**: on-time percentage, cancellation percentage, mean arrival delay in minutes, or flight volume. This changes the comparison ranking and daily trend.
5. Refine by month, airline, origin and destination. Choose **All** in each filter to restore full coverage.

The scatter chart and weekday/month matrix always show on-time reliability. Airport and route comparisons use the 14 busiest groups in the full period plus Other; their values recalculate with the filters. Comparison bars sort from largest to smallest selected value. Lower cancellation rates and mean delays are better.

## Historical coverage and definitions

The embedded daily/carrier/origin/destination aggregates represent **2,835,101 BTS US domestic reporting-carrier flights from January–May 2025**, covering **6,377 directional routes**. This is a historical analysis, not a live operational feed.

| Flights | On-time rate | Cancellation rate | Mean arrival delay | Delayed arrivals | Routes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2,835,101 | 79.5% | 1.48% | 6.2 min | 571,908 | 6,377 |

On time means an arrival delay below 15 minutes among completed, non-diverted flights with an observed arrival delay. Cancellation rate uses all scheduled flights. Mean arrival delay includes negative values for early arrivals. Rates are calculated from summed counts rather than averages of subgroup percentages.

## Improvements and verification

- KPI numbers fit their cards, including the full flight count.
- Comparison bars rank by the selected metric; adjusted reliability and trend axes make differences easier to see. Bar axes retain zero.
- Pale reliability colors and dark percentage labels improve the weekday/month matrix.
- The footer states coverage, grouping rules and metric definitions.
- Tableau opened and rendered the final workbook. Selecting January returned **539,747 flights**, matching the embedded source. Switching to Flight volume updated the ranking and daily trend. All months and On-time (%) were restored before saving.
- Package integrity, all worksheet filter formulas and source totals were checked independently. Other filter combinations were reconciled against the data, but were not exhaustively clicked on screen.

The image above is an **actual Tableau screenshot**, cropped to the dashboard canvas. [Earlier three-dashboard analysis and report](../docs/tableau/README.md) remain available.

## Saving future edits

Save changes in Tableau, then commit and push the changed workbook to this folder. Replace the screenshot and update the validation record when results or design change. Tableau saves do not automatically update GitHub. The repository binds approved workbook bytes to a fingerprint, so a changed package also needs its reviewed fingerprint updated before publication.
