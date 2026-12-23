# CC8 data

Source: LSE Growth Lab, AutoCPI menu-photo data, class file `menu_iconic_items.parquet`. The file contains 273,700 menu-price observations for 12 named items. Class8.pdf page 23 explicitly sets CC8 using menu prices and requires at least one range or distribution chart.

## Selection and aggregation

Read only `venue_id`, `vtype`, `canon`, `item`, `price` and `date`. Select the canonical group `cappuccino` and venue type `Cafe & coffee`. Normalise item names by lowercasing, removing combining accents and collapsing whitespace. Retain only exact normalised names `cappuccino`, `cafe cappuccino` and `caffe cappuccino`. This excludes named iced, flavoured and size-labelled variants rather than treating every item classified as cappuccino as comparable.

Select full calendar years 2017 to 2025. Retain prices from £1 to £10 inclusive and non-missing café IDs. This removes 44 prices outside the price band or missing a price from 15,487 candidates, leaving 15,443 menu observations. The source extends to 18 August 2026, so 2026 is excluded.

First calculate one median price for each café and calendar year. Repeated photos and multiple listings therefore do not give a café extra weight within an annual cross-section. The website does not load raw prices or anonymous café IDs.

## `cappuccino_annual_range.csv`

Nine rows, one per year. Across the café-year medians, calculate the median and 10th, 25th, 75th and 90th percentiles using pandas' default linear quantile interpolation.

| Field | Meaning |
| --- | --- |
| year | Calendar year |
| p10, p25, median, p75, p90 | Percentiles across café-year median prices, nominal pounds |
| cafes | Number of cafés contributing a café-year median |
| menu_observations | Number of retained source prices behind that year's café medians |

The chart shades p10 to p90 and draws the median as a line. This is a descriptive range across café prices, not a confidence interval. Sample composition changes between years.

## `cappuccino_matched_changes.csv`

Match café-year medians in 2019 and 2025 on `venue_id`, retaining the 146 cafés present in both years. For each café, calculate `100 * (price_2025 / price_2019 - 1)`. Keep all changes, including the negative change and the upper tail.

| Field | Meaning |
| --- | --- |
| change_from | Inclusive lower edge of a ten-percentage-point bin |
| change_to | Exclusive upper edge |
| cafes | Number of matched cafés in the bin |
| share_pct | Percentage of all 146 matched cafés in the bin |

The 17 bins cover -30% to 140%, including zero-count bins. Café counts sum to 146. `matched_summary.json` supplies the median-change reference line, approximately 35.7%, and other aggregate validation values. The median of individual café percentage changes differs from the percentage change between the two cross-sectional median prices.

## Limits

The source samples 25 UK city regions, not the whole UK. Neither chart is an official CPI measure or a representative UK inflation estimate. Menu photos are irregular and AI extraction can contain errors. Cup sizes and all menu variants cannot be held fixed. The matched cafés need not represent cafés without observations in both years. All prices are nominal.

Exact source URL and SHA-256, filters, counts and methods are saved in `provenance.json`. `scripts/build_cc8.py` recreates both small data files and Vega-Lite specifications from the class Parquet file with pandas and PyArrow.
