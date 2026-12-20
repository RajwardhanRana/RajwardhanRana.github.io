const options = {
  renderer: 'svg',
  actions: { export: true, source: true, compiled: false, editor: true }
};

function chartUnavailable(target, error) {
  document.querySelector(target).textContent = 'Chart unavailable.';
  console.error(error);
}

document.querySelector('#inflation').replaceChildren();
document.querySelector('#gdp').replaceChildren();
document.querySelector('#unemployment').replaceChildren();
document.querySelector('#employment').replaceChildren();

vegaEmbed('#inflation', 'charts/cc1/south_asia_inflation.json', options)
  .catch(error => chartUnavailable('#inflation', error));
vegaEmbed('#gdp', 'charts/cc1/india_gdp_per_capita.json', options)
  .catch(error => chartUnavailable('#gdp', error));
vegaEmbed('#unemployment', 'charts/cc2/india_unemployment.json', options)
  .catch(error => chartUnavailable('#unemployment', error));
vegaEmbed('#employment', 'charts/cc2/india_employment.json', options)
  .catch(error => chartUnavailable('#employment', error));
