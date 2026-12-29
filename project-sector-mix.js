                                                          
                                                                              
                                                                           
'use strict';
(async () => {
  const $ = id => document.getElementById(id);
  const countries = ['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE'];
  const codes = {Brazil:'br',China:'cn',Egypt:'eg',India:'in',Indonesia:'id',Iran:'ir',Russia:'ru','South Africa':'za',UAE:'ae'};
  const sectors = ['primary','secondary','tertiary'];
  let sex = 'Total';
  try {
    const read = async url => {const r = await fetch(url); if (!r.ok) throw new Error(`Could not load ${url}`); return r.json();};
    const [source,spec] = await Promise.all([read('data/project/labour.json'),read('charts/project/brics_sector_mix.json')]);
    const flags = Object.fromEntries(await Promise.all(countries.map(async country => {
      const r = await fetch(`assets/flags/${codes[country]}.svg`);
      if (!r.ok) throw new Error(`Could not load ${country}'s flag.`);
      return [country,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];
    })));
    const observed = source.filter(r => sectors.includes(r.indicator) && r.status === 'Observed' && Number.isFinite(r.observed_value));
    const index = new Map(observed.map(r => [`${r.country}|${r.year}|${r.sex}|${r.indicator}`,r.observed_value]));
    const compositions = [], rows = [];
    for (let year=2016; year<=2025; year++) for (const group of ['Total','Male','Female']) countries.forEach((country,alphabetical) => {
      const values = Object.fromEntries(sectors.map(s => [s,index.get(`${country}|${year}|${group}|${s}`) ?? null]));
      const complete = sectors.every(s => Number.isFinite(values[s]));
      const sourceTotal = complete ? sectors.reduce((sum,s) => sum+values[s],0) : null;
                                                                            
                                                                             
      const validTotal = complete && Math.abs(sourceTotal-100) <= 0.15000001;
      const composition = {country,year,sex:group,alphabetical,...values,complete,sourceTotal,validTotal,flagUrl:flags[country]};
      compositions.push(composition);
      sectors.forEach((s,sectorOrder) => rows.push({...composition,sector:s[0].toUpperCase()+s.slice(1),sectorOrder,value:values[s]}));
    });
    spec.datasets = {sectorRows:rows};
    let view;
    const buttons = [...document.querySelectorAll('[data-mix-sex]')];
    function selected() {
      const year=Number($('mix-year').value), sort=$('mix-sort').value;
      const selectedRows = compositions.filter(r => r.year===year && r.sex===sex).sort((a,b) => {
        if (a.validTotal !== b.validTotal) return a.validTotal ? -1 : 1;
        return sort==='alphabetical' || !a.validTotal ? a.alphabetical-b.alphabetical : b[sort]-a[sort] || a.alphabetical-b.alphabetical;
      });
      return {year,sort,rows:selectedRows,available:selectedRows.filter(r=>r.validTotal)};
    }
    function layout(s) {
      const narrow=$('mix-plot').clientWidth<600;
      const padding={left:narrow?108:120,right:12,top:20,bottom:52};
      return {narrow,padding,width:Math.max(120,$('mix-plot').clientWidth-padding.left-padding.right),height:Math.max(110,s.available.length*(narrow?52:58))};
    }
    function html(s) {
      $('mix-year-value').textContent=s.year;
      $('mix-subtitle').textContent=`${s.year} · ${sex} · Share of employed persons within the selected population (%)`;
      buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mixSex===sex)));
      const missing=s.rows.filter(r=>!r.complete).map(r=>r.country);
      const inconsistent=s.rows.filter(r=>r.complete&&!r.validTotal).map(r=>`${r.country}: published total ${r.sourceTotal.toFixed(1)}%`);
      $('mix-availability').textContent=`${s.available.length} of ${countries.length} countries with a complete composition${missing.length?' · Missing published shares: '+missing.join(', '):''}${inconsistent.length?' · Not plotted: '+inconsistent.join(', '):''}.`;
      $('mix-empty').hidden=s.available.length>0;
      $('mix-table-caption').textContent=`Published employment shares, ${sex}, ${s.year}. Original percentages before rounding adjustment.`;
      const tbody=$('mix-table').querySelector('tbody'); tbody.replaceChildren();
      for (const r of s.rows) {
        const tr=document.createElement('tr');
        const status=!r.complete?'Incomplete published shares':!r.validTotal?'Total outside rounding tolerance':'Published composition';
        const values=[r.country,...sectors.map(k=>r[k]===null?'—':r[k].toFixed(1)+'%'),r.sourceTotal===null?'—':r.sourceTotal.toFixed(1)+'%',status];
        for (const text of values) {const td=document.createElement('td');td.textContent=text;tr.append(td);}
        const flag=document.createElement('img');flag.src=flags[r.country];flag.alt='';flag.className='table-flag';tr.firstChild.prepend(flag);tbody.append(tr);
      }
    }
    function signals(s,l) {return {mixYear:s.year,mixSex:sex,mixSort:s.sort,mixNarrow:l.narrow,mixLabelMinimum:l.narrow?17:5,mixTicks:l.narrow?[0,20,40,60,80,100]:[0,10,20,30,40,50,60,70,80,90,100]};}
    async function render() {
      const s=selected(),l=layout(s); html(s);
      view.width(l.width).height(l.height).padding(l.padding);
      for (const [key,value] of Object.entries(signals(s,l))) view.signal(key,value);
      await view.runAsync();
    }
    const initial=selected(),l=layout(initial),initialSignals=signals(initial,l);
    spec.width=l.width;spec.height=l.height;spec.padding=l.padding;
    spec.params.forEach(p=>{if(Object.hasOwn(initialSignals,p.name))p.value=initialSignals[p.name];});
    $('mix-plot').replaceChildren();
    view=(await vegaEmbed('#mix-plot',spec,{renderer:'svg',actions:{export:true,source:true,compiled:false,editor:true}})).view;
    let queue=Promise.resolve();
    function fail(error) {$('mix-error').hidden=false;$('mix-error').textContent=error.message;console.error(error);}
    const schedule=()=>{queue=queue.then(render).catch(fail);};
    $('mix-year').addEventListener('input',schedule);
    $('mix-sort').addEventListener('change',schedule);
    buttons.forEach(b=>b.addEventListener('click',()=>{sex=b.dataset.mixSex;schedule();}));
    let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,100);});
    await render();
  } catch(error) {$('mix-plot').textContent='Chart unavailable.';$('mix-error').hidden=false;$('mix-error').textContent=error.message;console.error(error);}
})();
