// Rebuild CC7 from the saved official source extracts.
// Install proj4@2.12.1, then run: node scripts/build_cc7.cjs
// An optional argument supplies an existing Proj4 CommonJS bundle instead.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const proj4 = process.argv[2] ? require(path.resolve(process.argv[2])) : require('proj4');
const root = path.resolve(__dirname, '..');
const read = p => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8').replace(/^\uFEFF/, ''));
const write = (p, x) => fs.writeFileSync(path.join(root, p), JSON.stringify(x, null, 2) + '\n');
const dataDir = 'data/cc7/';
const grid = read(dataDir + 'wales_station_grid_references.json');
const density = read(dataDir + 'wales_population_density.json');
const boundaries = read(dataDir + 'wales_local_authorities.geojson');
// Trim unnecessary decimal precision in the 500m-generalised boundary file.
const roundCoordinates = coordinates => typeof coordinates[0] === 'number'
  ? coordinates.map(value => +value.toFixed(5)) : coordinates.map(roundCoordinates);
for (const feature of boundaries.features) feature.geometry.coordinates = roundCoordinates(feature.geometry.coordinates);
fs.writeFileSync(path.join(root, dataDir, 'wales_local_authorities.geojson'), JSON.stringify(boundaries) + '\n');
assert.equal(grid.length, 223);
assert.equal(new Set(grid.map(r => r.crs_code)).size, grid.length);
assert.equal(density.length, 22);
assert.equal(boundaries.features.length, 22);
const densityCodes = new Set(density.map(r => r.area_code));
assert.equal(densityCodes.size, 22);
for (const feature of boundaries.features) assert(densityCodes.has(feature.properties.LAD21CD));
for (const row of density) {
  assert.equal(row.year, 2021);
  assert(Number.isFinite(row.population_density) && row.population_density > 0);
}
// British National Grid / OSGB36 to WGS84. Seven-parameter Helmert transform;
// appropriate for this national-scale map, not a survey-grade OSTN15 conversion.
const bng = '+proj=tmerc +lat_0=49 +lon_0=-2 +k=0.9996012717 +x_0=400000 +y_0=-100000 +ellps=airy +towgs84=446.448,-125.157,542.06,0.1502,0.2470,0.8421,-20.4894 +units=m +no_defs';
const stations = grid.map(row => {
  assert.equal(row.region, 'Wales');
  assert(densityCodes.has(row.area_code));
  const [longitude, latitude] = proj4(bng, 'EPSG:4326', [row.easting, row.northing]);
  assert(longitude > -5.6 && longitude < -2.5 && latitude > 51.3 && latitude < 53.5);
  return { station_name: row.station_name, crs_code: row.crs_code,
    area_code: row.area_code, area_name: row.area_name,
    longitude: +longitude.toFixed(6), latitude: +latitude.toFixed(6), snapshot: row.snapshot };
});
write(dataDir + 'wales_railway_stations.json', stations);
const csvCell = v => '"' + String(v).replaceAll('"', '""') + '"';
const headers = Object.keys(stations[0]);
fs.writeFileSync(path.join(root, dataDir, 'wales_railway_stations.csv'),
  [headers.join(','), ...stations.map(r => headers.map(k => csvCell(r[k])).join(','))].join('\n') + '\n');
const schema = 'https://vega.github.io/schema/vega-lite/v6.json';
const boundaryData = { url: dataDir + 'wales_local_authorities.geojson', format: { type: 'json', property: 'features' } };
const config = { font: 'Arial', background: '#ffffff', view: { stroke: null },
  legend: { labelFontSize: 11, titleFontSize: 11, titleFontWeight: 'normal', labelColor: '#34424f', titleColor: '#34424f' } };
const common = { $schema: schema, width: 'container', height: 450,
  autosize: { type: 'fit', contains: 'padding', resize: true },
  projection: { type: 'mercator' }, config };
