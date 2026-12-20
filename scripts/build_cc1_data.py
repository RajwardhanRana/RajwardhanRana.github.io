"""Build CC1 from saved official source responses; no forecasts or imputation."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'data/cc1'
COUNTRIES = {'IND': 'India', 'PAK': 'Pakistan', 'BGD': 'Bangladesh', 'NPL': 'Nepal', 'LKA': 'Sri Lanka'}
COLORS = ['#087f8c', '#b25e23', '#527a37', '#775fa5', '#c04154']
START, END = 2016, 2025
for folder in ['charts/cc1', 'data/cc1', 'scripts']:
    (ROOT / folder).mkdir(parents=True, exist_ok=True)

inflation = json.loads((WORK / 'worldbank_inflation_response.json').read_text())
gdp = json.loads((WORK / 'worldbank_gdp_response.json').read_text())
assert inflation[0]['pages'] == gdp[0]['pages'] == 1
assert inflation[0]['total'] == len(inflation[1])
assert gdp[0]['total'] == len(gdp[1])

# Values read from the official FRED table, which credits World Bank WDI.
# Only fill absent NPL observations, never replace a non-null API observation.
# FRED source page: https://fred.stlouisfed.org/data/FPCPITOTLZGNPL
# Last updated on that page: 2026-10-13. This differs from the 2026-12-16 API vintage.
nepal_fred = {
    2017: 2.77703998300210, 2018: 4.40659410175714, 2019: 5.56616035243722,
    2020: 5.05635826238499, 2021: 4.12676744440695, 2022: 7.67020579380280,
    2023: 7.11587261530826, 2024: 4.68509654265769, 2025: 2.65334269811436,
}
lookup = {(r['countryiso3code'], int(r['date'])): r['value'] for r in inflation[1]}
rows = []
for code, name in COUNTRIES.items():
    for year in range(START, END + 1):
        value = lookup.get((code, year))
        source = 'World Bank WDI API'
        if code == 'NPL' and value is None and year in nepal_fred:
            value = nepal_fred[year]
            source = 'World Bank WDI via FRED, vintage 2026-10-13'
        if value is None:
            source = 'Not available'
        rows.append({'Year': year, 'Country': name, 'ISO3': code, 'Inflation': value, 'Source': source})
assert len(rows) == 50
assert len({(r['ISO3'], r['Year']) for r in rows}) == 50
assert all(r['Inflation'] is not None for r in rows if r['Year'] <= 2025)
assert all(r['Inflation'] is None for r in rows if r['Year'] == 2026)
with (ROOT / 'data/cc1/south_asia_inflation_long.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['Year', 'Country', 'ISO3', 'Inflation', 'Source'])
    writer.writeheader(); writer.writerows(rows)

gdp_lookup = {int(r['date']): r['value'] for r in gdp[1]}
gdp_rows = [{'Year': y, 'GDP_per_capita_USD': gdp_lookup.get(y)} for y in range(START, END + 1)]
assert all(r['GDP_per_capita_USD'] is not None for r in gdp_rows if r['Year'] <= 2025)
assert len(gdp_rows) == 10
with (ROOT / 'data/cc1/india_gdp_per_capita.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['Year', 'GDP_per_capita_USD'])
    writer.writeheader(); writer.writerows(gdp_rows)

config = {
    'background': 'transparent', 'font': 'Arial', 'view': {'stroke': None},
    'axis': {'labelFontSize': 12, 'titleFontSize': 12, 'titleFontWeight': 'normal',
             'labelColor': '#56616d', 'titleColor': '#34424f', 'titlePadding': 14,
             'gridColor': '#e6e9eb', 'gridOpacity': 1, 'domain': False, 'tickColor': '#ccd2d6', 'labelPadding': 7},
    'legend': {'labelFontSize': 12, 'labelColor': '#34424f', 'symbolStrokeWidth': 3}
}
x = {'field': 'Year', 'type': 'quantitative', 'title': None,
     'scale': {'domain': [2016, 2025], 'nice': False},
     'axis': {'format': 'd', 'values': [2016, 2018, 2020, 2022, 2025], 'grid': False, 'labelOverlap': False}}
multi = {
    '$schema': 'https://vega.github.io/schema/vega-lite/v6.json',
    'description': 'CC1: World Bank annual CPI inflation for five South Asian countries, long-form CSV. Adapted from Richard Davies chartLine2.json. Nepal 2017-2025 uses the World Bank series distributed by FRED. Annual observations for 2016 to 2025.',
    'width': 'container', 'height': 340, 'autosize': {'type': 'fit', 'contains': 'padding'},
    'data': {'url': 'data/cc1/south_asia_inflation_long.csv',
             'format': {'type': 'csv', 'parse': {'Year': 'number', 'Inflation': 'number'}}},
    'mark': {'type': 'line', 'strokeWidth': 2.7, 'clip': True, 'invalid': 'break-paths-show-domains'},
    'encoding': {
        'x': x,
        'y': {'field': 'Inflation', 'type': 'quantitative', 'title': 'Annual CPI inflation (%)',
              'scale': {'zero': True}, 'axis': {'format': '.0f'}},
        'color': {'field': 'Country', 'type': 'nominal', 'title': None,
                  'scale': {'domain': list(COUNTRIES.values()), 'range': COLORS},
                  'legend': {'orient': 'bottom', 'columns': 3, 'symbolType': 'stroke'}},
        'order': {'field': 'Year', 'type': 'quantitative'},
        'tooltip': [{'field': 'Country', 'type': 'nominal'}, {'field': 'Year', 'type': 'ordinal'},
                    {'field': 'Inflation', 'type': 'quantitative', 'title': 'Inflation (%)', 'format': '.2f'}]
    }, 'config': config
}
single = {
    '$schema': 'https://vega.github.io/schema/vega-lite/v6.json',
    'description': 'CC1: one-line India GDP per capita chart, current US dollars, World Bank NY.GDP.PCAP.CD. Adapted from Richard Davies chartLine0.json. Nominal data, not constant-price or PPP income. Annual observations for 2016 to 2025.',
    'width': 'container', 'height': 320, 'autosize': {'type': 'fit', 'contains': 'padding'},
    'data': {'url': 'data/cc1/india_gdp_per_capita.csv',
             'format': {'type': 'csv', 'parse': {'Year': 'number', 'GDP_per_capita_USD': 'number'}}},
    'mark': {'type': 'line', 'color': COLORS[0], 'strokeWidth': 3, 'clip': True, 'invalid': 'break-paths-show-domains'},
    'encoding': {
        'x': x,
        'y': {'field': 'GDP_per_capita_USD', 'type': 'quantitative', 'title': 'GDP per capita (current US$)',
              'scale': {'zero': True}, 'axis': {'format': '$,.0f', 'tickCount': 6}},
        'order': {'field': 'Year', 'type': 'quantitative'},
        'tooltip': [{'field': 'Year', 'type': 'ordinal'},
                    {'field': 'GDP_per_capita_USD', 'type': 'quantitative', 'title': 'GDP per capita (US$)', 'format': '$,.0f'}]
    }, 'config': config
}
for filename, spec in [('south_asia_inflation.json', multi), ('india_gdp_per_capita.json', single)]:
    (ROOT / 'charts/cc1' / filename).write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')

