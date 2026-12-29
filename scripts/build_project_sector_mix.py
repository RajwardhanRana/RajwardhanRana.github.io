pass                                                

                                                                          
                                                                          
                                                                    
   
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTRIES = ['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE']
COLOURS = ['#168447','#d52832','#202020','#ed7d16','#168e9d','#a7448c','#306fc0','#7954ad','#7b4e2c']
SECTORS = ['Primary','Secondary','Tertiary']
tooltip = [
    {'field':'country','type':'nominal','title':'Country'},
    {'field':'year','type':'ordinal','title':'Year'},
    {'field':'sex','type':'nominal','title':'Population'},
    {'field':'sector','type':'nominal','title':'Industry'},
    {'field':'value','type':'quantitative','title':'Published share (%)','format':'.1f'},
    {'field':'sourceTotal','type':'quantitative','title':'Published three-sector total (%)','format':'.1f'},
]
x = lambda field: {'field':field,'type':'quantitative','scale':{'domain':[0,100]},'axis':{'title':'Share of employed persons (%)','values':{'expr':'mixTicks'},'labelPadding':8,'titlePadding':16,'gridColor':'#e9eeec','domain':False,'tickSize':0}}
spec = {
    '$schema':'https://vega.github.io/schema/vega-lite/v6.json',
    'description':'Employment composition across primary, secondary and tertiary industry. Published observations only, complete three-sector sets, rounding tolerance 0.15 percentage points. Widths normalised to 100, source labels unchanged. Ethiopia excluded.',
    'usermeta':{'source':'BRICS Joint Statistical Publication 2026, Table 3.1, pp. 51–55','course_references':['https://github.com/RDeconomist/RDeconomist.github.io/blob/main/charts/library/chartBar4.json','https://github.com/jhellingsdata/LSE-PP434/blob/main/weeks/week09/examples/interactive/DS9_05_input_text_filter.json'],'adaptations':'Parameter year/sex/sort filters, explicit stack transform for midpoint labels, source validation, rounding-only normalisation, flags and accessible HTML table. Data supplied locally at runtime.'},
    'data':{'name':'sectorRows'},
    'width':700,'height':420,'padding':{'left':120,'right':12,'top':20,'bottom':52},
    'autosize':{'type':'none','contains':'content'},
    'params':[{'name':'mixYear','value':2024},{'name':'mixSex','value':'Total'},{'name':'mixSort','value':'tertiary'},{'name':'mixNarrow','value':False},{'name':'mixLabelMinimum','value':5},{'name':'mixTicks','value':list(range(0,101,10))}],
    'transform':[
        {'filter':'datum.year === mixYear && datum.sex === mixSex && datum.complete && datum.validTotal'},
        {'calculate':'datum.value / datum.sourceTotal * 100','as':'displayShare'},
        {'calculate':"mixSort === 'alphabetical' ? -datum.alphabetical : mixSort === 'primary' ? datum.primary : mixSort === 'secondary' ? datum.secondary : datum.tertiary",'as':'sortValue'},
        {'stack':'displayShare','groupby':['country','year','sex'],'sort':[{'field':'sectorOrder','order':'ascending'}],'as':['shareStart','shareEnd']},
        {'calculate':'(datum.shareStart + datum.shareEnd) / 2','as':'midpoint'},
        {'calculate':"format(datum.value, '.1f') + '%'",'as':'shareLabel'},
    ],
    'encoding':{'y':{'field':'country','type':'nominal','sort':{'field':'sortValue','order':'descending'},'axis':None,'scale':{'paddingInner':.4,'paddingOuter':.5}},'tooltip':tooltip},
    'layer':[
        {'mark':{'type':'bar','height':30,'stroke':'#ffffff','strokeWidth':.8},'encoding':{'x':x('shareStart'),'x2':{'field':'shareEnd'},'color':{'field':'sector','type':'nominal','scale':{'domain':SECTORS,'range':['#e0b24f','#547aa5','#187d78']},'legend':None}}},
        {'transform':[{'filter':'datum.displayShare >= mixLabelMinimum'}],'mark':{'type':'text','fontSize':11,'fontWeight':600},'encoding':{'x':x('midpoint'),'text':{'field':'shareLabel'},'color':{'condition':{'test':"datum.sector === 'Primary'",'value':'#273b40'},'value':'#ffffff'}}},
        {'transform':[{'filter':'datum.sectorOrder === 0'}],'mark':{'type':'image','width':23,'height':17},'encoding':{'x':{'value':{'expr':'mixNarrow ? -92 : -104'}},'url':{'field':'flagUrl'}}},
        {'transform':[{'filter':'datum.sectorOrder === 0'}],'mark':{'type':'text','align':'left','fontSize':11,'fontWeight':600},'encoding':{'x':{'value':{'expr':'mixNarrow ? -75 : -85'}},'text':{'field':'country'},'color':{'field':'country','type':'nominal','scale':{'domain':COUNTRIES,'range':COLOURS},'legend':None}}},
    ],
    'resolve':{'scale':{'color':'independent'}},
    'config':{'background':'#ffffff','font':'Arial','view':{'stroke':None},'axis':{'labelColor':'#61727a','titleColor':'#43535c','titleFontWeight':'normal','labelFontSize':11}},
}
(ROOT/'charts/project/brics_sector_mix.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
