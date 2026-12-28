"""Build the BRICS Vega-Lite specification from PP434 chart patterns.

References: Richard Davies chartLine2.json and Week 9 DS9_05, DS9_09,
DS9_10. Layers for estimate symbols and local flag images are adaptations.
No data extraction or statistical changes are made by this script.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'charts/project'
OUT.mkdir(parents=True,exist_ok=True)
COUNTRIES=['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE']
COLOURS=['#168447','#d52832','#202020','#ed7d16','#168e9d','#a7448c','#306fc0','#7954ad','#7b4e2c']
colour={'field':'country','type':'nominal','scale':{'domain':COUNTRIES,'range':COLOURS},'legend':None}
opacity={'condition':{'param':'hoverCountry','value':1},'value':0.17}
tooltip=[{'field':f,'type':t,'title':label} for f,t,label in [
    ('country','nominal','Country'),('year','ordinal','Year'),('sex','nominal','Sex'),
    ('plotValue','quantitative','Value'),('unit','nominal','Unit'),('status','nominal','Status'),
    ('estimation','nominal','Estimation details')]]
tooltip[3]['format']=',.2f'
filters=[
    {'filter':'datum.year >= 2016 && datum.year <= 2025'},
    {'filter':"datum.country !== 'Ethiopia'"},
    {'filter':'datum.indicator === currentIndicator && datum.sex === currentSex'},
    {'filter':"!(currentIndicator === 'employment' && datum.country === 'India')"},
    {'filter':'indexof(selectedCountries, datum.country) >= 0'},
    {'calculate':"((datum.status === 'Endpoint average' && !includeAverages) || (datum.status === 'Regression forecast' && !includeForecasts)) ? null : datum.value",'as':'plotValue'},
]
segments=[
    {'window':[{'op':'lag','field':'plotValue','as':'previousValue'},
        {'op':'lag','field':'year','as':'previousYear'},
        {'op':'lag','field':'status','as':'previousStatus'}],
        'sort':[{'field':'year','order':'ascending'}],'groupby':['country']},
    {'filter':'isValid(datum.plotValue) && isValid(datum.previousValue)'},
    {'calculate':"datum.country + '-' + datum.year",'as':'segmentId'},
    {'calculate':"datum.status !== 'Observed' || datum.previousStatus !== 'Observed' || datum.year-datum.previousYear > 1 ? 'Estimated' : 'Published'",'as':'segmentType'},
    {'calculate':'[datum.year, datum.previousYear]','as':'segmentYears'},
    {'calculate':'[datum.plotValue, datum.previousValue]','as':'segmentValues'},
    {'flatten':['segmentYears','segmentValues'],'as':['lineYear','lineValue']},
]
line_encoding={
    'x':{'field':'lineYear','type':'quantitative'},
    'y':{'field':'lineValue','type':'quantitative'},
    'detail':{'field':'segmentId','type':'nominal'},
    'order':{'field':'lineYear','type':'quantitative'},
    'strokeDash':{'field':'segmentType','type':'nominal','scale':{'domain':['Published','Estimated'],'range':[[1,0],[5,5]]},'legend':None},
}
spec={
    '$schema':'https://vega.github.io/schema/vega-lite/v6.json',
    'description':'BRICS labour data. Adapted from Richard Davies chartLine2.json and PP434 Week 9 parameter/filter, hover selection and checkbox examples. Original project-specific additions: status layers, flagged end labels and country/sex controls. Forecasts are provisional.',
    'usermeta':{
        'course_references':[
            'https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartLine2.json',
            'https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json',
            'https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_09_hover_select.json',
            'https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_10_checkbox.json'],
        'notes':'HTML controls update Vega parameter signals. All lines, axes, point symbols, flag images and leader rules are Vega-Lite marks. Endpoint label spacing is prepared in JavaScript. Python handles source extraction and estimation.'},
    'width':610,'height':410,
    'padding':{'left':50,'right':140,'top':24,'bottom':45},
    'autosize':{'type':'none','contains':'content'},
    'data':{'name':'labour'},
    'params':[
        {'name':'currentIndicator','value':'participation'},
        {'name':'currentSex','value':'Total'},
        {'name':'includeAverages','value':True},
        {'name':'includeForecasts','value':True},
        {'name':'selectedCountries','value':COUNTRIES},
        {'name':'yDomain','value':[35,85]},
        {'name':'yTicks','value':list(range(35,86,5))},
        {'name':'xTicks','value':list(range(2016,2026))},
        {'name':'unitTitle','value':'Percentage (%)'},
        {'name':'showCountryNames','value':True},
    ],
    'transform':filters,
    'encoding':{
        'x':{'field':'year','type':'quantitative','scale':{'domain':[2016,2025],'nice':False,'zero':False},
            'axis':{'title':'Year','values':{'expr':'xTicks'},'format':'d','grid':False,'labelAngle':0,'labelFlush':False}},
        'y':{'field':'plotValue','type':'quantitative','scale':{'domain':{'expr':'yDomain'},'nice':False,'zero':False},
            'axis':{'title':{'expr':'unitTitle'},'values':{'expr':'yTicks'},'format':',.0f','grid':True}},
        'color':colour,'opacity':opacity,
    },
    'layer':[
        {'name':'lineHit','params':[{'name':'hoverCountry','select':{'type':'point','fields':['country'],'on':'pointerover','clear':'pointerout'}}],
            'transform':segments,'mark':{'type':'line','strokeWidth':12,'stroke':'transparent','aria':False},'encoding':line_encoding},
        {'name':'countryLines','transform':segments,'mark':{'type':'line','strokeWidth':2.1,'aria':False},'encoding':line_encoding},
        {'name':'publishedPoints','transform':[{'filter':"isValid(datum.plotValue) && datum.status === 'Observed'"}],
            'mark':{'type':'point','filled':True,'size':25,'stroke':'white','strokeWidth':0.6},'encoding':{'tooltip':tooltip,'description':{'field':'accessibleLabel'}}},
        {'name':'estimatedPoints','transform':[{'filter':"isValid(datum.plotValue) && datum.status !== 'Observed'"}],
            'mark':{'type':'point','filled':True,'fill':'white','strokeWidth':1.7,'size':80},
            'encoding':{'stroke':colour,'shape':{'field':'status','type':'nominal','scale':{'domain':['Endpoint average','Regression forecast'],'range':['diamond','triangle-up']},'legend':None},'tooltip':tooltip,'description':{'field':'accessibleLabel'}}},
        {'name':'endLeaders','data':{'name':'endpoints'},'mark':{'type':'rule','strokeWidth':0.9,'aria':False},
            'encoding':{'x2':{'value':{'expr':'width + 12'}},'y2':{'field':'labelValue'},'tooltip':tooltip}},
        {'name':'endFlags','data':{'name':'endpoints'},'mark':{'type':'image','width':24,'height':18,'align':'left','baseline':'middle'},
            'encoding':{'x':{'value':{'expr':'width + 18'}},'y':{'field':'labelValue','type':'quantitative'},'url':{'field':'flagUrl','type':'nominal'},'tooltip':tooltip,'description':{'field':'accessibleLabel'}}},
        {'name':'endNames','data':{'name':'endpoints'},'transform':[{'filter':'showCountryNames'}],
            'mark':{'type':'text','align':'left','baseline':'middle','fontSize':11,'fontWeight':600},
            'encoding':{'x':{'value':{'expr':'width + 50'}},'y':{'field':'labelValue','type':'quantitative'},'text':{'field':'country'},'tooltip':tooltip,'description':{'field':'accessibleLabel'}}},
    ],
    'config':{'background':'white','font':'Arial','view':{'stroke':None},
        'axis':{'domain':False,'ticks':False,'labelFontSize':11,'labelColor':'#62717a','labelPadding':8,
            'titleColor':'#53646d','titleFontSize':11,'titleFontWeight':'normal','titlePadding':12,
            'gridColor':'#e2e8e7','gridOpacity':0.8}},
}
# Data is supplied by project.js at runtime. Do not embed extracted data in
# the tracked chart specification. Local inputs are excluded by .gitignore.
(OUT/'brics_labour.json').write_text(json.dumps(spec,indent=2),encoding='utf-8')
print('Built charts/project/brics_labour.json')