const coordinate = { ...common,
  description: 'Coordinates map of 223 mainline railway stations in Wales, ORR Table 6329, 31 March 2026. One point per station; points do not measure service frequency or accessibility.',
  layer: [
    { data: boundaryData, mark: { type: 'geoshape', fill: '#e7eeec', stroke: '#a7b9b5', strokeWidth: 0.7 } },
    { data: { url: dataDir + 'wales_railway_stations.json' },
      mark: { type: 'circle', color: '#b94d24', opacity: 0.85, size: 25, stroke: '#ffffff', strokeWidth: 0.5 },
      encoding: {
        longitude: { field: 'longitude', type: 'quantitative' },
        latitude: { field: 'latitude', type: 'quantitative' },
        tooltip: [
          { field: 'station_name', type: 'nominal', title: 'Station' },
          { field: 'crs_code', type: 'nominal', title: 'Station code' },
          { field: 'area_name', type: 'nominal', title: 'Local authority' }
        ]
      }
    }
  ]
};
const bands = ['Under 50', '50 to under 100', '100 to under 250', '250 to under 500', '500 to under 1,000', '1,000 or more'];
const choropleth = { ...common,
  description: 'Choropleth of usual residents per square kilometre across all 22 Welsh local authorities, Census 2021 TS006 version 2. Joined on official LAD codes; six explicit density classes.',
  data: boundaryData,
  transform: [
    { lookup: 'properties.LAD21CD', from: { data: { url: dataDir + 'wales_population_density.json' }, key: 'area_code', fields: ['population_density', 'year'] } },
    { calculate: "datum.population_density < 50 ? 'Under 50' : datum.population_density < 100 ? '50 to under 100' : datum.population_density < 250 ? '100 to under 250' : datum.population_density < 500 ? '250 to under 500' : datum.population_density < 1000 ? '500 to under 1,000' : '1,000 or more'", as: 'density_band' }
  ],
  mark: { type: 'geoshape', stroke: '#ffffff', strokeWidth: 1 },
  encoding: {
    color: { condition: { test: '!isValid(datum.population_density)', value: '#d6d6d6' },
      field: 'density_band', type: 'ordinal',
      scale: { domain: bands, range: ['#eff3ff', '#c6dbef', '#9ecae1', '#6baed6', '#3182bd', '#08519c'] },
      legend: { title: 'Usual residents per km²', orient: 'bottom', direction: 'horizontal', columns: 2, labelLimit: 160, symbolType: 'square' } },
    tooltip: [
      { field: 'properties.LAD21NM', type: 'nominal', title: 'Local authority' },
      { field: 'population_density', type: 'quantitative', title: 'Residents per km²', format: ',.1f' },
      { field: 'year', type: 'quantitative', title: 'Census year', format: 'd' }
    ]
  }
};
write('charts/cc7/wales_railway_coordinates.json', coordinate);
write('charts/cc7/wales_population_choropleth.json', choropleth);
write(dataDir + 'provenance.json', {
  coverage: 'Wales', downloaded_utc: '2026-12-23',
  stations: { publisher: 'Office of Rail and Road', table: '6329_station_attributes', snapshot: '2026-03-31', count: stations.length,
    landing_page: 'https://dataportal.orr.gov.uk/statistics/infrastructure-and-environment/rail-infrastructure-and-assets/table-6329-station-attributes-for-all-mainline-stations/',
    source_url: 'https://dataportal.orr.gov.uk/media/ootlf0cn/table-6329-station-attributes-for-all-mainline-stations.ods',
    extraction: 'Read sheet 6329_station_attributes; identify the header by Station name (fourth non-empty row). Select Region exactly Wales; preserve station CRS code and council code. Source points are British National Grid eastings/northings in metres.',
    conversion: { library: 'Proj4js 2.12.1', input: 'EPSG:27700, OSGB36 / British National Grid', output: 'EPSG:4326, WGS84 longitude/latitude', definition: bng, method: 'Seven-parameter Helmert transform; approximate metre-level locations, not survey-grade OSTN15.' },
    limitation: 'Location snapshot only: no service frequency, station usage, journey times or accessibility measure. Heritage-only railways are outside the mainline table.' },
  density: { publisher: 'Office for National Statistics via Nomis', table: 'TS006', version: 2, census_date: '2021-03-21', unit: 'Usual residents per square kilometre', count: density.length,
    landing_page: 'https://www.nomisweb.co.uk/datasets/c2021ts006', source_url: 'https://www.nomisweb.co.uk/output/census/2021/census2021-ts006.zip', member: 'census2021-ts006-ltla.csv',
    extraction: 'Filter geography code beginning W. Preserve published density to one decimal place; use official area code for the boundary join. Version 2 values can differ from the earlier June 2022 rounded-population release.' },
  boundaries: { publisher: 'Office for National Statistics', name: 'Local Authority Districts (December 2021) Boundaries UK BUC', resolution: 'Ultra generalised 500m, clipped to coastline', output_crs: 'EPSG:4326', count: boundaries.features.length,
    source_url: "https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Local_Authority_Districts_December_2021_UK_BUC_2022/FeatureServer/0/query?where=LAD21CD%20like%20%27W%25%27&outFields=LAD21CD,LAD21NM,LAD21NMW&outSR=4326&f=geojson",
    landing_page: 'https://www.data.gov.uk/dataset/50fb9e41-01d4-4e12-b5a2-c9add02470a8/local-authority-districts-december-2021-boundaries-uk-buc',
    join: 'properties.LAD21CD to area_code, 22 of 22 matched',
    display_precision: 'Coordinates rounded to five decimal places to reduce file size; source boundaries are already generalised to 500m.',
    attribution: 'Contains OS data and ONS data; Crown copyright and database right. Open Government Licence v3.0.' },
  design_reference: 'https://github.com/RDeconomist/RDeconomist.github.io/tree/main/charts/maps',
  note: 'New maps and data for CC7; reference specifications informed geoshape/projection and lookup syntax. The point and choropleth datasets have different reference dates.'
});
console.log(`CC7: ${stations.length} station points; ${density.length}/22 density-to-boundary matches; two map specifications.`);
