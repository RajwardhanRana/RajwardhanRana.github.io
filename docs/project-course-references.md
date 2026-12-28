# PP434 code references

## Chart 08: unemployment prediction

`charts/project/brics_unemployment_model.json` and `brics_unemployment_scores.json`
use the course's Vega-Lite line/point/bar encodings and Week 9 parameter filters.
`project-unemployment.js` supplies named datasets and controls. Python fitting,
validation and raw sources stay in the Colab notebook and local work folder.

The Week 10 `DS10_1_Supervised_LinReg1.ipynb` was inspected directly. Its
`LinearRegression`, fit/predict, mean absolute error and baseline comparison are
the foundation. Lagged predictors, country indicators, expanding chronological
folds, nested Ridge alpha selection and train-fold standardisation of X/y are
project extensions, not claims about code supplied by the professor. Ridge is
documented at https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html.

The model uses published unemployment, CPI changes and goods trade only.
Independent coordinate and character parsers matched 440 source cells from
Tables 3.1, 5.1 and 14.1, including missing cells. Pages 54, 97 and 288 and
footnotes 55, 98 and 293 were visually reviewed. The six-country complete panel
has 46 rows. Development is 2021–2023, final tests 2024–2025. Country indicators
do not fully harmonise national definitions. China, India, Iran and Ethiopia
are excluded for the reasons documented beside the chart.

The multiple regression and Ridge do not beat carry-forward on final tests.
Model-family selection is based on development only. The 2026-edition vintage
contains revisions, so historical tests are not real-time forecasts. Missing
2025 estimates for Brazil and UAE use full-vintage fits through 2025, including
other countries' 2025 outcomes. Other eligible countries receive 2026 forecasts.
Forecasts are model estimates, with no calibrated uncertainty interval claimed.
No source or output data is embedded in the Vega-Lite specifications or JavaScript.

The BRICS project chart uses Vega-Lite JSON and vegaEmbed, as in the course.
The chart data, country choices, estimates and design adaptations are this
project's own work. They are not supplied examples or official statistics.

| Reference | Pattern adapted |
| --- | --- |
| [Richard Davies: chartLine2.json](https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartLine2.json) | Long-form country time series, line marks, x/y/color encodings and filters |
| [Week 9: DS9_05_input_text_filter.json](https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json) | Parameter values used in filter transforms |
| [Week 9: DS9_09_hover_select.json](https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_09_hover_select.json) | Country point selection, transparent wide line hit area, conditional opacity |
| [Week 9: DS9_10_checkbox.json](https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_10_checkbox.json) | Checkbox parameters and adjustable axis domains |
| [Week 10: DS10_1_Supervised_LinReg1.ipynb](https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week10/notebooks/DS10_1_Supervised_LinReg1.ipynb) | sklearn.linear_model.LinearRegression, fit and predict, error comparison with a baseline |

## Project adaptations

- Vega-Lite renders every plotted line, axis, point, flag image and label leader.
- HTML controls update Vega parameter signals. They preserve the requested flag
  legend and Total/Male/Female buttons. Country flags use image marks.
- Layered point marks distinguish published values, endpoint averages and
  regression forecasts. Window/flatten transforms split adjacent-year line
  segments so estimates can use dashed lines without bridging missing cells.
- JavaScript prepares collision-spaced endpoint label positions and the HTML
  data table. This is an additional display adaptation, not copied course code.
- PDF extraction uses pdfplumber because the source was supplied as a PDF.
  This extraction is a project-specific extension, not a course notebook.
- Endpoint averaging follows the user's specified rule. It is not presented as
  a method prescribed by the professor.
- Regression uses a year predictor rather than the classroom Glasgow variables.
  Rolling chronological tests replace the random train/test split to avoid
  training on future observations. Five training years, bounds and composition
  normalisation are project choices, not claims about the lecture specification.

## Files

`charts/project/brics_labour.json` contains the Vega-Lite specification.
`project.js` supplies the named datasets, connects controls and handles layout.
The saved chart specification contains no extracted observations. The published charts load the cleaned JSON inputs under `data/project/`.
PDF extraction, raw CSVs and the original PDF stay outside the repository.
The linked Colab notebook reproduces extraction and the model for illustration 8.

`scripts/build_project_chart.py` rebuilds the chart specification. The PDF
extraction pipeline and original inputs are retained locally outside this
website repository. The linked Colab notebook documents extraction, cleaning, model testing and exports.

The previous native SVG plotting implementation is superseded.

