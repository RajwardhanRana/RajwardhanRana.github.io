import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/cc3'
CHARTS = ROOT / 'charts/cc3'
CHARTS.mkdir(parents=True, exist_ok=True)
with (DATA / 'india_source.csv').open(encoding='utf-8', newline='') as f:
    rows = [r for r in csv.DictReader(f) if r['iso_code'] == 'IND' and 2016 <= int(r['year']) <= 2025]
rows.sort(key=lambda r: int(r['year']))
assert [int(r['year']) for r in rows] == list(range(2016, 2026))
generation, coal = [], []
for row in rows:
    year = int(row['year'])
    total = float(row['electricity_generation'])
    assert total > 0
    share = float(row['coal_share_elec'])
    assert 0 <= share <= 100
    assert abs(100 * float(row['coal_electricity']) / total - share) < 0.01
    coal.append({'Year': year, 'CoalShare': share})
    for name in ['Solar', 'Wind']:
        value = float(row[f'{name.lower()}_electricity'])
        assert 0 <= value <= total
        generation.append({'Year': year, 'Source': name, 'GenerationTWh': value})
assert len({(r['Year'], r['Source']) for r in generation}) == 20
for filename, data in [('solar_wind_long', generation), ('coal_share', coal)]:
    with (DATA / f'{filename}.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

config = {
    'background': 'transparent', 'font': 'Arial', 'view': {'stroke': None},
    'axis': {'labelFontSize': 12, 'titleFontSize': 12, 'titleFontWeight': 'normal',
             'labelColor': '#56616d', 'titleColor': '#34424f', 'titlePadding': 14,
             'gridColor': '#e6e9eb', 'domain': False, 'labelPadding': 7},
    'legend': {'labelFontSize': 12, 'orient': 'bottom', 'title': None}
}
base = {'$schema': 'https://vega.github.io/schema/vega-lite/v6.json',
        'width': 'container', 'height': 320,
        'autosize': {'type': 'fit', 'contains': 'padding'}, 'config': config}
x = {'field': 'Year', 'type': 'quantitative', 'title': None,
     'scale': {'domain': [2016, 2025], 'nice': False},
     'axis': {'format': 'd', 'values': [2016, 2018, 2020, 2022, 2025], 'grid': False}}
solar_wind = dict(base,
    description='India annual electricity generated from solar and wind, TWh. OWID energy dataset; no forecasts or capacity data.',
    data={'url': 'data/cc3/solar_wind_long.csv', 'format': {'type': 'csv'}},
    mark={'type': 'line', 'strokeWidth': 3, 'point': {'filled': True, 'size': 45}},
    encoding={
        'x': x,
        'y': {'field': 'GenerationTWh', 'type': 'quantitative', 'title': 'Electricity generation (TWh)', 'scale': {'zero': True}},
        'color': {'field': 'Source', 'type': 'nominal', 'title': None,
                  'scale': {'domain': ['Solar', 'Wind'], 'range': ['#b57312', '#087f8c']}},
        'order': {'field': 'Year', 'type': 'quantitative'},
        'tooltip': [{'field': 'Source', 'type': 'nominal'}, {'field': 'Year', 'type': 'ordinal'},
                    {'field': 'GenerationTWh', 'type': 'quantitative', 'title': 'Generation (TWh)', 'format': ',.2f'}]
    })
coal_share = dict(base,
    description='India coal electricity generation as a share of total electricity generation. Percentage, not absolute coal generation; zero-to-100 scale.',
    data={'url': 'data/cc3/coal_share.csv', 'format': {'type': 'csv'}},
    mark={'type': 'bar', 'color': '#4b5563', 'cornerRadiusTopLeft': 2, 'cornerRadiusTopRight': 2},
    encoding={
        'x': {'field': 'Year', 'type': 'ordinal', 'title': None, 'axis': {'labelAngle': 0}},
        'y': {'field': 'CoalShare', 'type': 'quantitative', 'title': 'Share of electricity generation (%)',
              'scale': {'domain': [0, 100], 'nice': False}, 'axis': {'values': [0, 20, 40, 60, 80, 100]}},
        'tooltip': [{'field': 'Year', 'type': 'ordinal'},
                    {'field': 'CoalShare', 'type': 'quantitative', 'title': 'Coal share (%)', 'format': '.2f'}]
    })
for name, spec in [('india_solar_wind', solar_wind), ('india_coal_share', coal_share)]:
    (CHARTS / f'{name}.json').write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')

with (DATA / 'owid_codebook.csv').open(encoding='utf-8') as f:
    definitions = [r for r in csv.DictReader(f) if r['column'] in
                   ['solar_electricity', 'wind_electricity', 'coal_share_elec', 'coal_electricity', 'electricity_generation']]
metadata = {
    'dataset': 'Our World in Data Energy',
    'source_url': 'https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv',
    'codebook_url': 'https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-codebook.csv',
    'country': 'India', 'years': [2016, 2025],
    'retrieved_utc': datetime.now(timezone.utc).isoformat(),
    'snapshot_sha256': hashlib.sha256((DATA / 'india_source.csv').read_bytes()).hexdigest(),
    'definitions': definitions,
    'processing': ['Selected India and 2016 to 2025', 'Reshaped solar and wind to long form',
                   'Retained source values; no interpolation or forecasts',
                   'Checked coal share against coal generation divided by total generation'],
    'limitations': ['Solar and wind are a subset of renewables; hydro and bioenergy excluded from chart 1',
                   'Electricity generation is distinct from installed generating capacity',
                   'A declining coal share need not imply declining absolute coal generation',
                   'Descriptive trends do not identify the causal impact of a policy']
}
(DATA / 'provenance.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
print('CC3: 20 solar/wind observations, 10 coal shares; 2016 to 2025.')
