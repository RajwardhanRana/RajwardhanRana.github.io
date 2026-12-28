"""Data-free Vega-Lite heatmap with annual and cumulative CPI modes.

Teaching basis: Lecture 9 slides 18 and 30, chartLine10.json rebasing and
chartINF22.json rect/colour heatmap. Year-country layout, compounding rounded
rates, missing-data handling and controls are project adaptations.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
COUNTRIES=['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE']
COLOURS=['#168447','#d52832','#202020','#ed7d16','#168e9d','#a7448c','#306fc0','#7954ad','#7b4e2c']
tooltip=[{'field':f,'type':t,'title':title} for f,t,title in [
    ('country','nominal','Country'),('year','ordinal','Year'),('displayValue','quantitative','Displayed value'),
    ('unit','nominal','Unit'),('rate','quantitative','Published annual CPI change (%)'),('cellStatus','nominal','Status')]]
tooltip[2]['format']='.1f';tooltip[4]['format']='.1f'
spec={
    '$schema':'https://vega.github.io/schema/vega-lite/v6.json',
    'description':'BRICS CPI heatmap, 2016–2025. Switch annual inflation (%) or a derived cumulative index with a chosen base year=100. Nulls stay grey. No imputation, forecasts or bridging missing rates. All source data supplied locally at runtime.',
    'usermeta':{'source':'BRICS Joint Statistical Publication 2026, Table 5.1, printed pp. 97–98','course_references':['https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/ONSinflation/chartINF22.json','https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartLine10.json','https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json'],'adaptations':'Lecture heatmap uses binned joint distributions. This project instead uses country/year cells with direct values, labels, flags, missing-data layer and HTML controls. A synthetic index is compounded from reported rates, unlike the lecture example which rebases existing levels.'},
    'data':{'name':'inflationCells'},'width':700,'height':450,
    'padding':{'left':120,'right':14,'top':12,'bottom':110},'autosize':{'type':'none','contains':'content'},
    'params':[{'name':'priceMode','value':'annual'},{'name':'priceCountries','value':COUNTRIES},{'name':'priceDomain','value':[-5,0,5,15,30,46]},{'name':'priceLegend','value':'Annual CPI change (%)'},{'name':'priceWhiteAbove','value':38}],
    'transform':[
        {'filter':"priceMode === 'annual' || datum.country !== 'Iran'"},
        {'filter':'indexof(priceCountries, datum.country) >= 0'},
        {'calculate':"priceMode === 'annual' ? datum.rate : datum.priceIndex",'as':'displayValue'},
        {'calculate':"priceMode === 'annual' ? '% change from preceding year' : datum.baseYear + ' = 100 (derived index)'",'as':'unit'},
        {'calculate':"priceMode === 'annual' ? (isValid(datum.rate) ? 'Published annual rate' : 'No published annual rate') : datum.indexStatus",'as':'cellStatus'},
        {'calculate':"isValid(datum.displayValue) ? format(datum.displayValue, '.1f') + (priceMode === 'annual' ? '%' : '') : '—'",'as':'cellLabel'},
    ],
    'encoding':{
        'x':{'field':'year','type':'ordinal','sort':'ascending','scale':{'domain':list(range(2016,2026)),'paddingInner':.055,'paddingOuter':.02},'axis':{'title':'Year','labelAngle':0,'labelPadding':10,'titlePadding':14,'domain':False,'tickSize':0}},
        'y':{'field':'country','type':'nominal','sort':COUNTRIES,'scale':{'paddingInner':.10,'paddingOuter':.08},'axis':None},'tooltip':tooltip,
    },
    'layer':[
        {'mark':{'type':'rect','color':'#e9edec','cornerRadius':3}},
        {'transform':[{'filter':'isValid(datum.displayValue)'}],'mark':{'type':'rect','cornerRadius':3},'encoding':{'color':{'field':'displayValue','type':'quantitative','scale':{'domain':{'expr':'priceDomain'},'range':['#2166ac','#f7f8f6','#fee6b4','#f7b267','#df7143','#973923'],'clamp':True,'interpolate':'rgb'},'legend':{'title':{'expr':'priceLegend'},'orient':'bottom','direction':'horizontal','gradientLength':350,'gradientThickness':12,'titlePadding':12,'format':'.0f','offset':24}}}},
        {'mark':{'type':'text','fontSize':11,'fontWeight':600},'encoding':{'text':{'field':'cellLabel'},'color':{'condition':{'test':'isValid(datum.displayValue) && datum.displayValue >= priceWhiteAbove','value':'#ffffff'},'value':'#17262c'}}},
        {'transform':[{'filter':'datum.year === 2016'}],'mark':{'type':'image','width':23,'height':17},'encoding':{'x':{'value':-104},'url':{'field':'flagUrl'}}},
        {'transform':[{'filter':'datum.year === 2016'}],'mark':{'type':'text','align':'left','fontSize':11,'fontWeight':600},'encoding':{'x':{'value':-85},'text':{'field':'country'},'color':{'field':'country','type':'nominal','scale':{'domain':COUNTRIES,'range':COLOURS},'legend':None}}},
    ],
    'resolve':{'scale':{'color':'independent'}},
    'config':{'background':'#ffffff','font':'Arial','view':{'stroke':None},'axis':{'labelColor':'#61727a','titleColor':'#43535c','labelFontSize':11,'titleFontWeight':'normal'},'legend':{'titleFontSize':12,'titleFontWeight':'normal','labelColor':'#61727a','titleColor':'#43535c'}},
}
(ROOT/'charts/project/brics_inflation.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
