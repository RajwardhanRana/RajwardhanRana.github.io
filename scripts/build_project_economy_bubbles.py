"""Data-free ranked bars. Course chartBar4 and Week9 parameter-filter adaptations.
Historical filenames retained to preserve existing preview links.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COUNTRIES=['Brazil','China','Egypt','India','Indonesia','Russia','South Africa','UAE']
COLOURS=['#168447','#d52832','#202020','#ed7d16','#168e9d','#306fc0','#7954ad','#7b4e2c']
colour={'field':'country','type':'nominal','scale':{'domain':COUNTRIES,'range':COLOURS},'legend':None}
x={'field':'value','type':'quantitative','stack':None,'scale':{'domain':{'expr':'economyXDomain'},'nice':False,'zero':True},'axis':{'title':{'expr':'economyXTitle'},'titleLimit':500,'titlePadding':18,'tickCount':4,'labelExpr':"economyIsGDP ? '$' + format(datum.value, '~s') : format(datum.value, '.0f') + '%'",'gridColor':'#e9eeec','domain':False,'tickSize':0,'labelPadding':8}}
spec={
 '$schema':'https://vega.github.io/schema/vega-lite/v6.json',
 'description':'Ranked horizontal bars for a selected published GDP or labour indicator. Missing values remain absent. No forecasts or imputation.',
 'usermeta':{'source':'BRICS Joint Statistical Publication 2026, Tables3.1 and4.1','course_references':['https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartBar4.json','https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json'],'adaptations':'Single-series ranking, year/indicator filters, country flags, direct labels, source validation and accessible HTML table. Historical bubble filenames retained only for link compatibility.'},
 'data':{'name':'economyBubbles'},'width':700,'height':400,
 'autosize':{'type':'none','contains':'content'},'padding':{'left':122,'right':62,'top':14,'bottom':65},
 'params':[{'name':'economyYear','value':2023},{'name':'economyMeasure','value':'gdp'},{'name':'economyCountries','value':COUNTRIES},{'name':'economyXDomain','value':[0,60000]},{'name':'economyXTitle','value':'GDP per capita (current US$)'},{'name':'economyIsGDP','value':True}],
 'transform':[{'filter':'datum.year === economyYear && datum.measure === economyMeasure && datum.eligible && indexof(economyCountries, datum.country) >= 0'}],
 'encoding':{'y':{'field':'country','type':'nominal','sort':{'field':'value','op':'max','order':'descending'},'axis':None,'scale':{'paddingInner':.42,'paddingOuter':.4}},'tooltip':[{'field':f,'type':t,'title':title} for f,t,title in [('country','nominal','Country'),('year','ordinal','Source year'),('measureLabel','nominal','Indicator'),('valueLabel','nominal','Published value'),('periodNote','nominal','Definition note')]]},
 'layer':[
  {'mark':{'type':'bar','cornerRadiusEnd':4,'height':27},'encoding':{'x':x,'color':colour}},
  {'mark':{'type':'text','align':'left','dx':8,'fontSize':12,'fontWeight':600,'color':'#263e46'},'encoding':{'x':x,'text':{'field':'valueLabel'}}},
  {'mark':{'type':'image','width':23,'height':17},'encoding':{'x':{'value':-108},'url':{'field':'flagUrl'}}},
  {'mark':{'type':'text','align':'left','fontSize':11,'fontWeight':600},'encoding':{'x':{'value':-90},'text':{'field':'country'},'color':colour}},
 ],
 'config':{'background':'#ffffff','font':'Arial','view':{'stroke':None},'axis':{'labelColor':'#61727a','titleColor':'#43535c','labelFontSize':11,'titleFontSize':11,'titleFontWeight':'normal'}}
}
(ROOT/'charts/project/brics_economy_bubbles.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
