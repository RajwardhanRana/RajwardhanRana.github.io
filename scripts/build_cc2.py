import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'charts/cc2'
OUT.mkdir(parents=True, exist_ok=True)

charts = [
    ('unem', 'india_unemployment', 'India unemployment',
     'ILO estimate | % of labour force | World Bank via ECO API',
     'Labour force (%)', 'line', '#087f8c'),
    ('empl', 'india_employment', 'India employment to population ratio',
     'World Bank via ECO API | Annual observations',
     'Employment to population ratio (%)', 'bar', '#b25e23')
]

for series, filename, title, subtitle, unit, mark, colour in charts:
    # Transcribed from the ECO Create tool's Code tab, retaining the original export.
    exported = {
        '$schema': 'https://vega.github.io/schema/vega-lite/v5.json',
        'title': {'text': title, 'anchor': 'start', 'subtitle': subtitle,
                  'fontSize': '14', 'subtitleFontSize': '12',
                  'color': '#000000', 'subtitleColor': '#000000'},
        'height': '320', 'width': 'container',
        'autosize': {'type': 'fit', 'contains': 'padding'},
        'background': '#ffffff', 'view': {'fill': '#ffffff', 'strokeOpacity': 0},
        'data': {'url': f'https://api.economicsobservatory.com/ind/{series}?vega',
                 'format': {'type': 'json'}},
        'mark': {'type': mark, 'color': colour, 'strokeWidth': '2'},
        'encoding': {
            'x': {'field': 'date', 'type': 'temporal',
                  'axis': {'title': '', 'titleColor': '#122B39', 'grid': False}},
            'y': {'field': 'value', 'type': 'quantitative',
                  'axis': {'title': unit, 'titleColor': '#122B39', 'grid': False}}
        }
    }
    (OUT / f'{filename}_eco_export.json').write_text(json.dumps(exported, indent=2) + '\n', encoding='utf-8')
    response = json.loads((ROOT / f'data/cc2/{series}_response.json').read_text())
    data = response['data'] if isinstance(response, dict) else response
    selected = [r for r in data if 2016 <= int(r['date'][:4]) <= 2025]
    assert len(selected) == 10
    assert len({r['date'] for r in selected}) == 10
    assert all(isinstance(r['value'], (int, float)) and 0 <= r['value'] <= 100 for r in selected)
    selected.sort(key=lambda r: r['date'])
    (ROOT / f'data/cc2/{series}.json').write_text(json.dumps(selected, indent=2) + '\n', encoding='utf-8')
    spec = copy.deepcopy(exported)
    spec['$schema'] = 'https://vega.github.io/schema/vega-lite/v6.json'
    spec['data']['url'] = f'data/cc2/{series}.json'
    spec['height'] = 320
    spec['title']['fontSize'] = 16
    spec['title']['subtitleFontSize'] = 11
    spec['title']['subtitle'] = ['2016 to 2025', subtitle]
    spec['mark']['strokeWidth'] = 2.5
    spec['transform'] = [{'calculate': 'year(toDate(datum.date))', 'as': 'Year'}]
    spec['encoding']['x'] = {
        'field': 'Year', 'type': 'ordinal' if mark == 'bar' else 'quantitative',
        'title': None, 'axis': {'labelAngle': 0, 'grid': False}
    }
    if mark == 'line':
        spec['encoding']['x'].update({'scale': {'domain': [2016, 2025], 'nice': False}})
        spec['encoding']['x']['axis'].update({'format': 'd', 'values': [2016, 2018, 2020, 2022, 2025]})
        spec['encoding']['order'] = {'field': 'Year', 'type': 'quantitative'}
    spec['encoding']['y']['scale'] = {'zero': True}
    spec['encoding']['tooltip'] = [
        {'field': 'Year', 'type': 'ordinal', 'title': 'Year'},
        {'field': 'value', 'type': 'quantitative', 'title': unit, 'format': '.2f'}
    ]
    (OUT / f'{filename}.json').write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')

metadata = {
    'builder': 'https://www.economicsobservatory.com/create',
    'country': 'India', 'years': [2016, 2025],
    'datasets': {
        series: {'api': f'https://api.economicsobservatory.com/ind/{series}?vega',
                 'cache': f'https://eco-temp-cache.s3.eu-west-2.amazonaws.com/ind/{series}.json'}
        for series in ['unem', 'empl']
    },
    'processing': ['Original builder exports retained', 'Saved ECO cache response',
                   'Selected 2016 to 2025 without changing values',
                   'Numeric display options, annual axis, zero baseline and tooltips added'],
    'unemployment_denominator': 'Labour force',
    'employment_denominator': 'Population; distinct from the labour force denominator'
}
(ROOT / 'data/cc2/provenance.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
print('CC2: two original ECO builder designs, ten observations per chart.')
