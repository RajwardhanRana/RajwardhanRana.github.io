/* Vega-Lite presentation only. The sklearn model is fitted in Colab/Python. */
'use strict';
(async()=>{
 const $=id=>document.getElementById(id), f=v=>Number.isFinite(v)?v.toFixed(2):'—';
 try{
  const read=async url=>{const r=await fetch(url);if(!r.ok)throw Error('Could not load '+url);return r.json();};
  const [data,lineSpec,scoreSpec]=await Promise.all([read('data/project/unemployment_model.json'),read('charts/project/brics_unemployment_model.json'),read('charts/project/brics_unemployment_scores.json')]);
  if(data.audit.checked_cells!==440||data.training_rows!==46||data.test_country_years!==28)throw Error('Model audit or panel count mismatch.');
  $('model-choice').value=data.selected_model;
  const rows=[];
  for(const c of data.countries){
   const observed=data.observed.filter(r=>r.country===c).sort((a,b)=>a.year-b.year);
   observed.forEach(r=>rows.push({...r,model:'Observed',value:r.actual,kind:'observed-point',label:'Published observation'}));
   for(let i=1;i<observed.length;i++)if(observed[i].year===observed[i-1].year+1)for(const r of [observed[i-1],observed[i]])rows.push({...r,model:'Observed',value:r.actual,kind:'observed-line',segment:c+'-'+i,label:'Published observation'});
   for(const r of data.tests.filter(r=>r.country===c))rows.push({...r,value:r.prediction,kind:'test-point',label:r.phase+' · prediction made from earlier years'});
   for(const r of data.forecasts.filter(r=>r.country===c)){
    rows.push({...r,value:r.prediction,kind:'forecast-point',label:r.kind+' · full publication vintage'});
    const previous=observed.find(v=>v.year===r.year-1);
    if(previous)for(const point of [{...previous,value:previous.actual},{...r,value:r.prediction}])rows.push({...r,...point,kind:'forecast-line',segment:c+'-'+r.model,label:r.kind+' · full publication vintage'});
   }
  }
  lineSpec.datasets={modelSeries:rows};
  scoreSpec.datasets={modelScores:data.metrics.filter(r=>r.phase===$('model-phase').value).map(r=>({...r,active:r.model===data.selected_model}))};
  const codes={Brazil:'br',Egypt:'eg',Indonesia:'id',Russia:'ru','South Africa':'za',UAE:'ae'};
  const flags=Object.fromEntries(await Promise.all(data.countries.map(async c=>{const r=await fetch('assets/flags/'+codes[c]+'.svg');if(!r.ok)throw Error('Could not load flag');return[c,'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(await r.text())];})));
  lineSpec.autosize={type:'fit-x',contains:'padding',resize:true};
  scoreSpec.autosize={type:'fit-x',contains:'padding',resize:true};
  const line=(await vegaEmbed('#model-plot',lineSpec,{actions:false,renderer:'svg'})).view;
  const score=(await vegaEmbed('#model-scores',scoreSpec,{actions:false,renderer:'svg'})).view;
  line.data('modelSeries',rows);
  async function render(){
   const country=$('model-country').value,model=$('model-choice').value,phase=$('model-phase').value;
   const selected=rows.filter(r=>r.country===country&&(r.model==='Observed'||r.model===model));
   const values=selected.map(r=>r.value),lo=Math.max(0,Math.floor(Math.min(...values)-1)),hi=Math.ceil(Math.max(...values)+1);
   line.width(Math.max(280,$('model-plot').clientWidth)).signal('modelCountry',country).signal('modelName',model).signal('modelDomain',[lo,hi]);await line.runAsync();
   $('model-title-country').textContent=country;$('model-flag').src=flags[country];
   const metrics=data.metrics.filter(r=>r.phase===phase).map(r=>({...r,active:r.model===model}));
   score.data('modelScores',metrics).width(Math.max(320,$('model-scores').clientWidth));await score.runAsync();
   const metric=metrics.find(r=>r.model===model),baseline=metrics.find(r=>r.model==='Last value');
   $('model-mae').textContent=f(metric.mae)+' pp';$('model-baseline').textContent=f(baseline.mae)+' pp';
   $('model-score-caption').textContent=phase+' · same '+metric.n+' country-years for all four models · six countries pooled';
   const forecast=data.forecasts.find(r=>r.country===country&&r.model===model);
   $('model-forecast').textContent=f(forecast.prediction)+'%';$('model-forecast-label').textContent=forecast.year+' '+(forecast.year===2025?'missing-year estimate':'forecast');
   $('model-detail').textContent='Inputs: '+forecast.input_year+' unemployment '+f(forecast.lag_unemployment)+'%, inflation '+f(forecast.lag_inflation)+'%, goods balance / total trade '+f(forecast.lag_trade_balance)+'%. Fitted using published outcomes through 2025. No prediction interval.';
   $('model-selection-note').textContent='Development choice: '+data.selected_model+'. Selected using 2021–2023 only. On final tests, last-value MAE is 0.40 pp and the selected regression MAE is 0.59 pp. Inflation and trade did not improve accuracy in this sample.';
   const table=$('model-data').querySelector('tbody');table.replaceChildren();
   const tableRows=[...data.tests.filter(r=>r.country===country&&r.model===model).map(r=>({...r,status:r.phase})),{...forecast,status:forecast.kind}];
   for(const r of tableRows){const tr=document.createElement('tr');for(const value of [r.year,r.status,f(r.actual),f(r.prediction),f(r.absolute_error),r.input_year,f(r.lag_unemployment),f(r.lag_inflation),f(r.lag_trade_balance),r.train_end]){const td=document.createElement('td');td.textContent=value;tr.append(td);}table.append(tr);}
   $('model-data-caption').textContent=country+' · '+model+'. Rates in %, errors in percentage points. Blank published values are missing.';
  }
  let queue=Promise.resolve();function schedule(){queue=queue.then(render).catch(fail);}function fail(e){$('model-error').hidden=false;$('model-error').textContent=e.message;console.error(e);}
  ['model-country','model-choice','model-phase'].forEach(id=>$(id).addEventListener('change',schedule));
  let timer;window.addEventListener('resize',()=>{clearTimeout(timer);timer=setTimeout(schedule,120);});await render();
 }catch(e){$('model-error').hidden=false;$('model-error').textContent=e.message;console.error(e);}
})();
