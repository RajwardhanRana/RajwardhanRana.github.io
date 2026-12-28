"""Vega-Lite diverging columns, adapted from course bar and Week9 filters."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COUNTRIES=['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE']
COLOURS=['#168447','#d52832','#202020','#ed7d16','#168e9d','#a7448c','#306fc0','#7954ad','#7b4e2c']
x={'field':'country','type':'nominal','sort':{'field':'displayValue','op':'max','order':'descending'},'axis':None,'scale':{'paddingInner':.4,'paddingOuter':.4}}
axis={'title':{'expr':'tradeAxisTitle'},'values':{'expr':'tradeTicks'},'labelExpr':"format(datum.value, '.0f') + (tradeUnit === 'relative' ? '%' : '')",'gridColor':'#e9eeec','domain':False,'tickSize':0,'labelPadding':9,'titlePadding':18}
y={'field':'displayValue','type':'quantitative','scale':{'domain':{'expr':'tradeDomain'},'nice':False},'axis':axis}
colour={'field':'direction','type':'nominal','scale':{'domain':['Surplus','Deficit','Balanced'],'range':['#187d78','#d26449','#667b85']},'legend':None}
spec={
 '$schema':'https://vega.github.io/schema/vega-lite/v6.json',
 'description':'Trade balance, exports minus imports, derived from published pairs only. Compare nominal US$ billions or balance as percentage of exports plus imports. This is not the current-account balance.',
 'usermeta':{'source':'BRICS Joint Statistical Publication2026, Table14.1, printed287–289 and293','course_references':['https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartBar4.json','https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json'],'adaptations':'Vertical diverging columns, zero reference line, derived balance and relative denominator, source-pair validation, flags, year/category/unit controls. No new charting library. Observations supplied locally at runtime.'},
 'data':{'name':'tradeRows'},'width':720,'height':350,'autosize':{'type':'none','contains':'content'},'padding':{'left':70,'right':22,'top':30,'bottom':82},
 'params':[{'name':'tradeYear','value':2023},{'name':'tradeScope','value':'goods'},{'name':'tradeUnit','value':'relative'},{'name':'tradeCountries','value':COUNTRIES},{'name':'tradeDomain','value':[-60,60]},{'name':'tradeTicks','value':[-60,-40,-20,0,20,40,60]},{'name':'tradeAxisTitle','value':'Balance / total trade (%)'}],
 'transform':[{'filter':'datum.year === tradeYear && datum.scope === tradeScope && datum.complete && indexof(tradeCountries, datum.country) >= 0'},{'calculate':"tradeUnit === 'relative' ? datum.balanceShare : datum.balanceBillion",'as':'displayValue'},{'calculate':"format(datum.displayValue, '+,.1f') + (tradeUnit === 'relative' ? '%' : '')",'as':'displayLabel'}],
 'encoding':{'tooltip':[{'field':f,'type':t,'title':title} for f,t,title in [('country','nominal','Country'),('year','ordinal','Source year'),('scopeLabel','nominal','Trade coverage'),('exportsBillion','quantitative','Exports (US$ billion)'),('importsBillion','quantitative','Imports (US$ billion)'),('balanceBillion','quantitative','Balance (US$ billion)'),('balanceShare','quantitative','Balance / total trade (%)'),('periodNote','nominal','Definition note')]]},
 'layer':[
  {'mark':{'type':'bar','cornerRadius':3},'encoding':{'x':x,'y':y,'y2':{'datum':0},'color':colour}},
  {'transform':[{'aggregate':[{'op':'count','as':'n'}]}],'mark':{'type':'rule','color':'#50666d','strokeWidth':1.2},'encoding':{'x':{'value':0},'x2':{'value':{'expr':'width'}},'y':{'datum':0,'type':'quantitative','scale':y['scale'],'axis':axis},'tooltip':None}},
  {'transform':[{'filter':'datum.displayValue >= 0'}],'mark':{'type':'text','dy':-11,'fontSize':11,'fontWeight':600,'color':'#25635f'},'encoding':{'x':x,'y':y,'text':{'field':'displayLabel'}}},
  {'transform':[{'filter':'datum.displayValue < 0'}],'mark':{'type':'text','dy':14,'fontSize':11,'fontWeight':600,'color':'#a14933'},'encoding':{'x':x,'y':y,'text':{'field':'displayLabel'}}},
  {'mark':{'type':'image','width':25,'height':18},'encoding':{'x':x,'y':{'value':{'expr':'height + 23'}},'url':{'field':'flagUrl'}}},
  {'mark':{'type':'text','fontSize':10,'fontWeight':600},'encoding':{'x':x,'y':{'value':{'expr':'height + 47'}},'text':{'field':'country'},'color':{'field':'country','type':'nominal','scale':{'domain':COUNTRIES,'range':COLOURS},'legend':None}}},
 ],
 'resolve':{'scale':{'color':'independent'}},
 'config':{'background':'#ffffff','font':'Arial','view':{'stroke':None},'axis':{'labelColor':'#61727a','titleColor':'#43535c','labelFontSize':11,'titleFontSize':11,'titleFontWeight':'normal'}}
}
for t in spec['encoding']['tooltip']:
 if t['type']=='quantitative':t['format']=',.1f'
(ROOT/'charts/project/brics_trade_balance.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
