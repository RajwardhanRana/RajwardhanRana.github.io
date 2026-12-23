# CC7 data

## Railway stations

Source: Office of Rail and Road, Table 6329, `6329_station_attributes` sheet, 31 March 2026.
The extract contains the 223 rows whose `Region` is exactly `Wales`. One row is one station.

| Field | Meaning |
| --- | --- |
| station_name | Published station name |
| crs_code | Three-letter station code, unique within the extract |
| area_code | Official local-authority code supplied by ORR |
| area_name | Published English/Welsh local-authority name |
| longitude, latitude | WGS84 decimal degrees, rounded to six decimal places |
| snapshot | Station inventory reference date, 2026-03-31 |

`wales_station_grid_references.json` preserves the source eastings and northings in metres (OSGB36 / British National Grid), National Location Code and station facility owner. Proj4js 2.12.1 converts these using the seven-parameter Helmert definition recorded in `provenance.json`. This is suitable for a national-scale display; six decimal places do not imply survey-level accuracy. Locations do not measure rail service frequency, station usage or accessibility.

## Population density

Source: ONS Census 2021, TS006 version 2, Nomis bulk archive member `census2021-ts006-ltla.csv`.
The extract contains all 22 records with a geography code beginning `W`.

| Field | Meaning |
| --- | --- |
| area_code | Official Welsh local-authority code |
| area_name | Published name in the Census dataset |
| year | Census year, 2021; reference date 21 March 2021 |
| population_density | Usual residents per square kilometre; published one-decimal value |

The choropleth uses density, rather than population totals. Its explicit class boundaries are 50, 100, 250, 500 and 1,000 residents per km². The final class has no upper limit. No observations are missing. A missing join would be displayed in grey, not as zero. Values are not the earlier rounded estimates in the first Census release.

## Boundaries and join

`wales_local_authorities.geojson` is an ONS FeatureCollection of the 22 Welsh local authorities, December 2021, ultra generalised (500m), clipped to the coastline. Coordinates are WGS84 longitude/latitude, rounded to five decimal places to reduce file size. `properties.LAD21CD` matches `area_code` in all 22 density records. Names are retained for display; they are not used as join keys. Coastline simplification can place coastal station points just beyond the drawn land edge.

Official source URLs, reference dates, attribution and the coordinate conversion are in `provenance.json`. The original Census metadata is in `ts006_metadata.txt`. ORR station and Census reference dates differ.

## Rebuild

Run `scripts/prepare_cc7.ps1` to download and extract the official inputs, or use the saved input extracts. Install `proj4@2.12.1`, then run `node scripts/build_cc7.cjs` from the site directory. The builder checks station-code uniqueness, geographic bounds, data coverage and every boundary join before writing both map specifications and station coordinates.