## Chart 02: gender participation gap

`charts/project/brics_gender_gap.json` is a project-specific connected-dot
adaptation using layered Vega-Lite rule, point, text and image marks. The Week 9
parameter/filter pattern above connects the year slider and sort selector to
Vega signals. This connected-dot layout is not claimed to be an unchanged
classroom example. Country colours and local flag assets follow Chart 01.

`project-gender-gap.js` pairs published male and female participation records
from the same country and source year. It uses `observed_value` only and
excludes all imputed cells and forecasts. Vega-Lite calculates male minus female
in percentage points and sorts the plotted rows. Default year 2024 maximises
recent paired coverage. Missing pairs are listed below the chart and retained
in the accessible table, without zero filling. China lacks a sex breakdown.
Ethiopia remains excluded by project choice. All source definitions and period
differences still apply. The 0–100% rate axis is fixed across years.

`scripts/build_project_gender_gap.py` regenerates the data-free specification.
No new extracted dataset or PDF extraction script is added to the repository.

## Chart 03: employment composition

The horizontal stacked-bar pattern comes from [Richard Davies:
chartBar4.json](https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartBar4.json).
The original uses categorical y, quantitative x and component colours. Chart 03
adapts it to three employment industries and a 100% composition. Week 9
DS9_05_input_text_filter.json supplies the parameter/filter approach for year
and population controls. Additional sorting, flags, midpoint labels and source
validation are project adaptations using Vega-Lite transforms and marks.

`charts/project/brics_sector_mix.json` contains the data-free specification.
`scripts/build_project_sector_mix.py` regenerates it. `project-sector-mix.js`
pairs only published sector observations from the existing local labour JSON.
There is no new charting library, dataset download or extraction pipeline.

Complete three-sector sets are required. Published totals must be within 0.15
percentage points of 100, the maximum deviation from independently rounding
three percentages to one decimal place. Bar widths are normalised for these
rounding differences only. Labels, tooltips and the HTML table preserve source
percentages. Larger discrepancies are excluded and explicitly flagged. No
endpoint averages or regression forecasts are used. The year range remains
2016–2025 and Ethiopia remains excluded. Sector colours are consistent across
countries, while flags and country-name colours preserve country identity.

## Chart 04: annual inflation and cumulative price index

Lecture 9 slide 30 links to [chartINF22.json](https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/ONSinflation/chartINF22.json),
a rect/colour heatmap of joint price-change distributions. This project adapts
those marks and encodings to a labelled country-by-year matrix. It does not
copy the original distribution bins or imply they were country/year data.
Lecture 9 slide 18 links to [chartLine10.json](https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartLine10.json),
which rebases existing GDP levels to 100. Our cumulative CPI mode instead
constructs an index by compounding consecutive reported percentage changes.
This calculation is a project adaptation of the indexing concept. Week 9
parameter/filter patterns connect the view and country controls.

`charts/project/brics_inflation.json` is a data-free specification, regenerated
by `scripts/build_project_inflation.py`. It uses only the existing Vega-Lite,
Vega and vegaEmbed libraries. `project-inflation.js` loads the cleaned published
CPI JSON and computes indices at runtime. No PDF extraction script or source
observations are embedded in the repository's chart code.

Only Table 5.1 consumer-price percentage changes are used, not PPI or country
tables with different index bases. Null, zero and negative rates are distinct.
Index base defaults to 2016. Its rate is not applied to index 100. Subsequent
annual rates are compounded in order, with no rounding between years and no
bridging missing values. Display values round to one decimal. A published
base-year rate is required as a conservative coverage rule. Iran is excluded from every cumulative-index selection by project choice,
including the plotted rows, colour domain, flags, counts and data table. Its
published 2020–2023 rates remain available in the annual inflation view.
The resulting index is derived from rounded summary rates, not an official
CPI level series or a comparison of price levels across national baskets.
Raw extraction and CSVs stay local; cleaned chart JSON is published with source metadata.

## Chart 05: ranked country indicators

The user replaced the initial bubble chart with ranked horizontal bars.
The horizontal-bar foundation follows the already reviewed professor library
[chartBar4.json](https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartBar4.json).
Year and indicator parameters follow the Week 9 filter examples.
Single-series ranking, direct labels, flags and source checks are project
adaptations. Vega-Lite and vegaEmbed remain the only charting tools.

