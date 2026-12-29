                                                                     
                                                       
'use strict';
(async()=>{
 const $=id=>document.getElementById(id);
 const countries=['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE'];
 const codes=['br','cn','eg','in','id','ir','ru','za','ae'];
 const colours=['#168447','#d52832','#202020','#ed7d16','#168e9d','#a7448c','#306fc0','#7954ad','#7b4e2c'];
 const views=new Map(),cards=new Map();
 const format=v=>Number.isFinite(v)?v.toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}):'—';
 try{
  const read=async url=>{const r=await fetch(url);if(!r.ok)throw new Error('Could not load '+url);return r.json();};
  const [source,template]=await Promise.all([read('data/project/tourism.json'),read('charts/project/brics_tourism_recovery.json')]);
  const flags=Object.fromEntries(await Promise.all(countries.map(async(c,i)=>{const r=await fetch('assets/flags/'+codes[i]+'.svg');if(!r.ok)throw new Error('Could not load country flag');return[c,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];})));
  if(source.length!==90||new Set(source.map(r=>r.country+'|'+r.year)).size!==90)throw new Error('Expected90 unique country/year tourism records.');
  const base=new Map(countries.map(c=>[c,source.find(r=>r.country===c&&r.year===2019)]));
  const notes={Brazil:'Published revised country-table totals. National coverage differs, including international tourists resident abroad in the summary definition.',China:'Published total includes foreign tourist arrivals. Totals2020–2022 not reported.',India:'Uses Table15.2.5 consistently. Its2021 total differs by30 from Table15.3.5.',Iran:'Published incoming-tourist totals stop2024.',Russia:'Official tourist-visit methodology adopted2019. Visits are not unique people.','South Africa':'Published person-visit totals, not unique people.',UAE:'Published thousand-arrival totals stop2021.'};
  const points=source.filter(r=>r.year>=2019).map(r=>({...r,index:Number.isFinite(r.published_total)&&base.get(r.country)?.published_total>0?100*r.published_total/base.get(r.country).published_total:null,kind:'point',periodNote:notes[r.country]||r.missing_reason}));
  const datasets=new Map();
  for(const c of countries){
   if(!(base.get(c)?.published_total>0))continue;
   const rows=points.filter(r=>r.country===c),segments=[];
   for(let i=1;i<rows.length;i++)if(rows[i].year===rows[i-1].year+1&&Number.isFinite(rows[i].index)&&Number.isFinite(rows[i-1].index)){const segment=c+'-'+rows[i].year;segments.push({...rows[i-1],kind:'segment',segment},{...rows[i],kind:'segment',segment});}
   datasets.set(c,[...rows,...segments]);
  }
  const grid=$('tourism-grid');grid.replaceChildren();
  for(const c of countries){
   if(!datasets.has(c))continue;
   const i=countries.indexOf(c),card=document.createElement('article');card.className='tourism-mini';card.setAttribute('aria-label',c+' tourism recovery');
   const heading=document.createElement('h3');heading.className='tourism-mini-title';const flag=document.createElement('img');flag.src=flags[c];flag.alt='';flag.className='legend-flag';heading.append(flag,document.createTextNode(c));heading.style.color=colours[i];
   const stat=document.createElement('p');stat.className='tourism-mini-stat';
   const status=document.createElement('p');status.className='tourism-mini-status';
   const plot=document.createElement('div');plot.className='tourism-mini-plot';
   card.append(heading,stat,status,plot);grid.append(card);cards.set(c,{card,plot,stat,status});
   const spec=structuredClone(template);spec.datasets={tourismRows:datasets.get(c)};spec.width=Math.max(145,plot.clientWidth-45);
   spec.layer[1].mark.color=colours[i];spec.layer[2].mark.color=colours[i];
   const embedded=await vegaEmbed(plot,spec,{renderer:'svg',actions:false});views.set(c,embedded.view);
  }
  function state(){const year=Number($('tourism-year').value),country=$('tourism-country').value,selected=countries.filter(c=>country==='all'||c===country);return{year,country,selected};}
  async function render(){
   const s=state();grid.classList.toggle('is-focused',s.country!=='all');$('tourism-year-value').textContent=s.year;$('tourism-subtitle').textContent='2019–'+s.year+' · Each country’s 2019 arrivals = 100';
   for(const[c,{card,plot,stat,status}]of cards){
    const visible=s.selected.includes(c);card.hidden=!visible;
    if(!visible)continue;
    const current=points.find(r=>r.country===c&&r.year===s.year);
    const last=points.filter(r=>r.country===c&&r.year<=s.year&&Number.isFinite(r.index)).at(-1);
    stat.textContent=Number.isFinite(current?.index)?format(current.index):'Not reported';
    status.textContent=Number.isFinite(current?.index)?s.year+' · index (2019=100)':'Last published: '+last.year+' · index '+format(last.index);
    const view=views.get(c);view.width(Math.max(145,plot.clientWidth-45)).height(s.country==='all'?145:230).signal('tourismYear',s.year);await view.runAsync();
   }
   const histories=s.selected.filter(c=>cards.has(c)),reported=s.selected.filter(c=>Number.isFinite(points.find(r=>r.country===c&&r.year===s.year)?.index));
   $('tourism-empty').hidden=histories.length>0;
   $('tourism-availability').textContent=histories.length+' country histories · '+reported.length+' published totals for '+s.year+'.'+(s.country==='all'?' Egypt and Indonesia have no published national total in the selected tables.':'');
   $('tourism-table-caption').textContent=s.year+' compared with 2019. Arrivals are million visits, indices use 2019=100. Missing stays blank.';
   const tbody=$('tourism-table').querySelector('tbody');tbody.replaceChildren();
   for(const c of s.selected){
    const b=base.get(c),r=points.find(r=>r.country===c&&r.year===s.year),tr=document.createElement('tr');
    const vals=[c,Number.isFinite(b?.arrivals_million)?b.arrivals_million.toFixed(3):'—',Number.isFinite(r?.arrivals_million)?r.arrivals_million.toFixed(3):'—',format(r?.index),r?.index!==null&&Number.isFinite(r?.index)?'Published totals, derived index':r?.missing_reason||'No published total'];
    for(const text of vals){const td=document.createElement('td');td.textContent=text;tr.append(td);}const img=document.createElement('img');img.src=flags[c];img.alt='';img.className='table-flag';tr.firstChild.prepend(img);tbody.append(tr);
   }
  }
  let queue=Promise.resolve();function fail(e){$('tourism-error').hidden=false;$('tourism-error').textContent=e.message;console.error(e);}function schedule(){queue=queue.then(render).catch(fail);}
  $('tourism-year').addEventListener('input',schedule);$('tourism-country').addEventListener('change',schedule);
  let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,120);});await render();
 }catch(e){$('tourism-error').hidden=false;$('tourism-error').textContent=e.message;console.error(e);}
})();
