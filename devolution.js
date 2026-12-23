"use strict";

const regions = [
  { slug: "greater_manchester", name: "Greater Manchester" },
  { slug: "liverpool_city_region", name: "Liverpool City Region" },
  { slug: "west_midlands", name: "West Midlands" },
  { slug: "west_yorkshire", name: "West Yorkshire" },
  { slug: "tees_valley", name: "Tees Valley" },
  { slug: "west_of_england", name: "West of England" }
];
const rawRoot = "https://raw.githubusercontent.com/RajwardhanRana/RajwardhanRana.github.io/main/data/cc6/";
// Unpublished local previews use the identical local JSON files.
const dataRoot = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname)
  ? "data/cc6/" : rawRoot;
const grid = document.querySelector("#dashboard");

// One embed call, repeated for each of the six regional series.
for (const region of regions) {
  const card = document.createElement("section");
  card.className = "chart-card";
  card.setAttribute("aria-labelledby", `${region.slug}-title`);
  const title = document.createElement("h2");
  title.id = `${region.slug}-title`;
  title.textContent = region.name;
  const figure = document.createElement("figure");
  figure.className = "chart-frame";
  figure.id = `${region.slug}-chart`;
  figure.setAttribute("aria-label", `${region.name}: employment rate ages 16–64, 2004 to 2025`);
  figure.textContent = "Loading chart…";
  const links = document.createElement("div");
  links.className = "chart-links";
  const dataLink = document.createElement("a");
  dataLink.href = `${dataRoot}${region.slug}_employment.json`;
  dataLink.textContent = "Series JSON";
  links.append(dataLink);
  card.append(title, figure, links);
  grid.append(card);

  const spec = {
    $schema: "https://vega.github.io/schema/vega-lite/v6.json",
    description: `${region.name}, ONS APS employment rate ages 16–64, annual January–December estimates.`,
    width: "container", height: 220,
    autosize: { type: "fit", contains: "padding", resize: true },
    data: { url: dataLink.href, format: { type: "json", property: "data" } },
    mark: { type: "line", color: "#087f8c", strokeWidth: 2.5, point: { filled: true, size: 22 } },
    encoding: {
      x: { field: "year", type: "quantitative", title: null,
        scale: { domain: [2004, 2025], nice: false, zero: false },
        axis: { values: [2005, 2010, 2015, 2020, 2025], format: "d", grid: false, labelAngle: 0 } },
      y: { field: "employment_rate", type: "quantitative", title: "Employment rate (%)",
        scale: { domain: [50, 90], nice: false, zero: false },
        axis: { values: [50, 60, 70, 80, 90], labelExpr: "datum.value + '%'", grid: true } },
      order: { field: "year", type: "quantitative" },
      tooltip: [
        { field: "period", type: "nominal", title: "Period" },
        { field: "employment_rate", type: "quantitative", title: "Employment rate (%)", format: ".1f" }
      ]
    },
    config: { font: "Arial", view: { stroke: null },
      axis: { labelFontSize: 11, titleFontSize: 11, titleFontWeight: "normal", titlePadding: 10,
        labelColor: "#596673", titleColor: "#596673", domainColor: "#c3cdd2", tickColor: "#c3cdd2", gridColor: "#e9edef" } }
  };
  vegaEmbed(figure, spec, { actions: false, renderer: "svg" }).catch(error => {
    console.error(`Chart failed: ${region.name}`, error);
    figure.textContent = `Unable to load ${region.name}. Open Series JSON below to check the data.`;
    figure.classList.add("chart-status");
  });
}
