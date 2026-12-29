                                                                           
                                                                        
                                                                         
'use strict';
(async () => {
  const $=id=>document.getElementById(id);
  const countries=['Brazil','China','Egypt','India','Indonesia','Iran','Russia','South Africa','UAE'];
  const codes={Brazil:'br',China:'cn',Egypt:'eg',India:'in',Indonesia:'id',Iran:'ir',Russia:'ru','South Africa':'za',UAE:'ae'};
  const colours={Brazil:'#168447',China:'#d52832',Egypt:'#202020',India:'#ed7d16',Indonesia:'#168e9d',Iran:'#a7448c',Russia:'#306fc0','South Africa':'#7954ad',UAE:'#7b4e2c'};
  let mode='annual',view;
  const hidden=new Set();
  try {
    const read=async url=>{const r=await fetch(url);if(!r.ok)throw new Error(`Could not load ${url}`);return r.json();};
    const [source,spec]=await Promise.all([read('data/project/inflation.json'),read('charts/project/brics_inflation.json')]);
    const flags=Object.fromEntries(await Promise.all(countries.map(async country=>{
      const r=await fetch(`assets/flags/${codes[country]}.svg`);if(!r.ok)throw new Error(`Could not load ${country}'s flag.`);
      return [country,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];
    })));
    const published=source.filter(r=>countries.includes(r.country)&&r.year>=2016&&r.year<=2025);
    if(published.length!==90)throw new Error('Expected one source cell per country and year.');
    const indexed=new Map(published.map(r=>[`${r.country}|${r.year}`,r]));
    if(indexed.size!==90)throw new Error('Duplicate country/year in the CPI source.');
    const buttons=[...document.querySelectorAll('[data-price-mode]')];
                                                                            
                                                                          
    function data(baseYear) {
      const result=[];
      for(const country of countries) {
        const base=indexed.get(`${country}|${baseYear}`);
        const hasBase=Number.isFinite(base?.rate);
        let level=hasBase?100:null;
        for(let year=2016;year<=2025;year++) {
          const row=indexed.get(`${country}|${year}`);
          let priceIndex=null,indexStatus;
          if(year<baseYear)indexStatus='Before selected base year';
          else if(!hasBase)indexStatus='No published rate for selected base year';
          else if(year===baseYear){priceIndex=100;indexStatus='Selected base year = 100';}
          else if(!Number.isFinite(row.rate)){level=null;indexStatus='Missing annual rate: index chain stops';}
          else if(level===null)indexStatus='Earlier missing annual rate: index unavailable';
          else {level*=1+row.rate/100;priceIndex=level;indexStatus='Calculated from consecutive published rates';}
          result.push({...row,baseYear,priceIndex,indexStatus,flagUrl:flags[country]});
        }
      }
      return result;
    }
    function state() {
      const annual=mode==='annual';
      const viewCountries=countries.filter(c=>annual||c!=='Iran');
      const baseYear=Number($('price-base').value),rows=data(baseYear).filter(r=>viewCountries.includes(r.country));
      const visible=rows.filter(r=>!hidden.has(r.country));
      const values=rows.map(r=>r.priceIndex).filter(Number.isFinite);
      const lo=Math.min(100,Math.floor(Math.min(...values)/10)*10);
      const hi=Math.max(110,Math.ceil(Math.max(...values)/10)*10);
      return {baseYear,rows,visible,annual,viewCountries,selectedCountries:viewCountries.filter(c=>!hidden.has(c)),domain:annual?[-5,0,5,15,30,46]:[lo,hi],range:annual?['#2166ac','#f7f8f6','#fee6b4','#f7b267','#df7143','#973923']:['#eff5f3','#126c70'],whiteAbove:annual?38:lo+(hi-lo)*.80};
    }
    function html(s) {
      buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.priceMode===mode)));
      $('price-base').disabled=s.annual;
      $('price-subtitle').textContent=s.annual?'2016–2025 · Consumer prices · Change from the preceding year (%)':`2016–2025 · Derived cumulative price index · ${s.baseYear} = 100`;
      $('price-guide').textContent=s.annual?'Blue cells show falling prices. Warmer cells show rising prices. Grey cells show missing figures.':'Each country starts at 100 in the selected base year. An index of 150 means a 50% cumulative increase from that base. Grey cells are unavailable or before the base year.';
      const unavailable=s.selectedCountries.filter(c=>!s.visible.some(r=>r.country===c&&Number.isFinite(s.annual?r.rate:r.priceIndex)));
      const count=s.visible.filter(r=>Number.isFinite(s.annual?r.rate:r.priceIndex)).length;
      $('price-availability').textContent=`${s.selectedCountries.length} countries selected · ${count} ${s.annual?'published rate':'index'} cells${unavailable.length?' · No values for this view: '+unavailable.join(', '):''}.`;
      $('price-empty').hidden=s.selectedCountries.length!==0;
      $('price-legend').replaceChildren();
      for(const country of s.viewCountries) {
        const b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed',String(!hidden.has(country)));b.title=`Show or hide ${country}`;
        const img=document.createElement('img');img.src=flags[country];img.alt='';img.className='legend-flag';
        const name=document.createElement('span');name.textContent=country;name.style.color=colours[country];
        b.append(img,name);b.addEventListener('click',()=>{hidden.has(country)?hidden.delete(country):hidden.add(country);schedule();});$('price-legend').append(b);
      }
      $('price-table-caption').textContent=s.annual?'Published annual consumer-price changes (%), 2016–2025.':`Derived cumulative price index, ${s.baseYear} = 100. One decimal displayed.`;
      const head=$('price-table').querySelector('thead'),body=$('price-table').querySelector('tbody');head.replaceChildren();body.replaceChildren();
      const header=document.createElement('tr');
      for(const text of ['Country',...Array.from({length:10},(_,i)=>2016+i)]){const th=document.createElement('th');th.scope='col';th.textContent=text;header.append(th);}head.append(header);
      for(const country of s.selectedCountries) {
        const tr=document.createElement('tr'),th=document.createElement('th');th.scope='row';th.textContent=country;tr.append(th);
        for(const r of s.visible.filter(r=>r.country===country)) {const td=document.createElement('td'),v=s.annual?r.rate:r.priceIndex;td.textContent=Number.isFinite(v)?v.toFixed(1)+(s.annual?'%':''):'—';td.title=s.annual?(Number.isFinite(r.rate)?'Published annual rate':'No published annual rate'):r.indexStatus;tr.append(td);}body.append(tr);
      }
    }
    function layout(s) {
                                                                              
                                                                             
      const outer=Math.max(720,$('price-scroll').clientWidth);
      return {width:outer-134,height:Math.max(100,s.selectedCountries.length*49),padding:{left:120,right:14,top:12,bottom:110}};
    }
    function signals(s) {return {priceMode:mode,priceCountries:s.selectedCountries,priceDomain:s.domain,priceLegend:s.annual?'Annual CPI change (%)':`Derived price index (${s.baseYear} = 100)`,priceWhiteAbove:s.whiteAbove};}
    let embeddedMode;
    async function embed(s,l) {
      const configuration=structuredClone(spec),initialSignals=signals(s);
      configuration.datasets={inflationCells:s.rows};configuration.width=l.width;configuration.height=l.height;configuration.padding=l.padding;
      configuration.layer[1].encoding.color.scale.range=s.range;
      configuration.params.forEach(p=>{if(Object.hasOwn(initialSignals,p.name))p.value=initialSignals[p.name];});
      if(view)view.finalize();
      $('price-plot').replaceChildren();
      view=(await vegaEmbed('#price-plot',configuration,{renderer:'svg',actions:{export:true,source:true,compiled:false,editor:true}})).view;
      embeddedMode=mode;
    }
    async function render() {
      const s=state(),l=layout(s);html(s);
                                                                          
                                                                         
                                                                          
      if(embeddedMode!==mode){await embed(s,l);return;}
      view.width(l.width).height(l.height).padding(l.padding).data('inflationCells',s.rows);
      for(const [key,value] of Object.entries(signals(s)))view.signal(key,value);
      await view.runAsync();
    }
    const initial=state(),l=layout(initial);
    await embed(initial,l);
    let queue=Promise.resolve();
    function fail(error){$('price-error').hidden=false;$('price-error').textContent=error.message;console.error(error);}
    function schedule(){queue=queue.then(render).catch(fail);}
    buttons.forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.priceMode;schedule();}));
    $('price-base').addEventListener('change',schedule);
    $('price-reset').addEventListener('click',()=>{hidden.clear();schedule();});
    let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,100);});
    await render();
  } catch(error){$('price-plot').textContent='Chart unavailable.';$('price-error').hidden=false;$('price-error').textContent=error.message;console.error(error);}
})();
