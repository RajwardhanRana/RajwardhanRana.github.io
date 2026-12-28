/* Course horizontal bars and Week 9 parameter filters. Published values only. */
'use strict';
(async()=>{
 const $=id=>document.getElementById(id);
 const countries=['Brazil','China','Egypt','India','Indonesia','Russia','South Africa','UAE'];
 const codes=['br','cn','eg','in','id','ru','za','ae'];
 const colours=['#168447','#d52832','#202020','#ed7d16','#168e9d','#306fc0','#7954ad','#7b4e2c'];
 const measures={gdp:{label:'GDP per capita (current US$)',domain:[0,60000]},unemployment:{indicator:'unemployment',sex:'Total',label:'Unemployment rate (%)',domain:[0,40]},participation:{indicator:'participation',sex:'Total',label:'Labour force participation, total (%)',domain:[0,100]},female:{indicator:'participation',sex:'Female',label:'Female labour force participation (%)',domain:[0,100]},male:{indicator:'participation',sex:'Male',label:'Male labour force participation (%)',domain:[0,100]}};
 const hidden=new Set();
 try {
  const read=async url=>{const r=await fetch(url);if(!r.ok)throw new Error('Could not load '+url);return r.json();};
  const [economy,labour,spec]=await Promise.all([read('data/project/economy.json'),read('data/project/labour.json'),read('charts/project/brics_economy_bubbles.json')]);
  const flags=Object.fromEntries(await Promise.all(countries.map(async(c,i)=>{const r=await fetch('assets/flags/'+codes[i]+'.svg');if(!r.ok)throw new Error('Flag unavailable');return[c,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];})));
  const observed=new Map(labour.filter(r=>r.status==='Observed'&&Number.isFinite(r.observed_value)).map(r=>[[r.country,r.year,r.indicator,r.sex].join('|'),r.observed_value]));
  const source=economy.filter(r=>countries.includes(r.country)&&r.year>=2016&&r.year<=2025);
  if(source.length!==80||new Set(source.map(r=>r.country+'|'+r.year)).size!==80)throw new Error('Expected 80 unique country/year records.');
  const rows=[];
  for(const r of source)for(const[measure,m]of Object.entries(measures)){
   const incompatible=r.country==='China'&&m.indicator==='participation';
   const value=measure==='gdp'?(r.gdp_unit==='current US$'?r.gdp_per_capita:null):incompatible?null:observed.get([r.country,r.year,m.indicator,m.sex].join('|'))??null;
   const eligible=Number.isFinite(value);
   const reason=eligible?'':incompatible?'China participation definition differs':'No published '+(measure==='gdp'?'GDP per capita':'labour value');
   const periodNote=r.country==='India'?'GDP financial-year reporting. PLFS July–June ending-year labels through 2024.':r.country==='China'?'Urban surveyed unemployment. National definitions differ.':r.country==='Russia'&&r.year===2016?'Labour ages 15–72 in 2016, ages 15+ from 2017.':'National reporting definitions apply.';
   rows.push({country:r.country,year:r.year,measure,measureLabel:m.label,value,eligible,reason,periodNote,flagUrl:flags[r.country],valueLabel:eligible?(measure==='gdp'?'$'+value.toLocaleString('en-US',{maximumFractionDigits:0}):value.toFixed(1)+'%'):''});
  }
  spec.datasets={economyBubbles:rows};
  let view;
  function state(){const year=Number($('economy-year').value),measure=$('economy-measure').value,m=measures[measure],selected=rows.filter(r=>r.year===year&&r.measure===measure);return{year,measure,m,selected,visible:selected.filter(r=>r.eligible&&!hidden.has(r.country)),selectedCountries:countries.filter(c=>!hidden.has(c))};}
  function html(s){
   $('economy-year-value').textContent=s.year;
   $('economy-subtitle').textContent=s.year+' · '+s.m.label+' · Highest to lowest';
   $('economy-note').textContent=s.measure==='gdp'?'GDP uses current US dollars, not purchasing power or household income. India uses financial-year reporting.':s.measure==='unemployment'?'China uses urban surveyed unemployment. Country definitions are not fully harmonised.':'China is excluded from participation views because its source total uses a different denominator and no sex breakdown is published.';
   const missing=s.selected.filter(r=>!r.eligible).map(r=>r.country+': '+r.reason);
   $('economy-availability').textContent=s.visible.length+' of '+countries.length+' countries plotted'+(missing.length?' · Unavailable: '+missing.join(' | '):'')+'.';
   $('economy-empty').hidden=s.visible.length>0;
   $('economy-legend').replaceChildren();
   countries.forEach((c,i)=>{const r=s.selected.find(r=>r.country===c),b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed',String(!hidden.has(c)));b.classList.toggle('no-data',!r.eligible);b.title=r.eligible?'Show or hide '+c:c+': '+r.reason;const img=document.createElement('img');img.src=flags[c];img.alt='';img.className='legend-flag';const name=document.createElement('span');name.textContent=c+(r.eligible?'':' (no data)');name.style.color=colours[i];b.append(img,name);b.addEventListener('click',()=>{hidden.has(c)?hidden.delete(c):hidden.add(c);schedule();});$('economy-legend').append(b);});
   $('economy-table-caption').textContent=s.year+' · '+s.m.label+'. Published observations only.';
   const tbody=$('economy-table').querySelector('tbody');tbody.replaceChildren();
   for(const r of [...s.selected].sort((a,b)=>(b.value??-1)-(a.value??-1))){const tr=document.createElement('tr');for(const text of[r.country,r.valueLabel||'—',!r.eligible?r.reason:hidden.has(r.country)?'Hidden by country filter':'Published source value']){const td=document.createElement('td');td.textContent=text;tr.append(td);}const img=document.createElement('img');img.src=flags[r.country];img.alt='';img.className='table-flag';tr.firstChild.prepend(img);tbody.append(tr);}
  }
  function layout(){const padding={left:122,right:62,top:14,bottom:65};return{width:Math.max(130,$('economy-plot').clientWidth-padding.left-padding.right),height:400,padding};}
  function signals(s){return{economyYear:s.year,economyMeasure:s.measure,economyCountries:s.selectedCountries,economyXDomain:s.m.domain,economyXTitle:s.m.label,economyIsGDP:s.measure==='gdp'};}
  async function render(){const s=state(),l=layout();html(s);view.width(l.width).height(l.height).padding(l.padding);for(const[k,v]of Object.entries(signals(s)))view.signal(k,v);await view.runAsync();}
  const initial=state(),l=layout(),initialSignals=signals(initial);spec.width=l.width;spec.height=l.height;spec.padding=l.padding;spec.params.forEach(p=>{if(Object.hasOwn(initialSignals,p.name))p.value=initialSignals[p.name];});
  view=(await vegaEmbed('#economy-plot',spec,{renderer:'svg',actions:{export:true,source:true,compiled:false,editor:true}})).view;
  let queue=Promise.resolve();function fail(e){$('economy-error').hidden=false;$('economy-error').textContent=e.message;console.error(e);}function schedule(){queue=queue.then(render).catch(fail);}
  $('economy-year').addEventListener('input',schedule);$('economy-measure').addEventListener('change',schedule);$('economy-reset').addEventListener('click',()=>{hidden.clear();schedule();});let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,100);});await render();
 }catch(e){$('economy-plot').textContent='Chart unavailable.';$('economy-error').hidden=false;$('economy-error').textContent=e.message;console.error(e);}
})();
