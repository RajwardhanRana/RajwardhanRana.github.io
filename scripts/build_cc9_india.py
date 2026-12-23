"""Build CC9 interactive India electricity charts from the saved OWID snapshot."""
import csv
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'charts/cc9'
DATA = ROOT / 'data/cc9'
OUT.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)
sources = {'Coal':'coal', 'Gas':'gas', 'Oil':'oil', 'Nuclear':'nuclear', 'Hydro':'hydro', 'Wind':'wind', 'Solar':'solar', 'Other renewables':'other_renewable'}
with (ROOT / 'data/cc3/india_source.csv').open(encoding='utf-8') as f:
    annual = [r for r in csv.DictReader(f) if 2000 <= int(r['year']) <= 2025]
assert len(annual) == 26
rows = []
for r in annual:
    total = float(r['electricity_generation'])
    assert abs(sum(float(r[c+'_electricity']) for c in sources.values()) - total) < 0.1
    for source, column in sources.items():
        generation = float(r[column+'_electricity'])
        assert generation >= 0
        rows.append({'year':int(r['year']), 'source':source, 'generation_twh':generation, 'share_pct':100*generation/total})
with (DATA / 'india_electricity_long.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
# Shared styling and explicit numeric CSV parsing.
base = {'$schema':'https://vega.github.io/schema/vega-lite/v6.json','width':'container','height':330,'autosize':{'type':'fit','contains':'padding','resize':True},'config':{'font':'Arial','view':{'stroke':None},'axis':{'labelFontSize':11,'titleFontSize':12,'titleFontWeight':'normal','gridColor':'#e9edef'},'legend':{'orient':'bottom','columns':2,'labelLimit':200}},'mark':{'type':'line','point':{'filled':True,'size':24},'strokeWidth':2.4},'encoding':{'x':{'field':'year','type':'quantitative','title':None,'scale':{},'axis':{}}}}
base['data'] = {'url':'data/cc9/india_electricity_long.csv', 'format':{'type':'csv','parse':{'year':'number','generation_twh':'number','share_pct':'number'}}}
tip = [{'field':'source','type':'nominal','title':'Source'}, {'field':'year','type':'quantitative','format':'d','title':'Year'}, {'field':'generation_twh','type':'quantitative','format':'.2f','title':'Generation (TWh)'}, {'field':'share_pct','type':'quantitative','format':'.2f','title':'Share (%)'}]
base['description'] = 'India electricity generation by source, 2000 to 2025. Dropdown filters actual observations.'
base['params'] = [{'name':'sourceChoice','value':'All sources','bind':{'input':'select','name':'Energy source: ','options':['All sources']+list(sources)}}]
base['transform'] = [{'filter':"sourceChoice === 'All sources' || datum.source === sourceChoice"}]
base['encoding']['x']['scale']['domain'] = [2000,2025]
base['encoding']['x']['axis'] = {'format':'d','values':[2000,2005,2010,2015,2020,2025]}
base['encoding']['y'] = {'field':'generation_twh','type':'quantitative','title':'Electricity generation (TWh)','scale':{'zero':True}}
base['encoding']['color'] = {'field':'source','type':'nominal','title':None,'scale':{'domain':list(sources),'range':['#555555','#bc4749','#b87512','#6a4c93','#3066be','#087e8b','#dd9a15','#467a36']}}
base['encoding']['tooltip'] = tip
# Fixed scale for year comparisons. Each slider step selects eight source rows.
ranking = {'$schema':base['$schema'],'width':'container','height':330,'autosize':base['autosize'],'config':base['config'],'params':[{'name':'selectedYear','value':2025,'bind':{'input':'range','name':'Year: ','min':2000,'max':2025,'step':1}}],'title':{'text':{'expr':''},'anchor':'start','fontSize':15,'offset':15},'transform':[{'filter':'datum.year === selectedYear'}],'encoding':{'y':{'type':'nominal','title':None,'sort':{'order':'descending'},'axis':{'labelLimit':150,'ticks':False,'domain':False}}},'layer':[{'mark':{'type':'bar','color':'#087e8b','height':24}},{'mark':{'type':'text','align':'left','dx':6,'fontSize':12,'color':'#263645'},'encoding':{'text':{'type':'quantitative','format':'.1f'}}}]}
ranking['data'] = base['data']
ranking['description'] = 'India electricity generation shares. Move the year slider to change values and ranking across eight sources.'
ranking['params'][0]['bind']['min'] = 2000
ranking['title']['text']['expr'] = "'India electricity mix in ' + selectedYear"
ranking['encoding']['y']['field'] = 'source'
ranking['encoding']['y']['sort']['field'] = 'share_pct'
ranking['encoding']['x'] = {'field':'share_pct','type':'quantitative','title':'Share of electricity generation (%)','scale':{'domain':[0,100]},'axis':{'values':[0,20,40,60,80,100]}}
ranking['encoding']['tooltip'] = tip
ranking['layer'][0]['mark']['height'] = 24
ranking['layer'][1]['encoding']['text']['field'] = 'share_pct'
for name, spec in [('india_generation_dropdown',base),('india_mix_slider',ranking)]:
    (OUT / (name+'.json')).write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
provenance = {'dataset':'Our World in Data Energy, saved India snapshot','source':'https://github.com/owid/energy-data','snapshot':'../cc3/india_source.csv','snapshot_provenance':'../cc3/provenance.json','codebook':'../cc3/owid_codebook.csv','years':[2000,2025],'rows':len(rows),'definitions':{'year':'Calendar year','source':'Eight mutually exclusive generation sources. Other renewables includes bioenergy.','generation_twh':'Electricity generated, terawatt-hours','share_pct':'100 times source generation divided by total electricity generation'},'checks':'All 26 years complete. Eight component values sum to total generation within 0.1 TWh rounding tolerance in each year. No interpolation.'}
(DATA / 'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
print(f'Built two interactive India charts with {len(rows)} source-year observations.')
