/* PP434: Vega-Lite specification + vegaEmbed, following the course workflow.
   Chart marks are defined in charts/project/brics_labour.json.
   This file connects the existing HTML controls to Vega parameter signals and
   prepares the endpoint label positions and accessible HTML data table. */
'use strict';
(async () => {
  const $=id=>document.getElementById(id);
  try {
    const read=async url=>{const r=await fetch(url);if(!r.ok) throw new Error(`Could not load ${url}`);return r.json();};
    const [source,meta,spec]=await Promise.all([read('data/project/labour.json'),read('data/project/provenance.json'),read('charts/project/brics_labour.json')]);
    const countries=meta.countries.filter(c=>c!=='Ethiopia');
    const codes={Brazil:'br',China:'cn',Egypt:'eg',India:'in',Indonesia:'id',Iran:'ir',Russia:'ru','South Africa':'za',UAE:'ae'};
    const colours={Brazil:'#168447',China:'#d52832',Egypt:'#202020',India:'#ed7d16',Indonesia:'#168e9d',Iran:'#a7448c',Russia:'#306fc0','South Africa':'#7954ad',UAE:'#7b4e2c'};
    const flags=Object.fromEntries(await Promise.all(countries.map(async country=>{
      const r=await fetch(`assets/flags/${codes[country]}.svg`);if(!r.ok) throw new Error(`Could not load ${country}'s flag.`);
      return [country,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];
    })));
    const data=source.map(r=>({...r,accessibleLabel:`${r.country}, ${r.year}, ${r.sex}, ${r.value===null?'missing':r.value+' '+r.unit}, ${r.status}`,estimation:r.status==='Regression forecast'?'OLS fitted to published 2020–2024 values':r.lower_year?`Mean of ${r.lower_year} and ${r.upper_year}`:'Published source value'}));
    spec.datasets={labour:data,endpoints:[]};
    const hidden=new Set();
    let sex='Total',view;
    const titles={participation:'Share of labour force to population 15 years and over',primary:'Share of employed persons in primary industry to total employed persons',secondary:'Share of employed persons in secondary industry to total employed persons',tertiary:'Share of employed persons in tertiary industry to total employed persons',unemployment:'Unemployment rate',employment:'Employed population'};
    const buttons=[...document.querySelectorAll('[data-sex]')];
    const shownValue=r=>(r.status==='Endpoint average'&&!$('estimates').checked)||(r.status==='Regression forecast'&&!$('forecasts').checked)?null:r.value;

    function getState() {
      const indicator=$('indicator').value;
      const viewCountries=countries.filter(c=>indicator!=='employment'||c!=='India');
      const totalOnly=['unemployment','employment'].includes(indicator);
      if(totalOnly) sex='Total';
      const selected=data.filter(r=>viewCountries.includes(r.country)&&r.indicator===indicator&&r.sex===sex&&r.year>=2016);
      const visible=selected.filter(r=>!hidden.has(r.country));
      const values=visible.map(shownValue).filter(v=>v!==null);
      const min=values.length?Math.min(...values):0,max=values.length?Math.max(...values):100;
      const lo=indicator==='employment'?0:Math.max(0,Math.floor((min-2.5)/5)*5);
      const hi=indicator==='employment'?Math.max(100,Math.ceil(max/100)*100):Math.min(100,Math.max(lo+5,Math.ceil((max+2.5)/5)*5));
      const narrow=$('plot').clientWidth<600;
      const height=narrow?345:410,padding={left:narrow?42:50,right:narrow?48:140,top:24,bottom:45};
      const width=Math.max(180,$('plot').clientWidth-padding.left-padding.right);
      const unit=indicator==='employment'?'Million persons':'Percentage (%)';
      const step=indicator==='employment'?(hi-lo)/5:5;
      const yTicks=[];for(let v=lo;v<=hi;v+=step) yTicks.push(v);
      // Label positions are display metadata only. Original plotted values do
      // not move. Vega-Lite rule marks connect them to the image labels.
      const endpoints=viewCountries.filter(c=>!hidden.has(c)).map(c=>{
        const last=visible.filter(r=>r.country===c&&shownValue(r)!==null).sort((a,b)=>b.year-a.year)[0];
        return last?{...last,plotValue:last.value,flagUrl:flags[c],position:(hi-last.value)/(hi-lo)*height}:null;
      }).filter(Boolean).sort((a,b)=>a.position-b.position);
      endpoints.forEach((r,i)=>{r.labelY=Math.max(10,r.position,i?endpoints[i-1].labelY+25:0);});
      for(let i=endpoints.length-1;i>=0;i--) endpoints[i].labelY=Math.min(endpoints[i].labelY,height-10,i<endpoints.length-1?endpoints[i+1].labelY-25:Infinity);
      endpoints.forEach(r=>{r.labelValue=hi-r.labelY/height*(hi-lo);});
      return {indicator,viewCountries,totalOnly,selected,visible,lo,hi,narrow,width,height,padding,unit,yTicks,endpoints};
    }
    function renderHtml(s) {
      buttons.forEach(b=>{b.disabled=s.totalOnly&&b.dataset.sex!=='Total';b.setAttribute('aria-pressed',String(b.dataset.sex===sex));});
      $('sex-note').textContent=s.totalOnly?'Only totals are published for this indicator in Table 3.1.':'';
      $('chart-title').textContent=titles[s.indicator];
      $('chart-subtitle').textContent=`${sex} · ${s.unit} · Y-axis ${s.lo}–${s.hi}`;
      const available=s.viewCountries.filter(c=>s.selected.some(r=>r.country===c&&shownValue(r)!==null));
      $('legend').replaceChildren();
      for(const c of s.viewCountries) {
        const b=document.createElement('button');b.type='button';b.dataset.country=c;b.setAttribute('aria-pressed',String(!hidden.has(c)));b.classList.toggle('no-data',!available.includes(c));
        b.title=available.includes(c)?`Show or hide ${c}`:`${c}: no data for this selection`;
        const line=document.createElement('span');line.className='legend-swatch';line.style.background=colours[c];line.setAttribute('aria-hidden','true');
        const flag=document.createElement('img');flag.src=flags[c];flag.alt='';flag.className='legend-flag';
        const name=document.createElement('span');name.textContent=c+(available.includes(c)?'':' (no data)');name.style.color=colours[c];name.style.fontWeight='600';
        b.append(line,flag,name);b.addEventListener('click',()=>{hidden.has(c)?hidden.delete(c):hidden.add(c);schedule();});$('legend').append(b);
      }
      const absent=s.viewCountries.filter(c=>!available.includes(c));
      const count=status=>s.visible.filter(r=>r.status===status&&shownValue(r)!==null).length;
      $('availability').textContent=`${available.filter(c=>!hidden.has(c)).length} of ${s.viewCountries.length} countries with visible data · ${count('Endpoint average')} endpoint-average cells · ${count('Regression forecast')} regression forecasts${absent.length?' · No data: '+absent.join(', '):''}`;
      $('empty-chart').hidden=s.visible.some(r=>shownValue(r)!==null);
      $('active-caveat').textContent=s.indicator==='participation'?'Definition note: China reports employed persons / national population. Russia changes from ages 15–72 to 15+ in 2017. National series are not fully harmonised.':s.indicator==='unemployment'?'Definition note: China reports urban surveyed unemployment. Russia’s age coverage changes in 2017. National series are not fully harmonised.':s.indicator==='employment'?'India is excluded from this employed population view.':'Sector shares are percentages of employed persons within the selected sex. Source classifications and survey periods differ across countries.';
      $('table-caption').textContent=`${titles[s.indicator]} · ${sex} · ${s.unit}`;
      const tbody=$('data-table').querySelector('tbody');tbody.replaceChildren();
      for(const r of s.visible) {
        const tr=document.createElement('tr'),v=shownValue(r);
        const status=v===null&&r.status!=='Missing'?`Missing (${r.status==='Endpoint average'?'average':'forecast'} hidden)`:r.status;
        for(const text of [r.country,r.year,v===null?'—':v.toLocaleString(undefined,{maximumFractionDigits:2}),status,r.status==='Observed'||r.status==='Missing'?'—':r.estimation]) {const td=document.createElement('td');td.textContent=text;tr.append(td);}
        const flag=document.createElement('img');flag.src=flags[r.country];flag.alt='';flag.className='table-flag';tr.firstChild.prepend(flag);tbody.append(tr);
      }
    }
    function parameters(s) {
      return {currentIndicator:s.indicator,currentSex:sex,includeAverages:$('estimates').checked,includeForecasts:$('forecasts').checked,
        selectedCountries:s.viewCountries.filter(c=>!hidden.has(c)),yDomain:[s.lo,s.hi],yTicks:s.yTicks,
        xTicks:s.narrow?[2016,2018,2020,2022,2025]:Array.from({length:10},(_,i)=>2016+i),unitTitle:s.unit,showCountryNames:!s.narrow};
    }
    async function render() {
      const s=getState();renderHtml(s);
      view.width(s.width).height(s.height).padding(s.padding).data('endpoints',s.endpoints);
      for(const [key,value] of Object.entries(parameters(s))) view.signal(key,value);
      await view.runAsync();
    }
    let queue=Promise.resolve();
    function schedule() {queue=queue.then(render).catch(fail);}
    function fail(error) {$('error').hidden=false;$('error').textContent=error.message;console.error(error);}
    const initial=getState();
    spec.width=initial.width;spec.height=initial.height;spec.padding=initial.padding;
    const values=parameters(initial);spec.params.forEach(p=>{if(Object.hasOwn(values,p.name))p.value=values[p.name];});
    spec.datasets.endpoints=initial.endpoints;
    $('plot').replaceChildren();
    const embedded=await vegaEmbed('#plot',spec,{renderer:'svg',actions:{export:true,source:true,compiled:false,editor:true}});
    view=embedded.view;
    await render();
    meta.caveats.forEach(text=>{const li=document.createElement('li');li.textContent=text;$('caveats').append(li);});
    $('data-counts').textContent=`${meta.status_counts.Observed} published cells, ${meta.status_counts['Endpoint average']} endpoint averages, ${meta.status_counts['Regression forecast']} regression forecasts and ${meta.status_counts.Missing} remaining missing cells in the full source dataset. Original values and fill endpoints are included in the CSV.`;
    buttons.forEach(b=>b.addEventListener('click',()=>{sex=b.dataset.sex;schedule();}));
    ['indicator','estimates','forecasts'].forEach(id=>$(id).addEventListener('change',schedule));
    $('reset').addEventListener('click',()=>{hidden.clear();schedule();});
    let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,100);});
  } catch(error) {$('plot').textContent='Chart unavailable.';$('error').hidden=false;$('error').textContent=error.message;console.error(error);}
})();