The historical filenames brics_economy_bubbles.json,
build_project_economy_bubbles.py and project-economy-bubbles.js are retained
to preserve existing links. The specification is data-free.
GDP and labour indicators are plotted separately, so only the selected
observation is required. Population is no longer an encoding or eligibility
requirement. No endpoint averages or forecasts are used.

GDP uses current US dollars on a zero-based linear 0–60000 axis.
Unemployment uses 0–40%, participation 0–100%, fixed across years.
Bars sort highest first. A high value is not necessarily a favourable outcome.
Iran remains excluded from this chart because its GDP unit is million rial.
Ethiopia remains excluded. China participation is excluded because of the
source definition and missing sex breakdowns. Urban surveyed unemployment
remains available with a definition note. National reporting periods differ,
including India financial-year GDP and PLFS July–June labels through 2024.
Local source data and extraction code remain excluded from publication.

## Chart 06: trade surpluses and deficits

Vega-Lite bar encodings build on the previously reviewed professor library
chartBar4.json. The Week 9 DS9_05 parameter/filter pattern controls year,
trade coverage and units. Vertical diverging columns, zero reference line,
signed labels, derived trade measures and flag labels are project adaptations.
This is not an exact copy of a classroom chart. No charting library was added.

Table 14.1 printed pages287–289 supplies separate import/export pairs for
goods, services and goods with commercial services. Footnotes on293 describe
national reporting differences. Combined totals are used directly as published,
never reconstructed from goods and services. India commercial services excludes
government goods/services n.i.e. and financial-year labels differ from calendar
years. Its2025 goods figures are provisional. Indonesia goods use IMTS.

Balance in US$ billion = (exports in million − imports in million) /1000.
Relative balance =100×(exports−imports)/(exports+imports). This is a share of
total trade, not GDP, and is not the current-account balance. Full precision
is used for calculation and ranking, with one decimal displayed. Fixed axes
are±60% or±1200US$billion across all available years and categories. All
observed displayed values fit these bounds. Missing pairs remain absent.

The data-free spec is charts/project/brics_trade_balance.json, generated by
scripts/build_project_trade_balance.py. Runtime project-trade-balance.js loads
the published cleaned trade.json, derives balances and manages an accessible
data table. Raw CSVs and the PDF extraction script remain local; the cleaned chart JSON is published.
The extractor is outside the repository at work/brics/local_pipeline.
Ethiopia stays excluded. Iran is included only for published goods pairs2020–2023.
Earlier Iran CPI-index exclusion is not applied to unrelated trade data.

## Chart 07: tourism recovery,2019=100

Line encodings adapt the previously reviewed professor library chartLine2.json.
The Week9 parameter/filter pattern controls the end year. A JavaScript embed
loop reuses the technique from the portfolio CC6 dashboard. Seven responsive
mini panels, source-total validation, country focus, fixed shared scales and
within-country2019 indexing are project adaptations, not an exact classroom
example. Vega-Lite and vegaEmbed remain the charting tools.

The data-free template charts/project/brics_tourism_recovery.json is generated
by scripts/build_project_tourism_recovery.py. Runtime project-tourism-recovery.js
loads the published cleaned tourism.json, prepares indices, then embeds one copy per
country through a loop. Segment rows are emitted only for two consecutive
observed years. Missing years are never bridged, interpolated or forecast.
A year slider progressively reveals observations through2020–2025. The country
menu focuses a single panel or restores the comparison. Both axes remain fixed:
2019–2025 and0–160 index units. The dashed100 line is each country's own2019 total.

Source totals use country tables15.2.1/2/5/7/8/9/10, printed342/344/348/351/352/354/356.
China and UAE units are thousands, other chosen series use individual visit or
arrival counts. Unit multipliers cancel in the within-country index. Accessible
table values convert explicit source units to million visits. They are not
necessarily unique people and national definitions are not harmonised by rebasing.
Brazil follows its revised country table. Russia's methodology is adopted2019.
India consistently uses15.2.5 total1527144 for2021, retaining the discrepancy with
1527114 in15.3.5 rather than averaging or silently correcting it.

Egypt's country table15.2.3 has missing national totals. Indonesia15.2.6 contains
regional rows without a Total and its unit presentation is ambiguous. Neither
country is reconstructed by summing regional components. They remain visible as
missing in the dropdown/data table. Ethiopia stays excluded. China totals2020–22,
UAE after2021 and Iran after2024 remain missing. No unsupported total is supplied.
Source extraction code remains outside the repository at work/brics/local_pipeline,
and raw tourism CSV/provenance files remain local. Cleaned tourism.json is published.
