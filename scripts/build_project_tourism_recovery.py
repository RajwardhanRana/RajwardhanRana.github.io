pass                                              
                                                                           
                                                                                     
   
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
x={'field':'year','type':'quantitative','scale':{'domain':[2019,2025],'nice':False},'axis':{'title':None,'values':[2019,2021,2023,2025],'format':'d','grid':False,'domain':False,'tickSize':0,'labelPadding':8}}
y={'field':'index','type':'quantitative','scale':{'domain':[0,160],'nice':False},'axis':{'title':None,'values':[0,50,100,150],'gridColor':'#e9eeec','domain':False,'tickSize':0,'labelPadding':7}}
spec={
 '$schema':'https://vega.github.io/schema/vega-lite/v6.json',
 'description':'Within-country tourist-arrival recovery index,2019=100. Published national totals only. Separate adjacent-year segments prevent bridging missing years. National tourism definitions differ.',
 'usermeta':{'source':'BRICS Joint Statistical Publication2026, country tables15.2.1/2/5/7/8/9/10','course_references':['https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartLine2.json','https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json'],'adaptations':'Repeated mini charts through embed loop, national-total validation,2019 rebasing, missing-year segment breaks, shared scales and year/country controls. Observations injected locally.'},
 'data':{'name':'tourismRows'},'width':200,'height':145,
 'autosize':{'type':'none','contains':'content'},'padding':{'left':30,'right':15,'top':8,'bottom':30},
 'params':[{'name':'tourismYear','value':2025}],
 'transform':[{'filter':'datum.year <= tourismYear'}],
 'encoding':{'tooltip':[{'field':f,'type':t,'title':title} for f,t,title in [('country','nominal','Country'),('year','ordinal','Year'),('index','quantitative','Arrivals index (2019=100)'),('arrivals_million','quantitative','Arrivals (million visits)'),('published_total','quantitative','Published total'),('source_unit','nominal','Source unit'),('table','nominal','Source table'),('periodNote','nominal','Definition note')]]},
 'layer':[
  {'transform':[{'aggregate':[{'op':'count','as':'n'}]}],'mark':{'type':'rule','strokeDash':[4,4],'color':'#829591','strokeWidth':1},'encoding':{'x':{'value':0},'x2':{'value':{'expr':'width'}},'y':{'datum':100,'type':'quantitative','scale':y['scale'],'axis':y['axis']},'tooltip':None}},
  {'transform':[{'filter':"datum.kind === 'segment'"}],'mark':{'type':'line','strokeWidth':2.5,'color':'#168447'},'encoding':{'x':x,'y':y,'detail':{'field':'segment'},'order':{'field':'year'}}},
  {'transform':[{'filter':"datum.kind === 'point' && isValid(datum.index)"}],'mark':{'type':'point','filled':True,'size':34,'color':'#168447'},'encoding':{'x':x,'y':y}}
 ],
 'config':{'background':'#ffffff','font':'Arial','view':{'stroke':None},'axis':{'labelColor':'#667a80','labelFontSize':10}}
}
for tip in spec['encoding']['tooltip']:
 if tip['field']=='index':tip['format']='.1f'
 if tip['field']=='arrivals_million':tip['format']=',.3f'
 if tip['field']=='published_total':tip['format']=',.0f'
(ROOT/'charts/project/brics_tourism_recovery.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
