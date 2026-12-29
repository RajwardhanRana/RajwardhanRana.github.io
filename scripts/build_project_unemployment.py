pass                                                              
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
schema='https://vega.github.io/schema/vega-lite/v6.json'
x={'field':'year','type':'quantitative','scale':{'domain':[2017,2026],'nice':False},'axis':{'title':'Year','format':'d','tickMinStep':1,'values':list(range(2017,2027)),'grid':False}}
y={'field':'value','type':'quantitative','scale':{'domain':{'expr':'modelDomain'},'nice':False},'axis':{'title':'Unemployment rate (%)','format':'.1f','gridColor':'#e7eeec','domain':False}}
tip=[{'field':f,'type':t,'title':title,**({'format':'.2f'} if t=='quantitative' and f!='year' else {})} for f,t,title in [('country','nominal','Country'),('year','ordinal','Target year'),('label','nominal','Status'),('value','quantitative','Rate (%)'),('actual','quantitative','Published rate (%)'),('absolute_error','quantitative','Absolute error (pp)'),('input_year','ordinal','Input year'),('lag_inflation','quantitative','Previous inflation (%)'),('lag_trade_balance','quantitative','Previous goods balance / total trade (%)'),('train_end','ordinal','Training outcomes through')]]
def layer(kind,mark):return {'transform':[{'filter':f"datum.kind === '{kind}'"}],'mark':mark,'encoding':{'x':x,'y':y,**({'detail':{'field':'segment'}} if 'line' in kind else {}),'tooltip':tip}}
spec={'$schema':schema,'description':'Published unemployment and genuinely held-out historical predictions. Future model estimates are separate. Model training and forecasts use published input values only.',
 'usermeta':{'source':'BRICS Joint Statistical Publication2026, Tables3.1,5.1,14.1','course_reference':'https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week10/notebooks/DS10_1_Supervised_LinReg1.ipynb','extensions':'Country effects, chronological nested validation, Ridge and lagged predictors are project adaptations. No extracted observations in this specification.'},
 'autosize':{'type':'fit-x','contains':'padding','resize':True},'data':{'name':'modelSeries'},'width':720,'height':310,'padding':{'left':62,'right':22,'top':16,'bottom':40},
 'params':[{'name':'modelCountry','value':'Brazil'},{'name':'modelName','value':'Lag regression'},{'name':'modelDomain','value':[0,18]}],
 'transform':[{'filter':"datum.country === modelCountry && (datum.model === modelName || datum.model === 'Observed')"}],
 'layer':[
 layer('observed-line',{'type':'line','color':'#243f4a','strokeWidth':2.5}),
 layer('forecast-line',{'type':'line','color':'#16847a','strokeWidth':2,'strokeDash':[6,4]}),
 layer('observed-point',{'type':'point','filled':True,'color':'#243f4a','size':42}),
 layer('test-point',{'type':'point','filled':False,'strokeWidth':2.2,'color':'#d18425','size':90}),
 layer('forecast-point',{'type':'point','shape':'triangle-up','filled':True,'color':'#16847a','size':150})],
 'config':{'view':{'stroke':None},'font':'Arial','axis':{'labelFontSize':11,'titleFontSize':12,'titleFontWeight':'normal','labelColor':'#4b626b','titleColor':'#4b626b'}}}
(root/'charts/project/brics_unemployment_model.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
scores={'$schema':schema,'autosize':{'type':'fit-x','contains':'padding','resize':True},'data':{'name':'modelScores'},'width':530,'height':140,'padding':{'left':145,'right':75,'top':10,'bottom':40},
 'layer':[{'mark':{'type':'bar','height':20,'cornerRadiusEnd':3},'encoding':{'y':{'field':'model','type':'nominal','sort':{'field':'mae','order':'ascending'},'axis':{'title':None,'domain':False,'ticks':False,'labelLimit':160}},'x':{'field':'mae','type':'quantitative','scale':{'zero':True},'axis':{'title':'Mean absolute error (percentage points)','gridColor':'#e7eeec','domain':False}},'color':{'condition':{'test':'datum.active','value':'#16847a'},'value':'#c4d0ce'},'tooltip':[{'field':'model','title':'Model'},{'field':'mae','type':'quantitative','format':'.3f','title':'MAE (pp)'},{'field':'n','title':'Test country-years'}]}},
 {'mark':{'type':'text','align':'left','dx':7,'fontSize':12,'color':'#243f4a'},'encoding':{'y':{'field':'model','type':'nominal','sort':{'field':'mae','order':'ascending'}},'x':{'field':'mae','type':'quantitative'},'text':{'field':'mae','type':'quantitative','format':'.2f'}}}],
 'config':{'view':{'stroke':None},'font':'Arial','axis':{'labelFontSize':11,'titleFontSize':12,'titleFontWeight':'normal'}}}
for item in scores['layer']:
    item['encoding']['y']['sort']=['Last value','Lag regression','Multiple regression','Ridge regression']
scores['layer'][0]['encoding']['x']['stack']=None
(root/'charts/project/brics_unemployment_scores.json').write_text(json.dumps(scores,indent=2)+'\n',encoding='utf-8')
