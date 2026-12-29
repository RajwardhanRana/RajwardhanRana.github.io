pass                                                       

                                                                       
                                                                 
                                                                           
   
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
countries = ['Brazil', 'China', 'Egypt', 'India', 'Indonesia', 'Iran', 'Russia', 'South Africa', 'UAE']
colours = ['#168447', '#d52832', '#202020', '#ed7d16', '#168e9d', '#a7448c', '#306fc0', '#7954ad', '#7b4e2c']
tooltip = [
    {'field': 'country', 'title': 'Country', 'type': 'nominal'},
    {'field': 'year', 'title': 'Year', 'type': 'ordinal'},
    {'field': 'female', 'title': 'Female participation (%)', 'type': 'quantitative', 'format': '.1f'},
    {'field': 'male', 'title': 'Male participation (%)', 'type': 'quantitative', 'format': '.1f'},
    {'field': 'gap', 'title': 'Male − female (percentage points)', 'type': 'quantitative', 'format': '.1f'},
    {'field': 'status', 'title': 'Source status', 'type': 'nominal'},
]
x = lambda field: {'field': field, 'type': 'quantitative', 'scale': {'domain': [0, 100]}, 'axis': {'title': 'Labour force participation (%)', 'values': {'expr': 'gapTicks'}, 'labelPadding': 8, 'titlePadding': 16, 'gridColor': '#e9eeec', 'domain': False, 'tickSize': 0}}
colour = {'field': 'country', 'type': 'nominal', 'scale': {'domain': countries, 'range': colours}, 'legend': None}
spec = {
    '$schema': 'https://vega.github.io/schema/vega-lite/v6.json',
    'description': 'Gender participation gap: connected published female and male observations. Gap = male minus female, in percentage points. No estimates. Ethiopia excluded by project choice. China lacks sex-disaggregated data.',
    'usermeta': {'source': 'BRICS Joint Statistical Publication 2026, Table 3.1, printed pp. 51 and 55', 'course_references': ['https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json', 'https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_09_hover_select.json'], 'adaptation': 'Layered rules, points, text and flag images form a project-specific connected-dot design. HTML year and sort controls update Vega signals. Dataset supplied at runtime.'},
    'data': {'name': 'genderPairs'},
    'width': 700, 'height': 464,
    'padding': {'left': 120, 'right': 68, 'top': 24, 'bottom': 52},
    'autosize': {'type': 'none', 'contains': 'content'},
    'params': [{'name': 'gapYear', 'value': 2024}, {'name': 'sortMode', 'value': 'gapDesc'}, {'name': 'showRates', 'value': True}, {'name': 'gapTicks', 'value': list(range(0, 101, 10))}],
    'transform': [
        {'filter': 'datum.year === gapYear && isValid(datum.male) && isValid(datum.female)'},
        {'calculate': 'datum.male - datum.female', 'as': 'gap'},
        {'calculate': "sortMode === 'gapAsc' ? -datum.gap : sortMode === 'femaleDesc' ? datum.female : sortMode === 'alphabetical' ? -datum.alphabetical : datum.gap", 'as': 'sortValue'},
        {'calculate': "format(datum.gap, '.1f') + ' pp'", 'as': 'gapLabel'},
        {'calculate': "format(datum.female, '.1f') + '%'", 'as': 'femaleLabel'},
        {'calculate': "format(datum.male, '.1f') + '%'", 'as': 'maleLabel'},
    ],
    'encoding': {'y': {'field': 'country', 'type': 'nominal', 'sort': {'field': 'sortValue', 'order': 'descending'}, 'axis': None, 'scale': {'paddingInner': .4, 'paddingOuter': .5}}, 'tooltip': tooltip},
    'layer': [
        {'mark': {'type': 'rule', 'strokeWidth': 4, 'opacity': .45, 'strokeCap': 'round'}, 'encoding': {'x': x('female'), 'x2': {'field': 'male'}, 'color': colour}},
        {'mark': {'type': 'rule', 'strokeWidth': 24, 'opacity': 0}, 'encoding': {'x': x('female'), 'x2': {'field': 'male'}}},
        {'mark': {'type': 'point', 'shape': 'circle', 'filled': True, 'size': 145, 'color': '#7552a3', 'stroke': '#ffffff', 'strokeWidth': 2, 'opacity': 1}, 'encoding': {'x': x('female')}},
        {'mark': {'type': 'point', 'shape': 'square', 'filled': True, 'size': 125, 'color': '#126c70', 'stroke': '#ffffff', 'strokeWidth': 2, 'opacity': 1}, 'encoding': {'x': x('male')}},
        {'transform': [{'filter': 'showRates'}], 'mark': {'type': 'text', 'dy': -18, 'fontSize': 11, 'fontWeight': 600, 'color': '#7552a3'}, 'encoding': {'x': x('female'), 'text': {'field': 'femaleLabel'}}},
        {'transform': [{'filter': 'showRates'}], 'mark': {'type': 'text', 'dy': -18, 'fontSize': 11, 'fontWeight': 600, 'color': '#126c70'}, 'encoding': {'x': x('male'), 'text': {'field': 'maleLabel'}}},
        {'mark': {'type': 'image', 'width': 23, 'height': 17}, 'encoding': {'x': {'value': {'expr': 'showRates ? -104 : -92'}}, 'url': {'field': 'flagUrl'}}},
        {'mark': {'type': 'text', 'align': 'left', 'fontSize': 11, 'fontWeight': 600}, 'encoding': {'x': {'value': {'expr': 'showRates ? -85 : -75'}}, 'text': {'field': 'country'}, 'color': colour}},
        {'mark': {'type': 'text', 'align': 'left', 'fontSize': 12, 'fontWeight': 600, 'color': '#243b46'}, 'encoding': {'x': {'value': 'width', 'offset': 14}, 'text': {'field': 'gapLabel'}}},
    ],
    'config': {'background': '#ffffff', 'font': 'Arial', 'view': {'stroke': None}, 'axis': {'labelColor': '#61727a', 'titleColor': '#43535c', 'titleFontWeight': 'normal', 'labelFontSize': 11}},
}
(ROOT / 'charts/project/brics_gender_gap.json').write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')
