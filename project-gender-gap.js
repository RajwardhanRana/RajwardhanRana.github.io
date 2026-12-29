                                                                  
                                                                          
                                                                             
'use strict';
(async () => {
  const $ = id => document.getElementById(id);
  const countries = ['Brazil', 'China', 'Egypt', 'India', 'Indonesia', 'Iran', 'Russia', 'South Africa', 'UAE'];
  const codes = {Brazil:'br',China:'cn',Egypt:'eg',India:'in',Indonesia:'id',Iran:'ir',Russia:'ru','South Africa':'za',UAE:'ae'};
  try {
    const read = async url => { const r = await fetch(url); if (!r.ok) throw new Error(`Could not load ${url}`); return r.json(); };
    const [source, spec] = await Promise.all([read('data/project/labour.json'), read('charts/project/brics_gender_gap.json')]);
    const flags = Object.fromEntries(await Promise.all(countries.map(async c => {
      const r = await fetch(`assets/flags/${codes[c]}.svg`);
      if (!r.ok) throw new Error(`Could not load ${c}'s flag.`);
      return [c, 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(await r.text())];
    })));
    const published = source.filter(r => r.indicator === 'participation' && r.status === 'Observed' && Number.isFinite(r.observed_value));
    const index = new Map(published.map(r => [`${r.country}|${r.year}|${r.sex}`, r.observed_value]));
    const pairs = [];
    for (let year = 2016; year <= 2025; year++) {
      countries.forEach((country, alphabetical) => {
        pairs.push({country, year, alphabetical, female: index.get(`${country}|${year}|Female`) ?? null,
          male: index.get(`${country}|${year}|Male`) ?? null, flagUrl: flags[country], status: 'Published observations'});
      });
    }
    spec.datasets = {genderPairs: pairs};
    let view;
    const valid = r => Number.isFinite(r.male) && Number.isFinite(r.female);
    function selected() {
      const year = Number($('gap-year').value), sort = $('gap-sort').value;
      const rows = pairs.filter(r => r.year === year).map(r => ({...r, gap: valid(r) ? r.male - r.female : null}));
      rows.sort((a,b) => {
        if (valid(a) !== valid(b)) return valid(a) ? -1 : 1;
        if (!valid(a) || sort === 'alphabetical') return a.alphabetical - b.alphabetical;
        return (sort === 'femaleDesc' ? b.female - a.female : sort === 'gapAsc' ? a.gap - b.gap : b.gap - a.gap) || a.alphabetical - b.alphabetical;
      });
      return {year, sort, rows, available: rows.filter(valid)};
    }
    function layout(s) {
      const narrow = $('gap-plot').clientWidth < 600;
      const padding = {left: narrow ? 108 : 120, right: narrow ? 55 : 68, top: 24, bottom: 52};
      return {width: Math.max(120, $('gap-plot').clientWidth - padding.left - padding.right), height: Math.max(110, s.available.length * (narrow ? 51 : 59)), padding, narrow};
    }
    function html(s) {
      $('gap-year-value').textContent = s.year;
      $('gap-subtitle').textContent = `${s.year} · Published male and female participation rates · Gap in percentage points`;
      const missing = s.rows.filter(r => !valid(r)).map(r => r.country);
      $('gap-availability').textContent = `${s.available.length} of ${countries.length} countries with both published rates${missing.length ? ' · Unavailable: ' + missing.join(', ') : ''}.`;
      $('gap-empty').hidden = s.available.length > 0;
      $('gap-table-caption').textContent = `Labour force participation and gender gap, ${s.year}. Published observations only.`;
      const tbody = $('gap-table').querySelector('tbody'); tbody.replaceChildren();
      for (const r of s.rows) {
        const tr = document.createElement('tr');
        for (const text of [r.country, r.female === null ? '—' : r.female.toFixed(1) + '%', r.male === null ? '—' : r.male.toFixed(1) + '%', r.gap === null ? '—' : r.gap.toFixed(1) + ' pp', valid(r) ? 'Published pair' : 'Published pair unavailable']) {
          const td = document.createElement('td'); td.textContent = text; tr.append(td);
        }
        const flag = document.createElement('img'); flag.src = flags[r.country]; flag.alt = ''; flag.className = 'table-flag'; tr.firstChild.prepend(flag); tbody.append(tr);
      }
    }
    async function render() {
      const s = selected(), l = layout(s); html(s);
      view.width(l.width).height(l.height).padding(l.padding).signal('gapYear', s.year).signal('sortMode', s.sort).signal('showRates', !l.narrow).signal('gapTicks', l.narrow ? [0,20,40,60,80,100] : [0,10,20,30,40,50,60,70,80,90,100]);
      await view.runAsync();
    }
    const initial = selected(), l = layout(initial);
    spec.width = l.width; spec.height = l.height; spec.padding = l.padding;
    spec.params.find(p => p.name === 'showRates').value = !l.narrow;
    spec.params.find(p => p.name === 'gapTicks').value = l.narrow ? [0,20,40,60,80,100] : [0,10,20,30,40,50,60,70,80,90,100];
    $('gap-plot').replaceChildren();
    view = (await vegaEmbed('#gap-plot', spec, {renderer: 'svg', actions: {export: true, source: true, compiled: false, editor: true}})).view;
                                                                               
    window.bricsGenderGapView = view;
    let queue = Promise.resolve();
    const schedule = () => { queue = queue.then(render).catch(fail); };
    function fail(error) { $('gap-error').hidden = false; $('gap-error').textContent = error.message; console.error(error); }
    $('gap-year').addEventListener('input', schedule);
    $('gap-sort').addEventListener('change', schedule);
    let timer; window.addEventListener('resize', () => { clearTimeout(timer); timer = setTimeout(schedule, 100); });
    await render();
  } catch (error) {
    $('gap-plot').textContent = 'Chart unavailable.';
    $('gap-error').hidden = false; $('gap-error').textContent = error.message; console.error(error);
  }
})();
