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
document.querySelector('#renewables').replaceChildren();
document.querySelector('#coal-share').replaceChildren();

vegaEmbed('#inflation', 'charts/cc1/south_asia_inflation.json', options)
  .catch(error => chartUnavailable('#inflation', error));
vegaEmbed('#gdp', 'charts/cc1/india_gdp_per_capita.json', options)
  .catch(error => chartUnavailable('#gdp', error));
vegaEmbed('#unemployment', 'charts/cc2/india_unemployment.json', options)
  .catch(error => chartUnavailable('#unemployment', error));
vegaEmbed('#employment', 'charts/cc2/india_employment.json', options)
  .catch(error => chartUnavailable('#employment', error));
vegaEmbed('#renewables', 'charts/cc3/india_solar_wind.json', options)
  .catch(error => chartUnavailable('#renewables', error));
vegaEmbed('#coal-share', 'charts/cc3/india_coal_share.json', options)
  .catch(error => chartUnavailable('#coal-share', error));

document.querySelector('#treasury-replication').replaceChildren();
document.querySelector('#treasury-improved').replaceChildren();
vegaEmbed('#treasury-replication', 'charts/cc4/treasury_replication.json', options)
  .catch(error => chartUnavailable('#treasury-replication', error));
vegaEmbed('#treasury-improved', 'charts/cc4/uk_cpi_improved.json', options)
  .catch(error => chartUnavailable('#treasury-improved', error));

document.querySelector('#electricity-api').replaceChildren();
vegaEmbed('#electricity-api', 'charts/cc5/india_electricity_api.json', options)
  .catch(error => chartUnavailable('#electricity-api', error));

document.querySelector('#household-scraper').replaceChildren();
vegaEmbed('#household-scraper', 'charts/cc5/household_electricity_scraped.json', options)
  .catch(error => chartUnavailable('#household-scraper', error));

document.querySelector('#wales-stations').replaceChildren();
document.querySelector('#wales-density').replaceChildren();
vegaEmbed('#wales-stations', 'charts/cc7/wales_railway_coordinates.json', options)
  .catch(error => chartUnavailable('#wales-stations', error));
vegaEmbed('#wales-density', 'charts/cc7/wales_population_choropleth.json', options)
  .catch(error => chartUnavailable('#wales-density', error));

document.querySelector('#cappuccino-range').replaceChildren();
document.querySelector('#cappuccino-matched').replaceChildren();
vegaEmbed('#cappuccino-range', 'charts/cc8/cappuccino_annual_range.json', options)
  .catch(error => chartUnavailable('#cappuccino-range', error));
vegaEmbed('#cappuccino-matched', 'charts/cc8/cappuccino_matched_changes.json', options)
  .catch(error => chartUnavailable('#cappuccino-matched', error));

// CC9: each input filters the chart's data, beyond tooltip or colour changes.
document.querySelector('#india-generation-dropdown').replaceChildren();
document.querySelector('#india-mix-slider').replaceChildren();
vegaEmbed('#india-generation-dropdown', 'charts/cc9/india_generation_dropdown.json', options)
  .catch(error => chartUnavailable('#india-generation-dropdown', error));
vegaEmbed('#india-mix-slider', 'charts/cc9/india_mix_slider.json', options)
  .catch(error => chartUnavailable('#india-mix-slider', error));
