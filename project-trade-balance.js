/* Vega-Lite course bar/filter adaptations. Source pairs remain local. */
'use strict';
(async()=>{
 const $=id=>document.getElementById(id);
 const countries=['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE'];
 const codes=['br','cn','eg','in','id','ir','ru','za','ae'];
 const colours=['#168447','#d52832','#202020','#ed7d16','#168e9d','#a7448c','#306fc0','#7954ad','#7b4e2c'];
 const scopes={goods:'Goods',services:'Services',combined:'Goods and commercial services'};
 const hidden=new Set();
 try{
  const read=async url=>{const r=await fetch(url);if(!r.ok)throw new Error('Could not load '+url);return r.json();};
  const [source,spec]=await Promise.all([read('data/project/trade.json'),read('charts/project/brics_trade_balance.json')]);
  const flags=Object.fromEntries(await Promise.all(countries.map(async(c,i)=>{const r=await fetch('assets/flags/'+codes[i]+'.svg');if(!r.ok)throw new Error('Flag unavailable');return[c,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];})));
  const rows=source.filter(r=>countries.includes(r.country)&&r.year>=2016&&r.year<=2025).map(r=>{
   const complete=Number.isFinite(r.imports_million_usd)&&Number.isFinite(r.exports_million_usd)&&r.imports_million_usd+r.exports_million_usd>0;
   const balanceBillion=complete?(r.exports_million_usd-r.imports_million_usd)/1000:null;
   const balanceShare=complete?100*(r.exports_million_usd-r.imports_million_usd)/(r.exports_million_usd+r.imports_million_usd):null;
   const periodNote=r.country==='India'?'Financial year: 2025 denotes FY2025–26. 2025 goods figures provisional. Commercial services exclude government goods/services n.i.e.':r.country==='Indonesia'?'Goods based on International Merchandise Trade Statistics (IMTS).':r.country==='China'&&r.scope==='combined'?'Combined trade source: State Administration of Foreign Exchange.':'National reporting definitions apply.';
   return{...r,scopeLabel:scopes[r.scope],complete,importsBillion:r.imports_million_usd===null?null:r.imports_million_usd/1000,exportsBillion:r.exports_million_usd===null?null:r.exports_million_usd/1000,balanceBillion,balanceShare,direction:balanceBillion>0?'Surplus':balanceBillion<0?'Deficit':'Balanced',flagUrl:flags[r.country],periodNote};
  });
  if(rows.length!==270||new Set(rows.map(r=>[r.country,r.year,r.scope].join('|'))).size!==270)throw new Error('Expected 270 unique trade records.');
  spec.datasets={tradeRows:rows};
  let view;
  function state(){const year=Number($('trade-year').value),scope=$('trade-scope').value,unit=$('trade-unit').value,selected=rows.filter(r=>r.year===year&&r.scope===scope);return{year,scope,unit,selected,visible:selected.filter(r=>r.complete&&!hidden.has(r.country)),selectedCountries:countries.filter(c=>!hidden.has(c))};}
  const num=v=>Number.isFinite(v)?v.toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}):'—';
  const signed=v=>Number.isFinite(v)?(v>0?'+':'')+num(v):'—';
  function html(s){
   $('trade-year-value').textContent=s.year;
   $('trade-subtitle').textContent=s.year+' · '+scopes[s.scope]+' · '+(s.unit==='relative'?'Balance as % of total trade':'Balance in US$ billion');
   $('trade-formula').textContent=s.unit==='relative'?'100 × (exports − imports) / (exports + imports). Percentage of total trade, not GDP.':'(Exports − imports) / 1,000. Source values are in US$ million, displayed here in US$ billion.';
   const missing=s.selected.filter(r=>!r.complete).map(r=>r.country);
   $('trade-availability').textContent=s.visible.length+' of '+countries.length+' countries plotted'+(missing.length?' · Missing published pair: '+missing.join(', '):'')+'.';
   $('trade-empty').hidden=s.visible.length>0;
   $('trade-legend').replaceChildren();
   countries.forEach((c,i)=>{const r=s.selected.find(r=>r.country===c),b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed',String(!hidden.has(c)));b.classList.toggle('no-data',!r.complete);b.title=r.complete?'Show or hide '+c:'Missing published import/export pair';const img=document.createElement('img');img.src=flags[c];img.alt='';img.className='legend-flag';const name=document.createElement('span');name.textContent=c+(r.complete?'':' (no data)');name.style.color=colours[i];b.append(img,name);b.addEventListener('click',()=>{hidden.has(c)?hidden.delete(c):hidden.add(c);schedule();});$('trade-legend').append(b);});
   $('trade-table-caption').textContent=s.year+' · '+scopes[s.scope]+'. Source amounts converted from US$ million to billion.';
   const tbody=$('trade-table').querySelector('tbody');tbody.replaceChildren();
   for(const r of [...s.selected].sort((a,b)=>((s.unit==='relative'?b.balanceShare:b.balanceBillion)??-Infinity)-((s.unit==='relative'?a.balanceShare:a.balanceBillion)??-Infinity))){const tr=document.createElement('tr');for(const text of[r.country,num(r.exportsBillion),num(r.importsBillion),signed(r.balanceBillion),signed(r.balanceShare)+(r.complete?'%':''),!r.complete?'Missing published pair':hidden.has(r.country)?'Hidden by country filter':r.country==='India'&&r.year===2025&&r.scope==='goods'?'Published pair, goods provisional':'Published pair']){const td=document.createElement('td');td.textContent=text;tr.append(td);}const img=document.createElement('img');img.src=flags[r.country];img.alt='';img.className='table-flag';tr.firstChild.prepend(img);tbody.append(tr);}
  }
  function layout(){const padding={left:70,right:22,top:30,bottom:82};return{width:Math.max(628,$('trade-plot').clientWidth-padding.left-padding.right),height:350,padding};}
  function signals(s){return{tradeYear:s.year,tradeScope:s.scope,tradeUnit:s.unit,tradeCountries:s.selectedCountries,tradeDomain:s.unit==='relative'?[-60,60]:[-1200,1200],tradeTicks:s.unit==='relative'?[-60,-40,-20,0,20,40,60]:[-1200,-800,-400,0,400,800,1200],tradeAxisTitle:s.unit==='relative'?'Balance / total trade (%)':'Trade balance (US$ billion)'};}
  async function render(){const s=state(),l=layout();html(s);view.width(l.width).height(l.height).padding(l.padding);for(const[k,v]of Object.entries(signals(s)))view.signal(k,v);await view.runAsync();}
  const initial=state(),l=layout(),sig=signals(initial);spec.width=l.width;spec.height=l.height;spec.padding=l.padding;spec.params.forEach(p=>{if(Object.hasOwn(sig,p.name))p.value=sig[p.name];});
  view=(await vegaEmbed('#trade-plot',spec,{renderer:'svg',actions:{export:true,source:true,compiled:false,editor:true}})).view;
  let queue=Promise.resolve();function fail(e){$('trade-error').hidden=false;$('trade-error').textContent=e.message;console.error(e);}function schedule(){queue=queue.then(render).catch(fail);}
  for(const id of ['trade-year','trade-scope','trade-unit'])$(id).addEventListener(id==='trade-year'?'input':'change',schedule);
  $('trade-reset').addEventListener('click',()=>{hidden.clear();schedule();});let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,100);});await render();
 }catch(e){$('trade-plot').textContent='Chart unavailable.';$('trade-error').hidden=false;$('trade-error').textContent=e.message;console.error(e);}
})();
