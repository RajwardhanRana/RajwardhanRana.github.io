"""CC8: summarise the class menu-price data before embedding two small charts.

Requires pandas and pyarrow. From the site directory run:
    python scripts/build_cc8.py --input /path/to/menu_iconic_items.parquet
Without --input the class Parquet file is downloaded into a temporary directory.
Only aggregate output files go on the website. Each cafe gets equal weight.
"""
import argparse
import hashlib
import json
import math
import tempfile
import unicodedata
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

SOURCE = "https://raw.githubusercontent.com/jhellingsdata/LSE-PP434/main/weeks/week08/data/menu_iconic_items.parquet"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "cc8"
CHARTS = ROOT / "charts" / "cc8"
SCHEMA = "https://vega.github.io/schema/vega-lite/v6.json"


def plain_name(value):
    # Normalise accents and whitespace without changing the source file.
    text = unicodedata.normalize("NFKD", str(value).lower())
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def build(source_path):
    DATA.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    columns = ["venue_id", "vtype", "canon", "item", "price", "date"]
    frame = pd.read_parquet(source_path, columns=columns)
    frame["year"] = pd.to_datetime(frame["date"], errors="coerce").dt.year
    frame["normalised_item"] = frame["item"].map(plain_name)
    candidate = frame.loc[
        frame["canon"].eq("cappuccino")
        & frame["vtype"].eq("Cafe & coffee")
        & frame["normalised_item"].isin(["cappuccino", "cafe cappuccino", "caffe cappuccino"])
        & frame["year"].between(2017, 2025)
    ].copy()
    valid_price = pd.to_numeric(candidate["price"], errors="coerce").between(1, 10)
    valid_venue = candidate["venue_id"].notna() & candidate["venue_id"].astype(str).str.strip().ne("")
    clean = candidate.loc[valid_price & valid_venue].copy()
    clean["price"] = pd.to_numeric(clean["price"])
    clean["year"] = clean["year"].astype(int)
    # Repeated menu photos and multiple cappuccino listings must not give a cafe
    # extra weight. First collapse all its observations within each year.
    venue_year = clean.groupby(["venue_id", "year"])["price"].median().reset_index()
    annual = venue_year.groupby("year")["price"].quantile([.1, .25, .5, .75, .9]).unstack()
    annual.columns = ["p10", "p25", "median", "p75", "p90"]
    annual["cafes"] = venue_year.groupby("year")["venue_id"].nunique()
    annual["menu_observations"] = clean.groupby("year").size()
    annual = annual.reset_index()
    annual["cafes"] = annual["cafes"].astype(int)
    annual["menu_observations"] = annual["menu_observations"].astype(int)
    annual = annual.round({k: 8 for k in ["p10", "p25", "median", "p75", "p90"]})

    # A cafe must be present in both endpoints. This is a paired comparison,
    # not a nationally representative inflation index or a fixed cup-size match.
    paired = venue_year.loc[venue_year["year"].isin([2019, 2025])].pivot(
        index="venue_id", columns="year", values="price").dropna(subset=[2019, 2025])
    changes = 100 * (paired[2025] / paired[2019] - 1)
    lower = 10 * math.floor(changes.min() / 10)
    upper = 10 * (math.floor(changes.max() / 10) + 1)
    bins = []
    for start in range(lower, upper, 10):
        count = int((changes.ge(start) & changes.lt(start + 10)).sum())
        bins.append({"change_from": start, "change_to": start + 10, "cafes": count,
                     "share_pct": round(100 * count / len(paired), 8)})
    histogram = pd.DataFrame(bins)
    summary = {
        "paired_cafes": len(paired), "median_change_pct": float(changes.median()),
        "p25_change_pct": float(changes.quantile(.25)), "p75_change_pct": float(changes.quantile(.75)),
        "minimum_change_pct": float(changes.min()), "maximum_change_pct": float(changes.max()),
        "median_price_2019": float(paired[2019].median()), "median_price_2025": float(paired[2025].median()),
        "increased": int(changes.gt(0).sum()), "unchanged": int(changes.eq(0).sum()),
        "decreased": int(changes.lt(0).sum())
    }
    assert annual["year"].tolist() == list(range(2017, 2026))
    assert not venue_year.duplicated(["venue_id", "year"]).any()
    assert annual["menu_observations"].sum() == len(clean)
    assert annual["cafes"].sum() == len(venue_year)
    assert sum(row["cafes"] for row in bins) == len(paired)
    assert summary["increased"] + summary["unchanged"] + summary["decreased"] == len(paired)
    assert len(paired) > 0 and changes.notna().all()
    for row in annual.itertuples():
        assert 1 <= row.p10 <= row.p25 <= row.median <= row.p75 <= row.p90 <= 10
    annual.to_csv(DATA / "cappuccino_annual_range.csv", index=False)
    histogram.to_csv(DATA / "cappuccino_matched_changes.csv", index=False)
    write_json(DATA / "matched_summary.json", summary)

    config = {"font": "Arial", "view": {"stroke": None}, "background": "#ffffff",
              "axis": {"labelFontSize": 11, "titleFontSize": 12, "titleFontWeight": "normal",
                       "labelColor": "#596673", "titleColor": "#34424f", "gridColor": "#e9edef",
                       "domainColor": "#c3cdd2", "tickColor": "#c3cdd2"}}
    common = {"$schema": SCHEMA, "width": "container", "height": 300,
              "autosize": {"type": "fit", "contains": "padding", "resize": True}, "config": config}
    x = {"field": "year", "type": "quantitative", "title": None,
         "scale": {"domain": [2017, 2025], "zero": False, "nice": False},
         "axis": {"format": "d", "tickMinStep": 1, "values": list(range(2017, 2026)), "grid": False}}
    tooltip = [{"field": "year", "type": "quantitative", "title": "Year", "format": "d"}]
    for field, title in [("median", "Median (£)"), ("p10", "10th percentile (£)"),
                         ("p90", "90th percentile (£)"), ("cafes", "Cafés"), ("menu_observations", "Menu observations")]:
        tooltip.append({"field": field, "type": "quantitative", "title": title,
                        "format": ".2f" if field in ["median", "p10", "p90"] else ",d"})
    y = {"type": "quantitative", "title": "Price per café (£)",
         "scale": {"domain": [0, 5], "nice": False}, "axis": {"format": ".0f", "labelExpr": "'£' + datum.label"}}
    ranges = {**common, "description": "Café-year median plain-cappuccino prices, 2017–2025. Annual median and 10th–90th percentile range across sampled cafés. Each café has equal weight within a year.",
              "data": {"url": "data/cc8/cappuccino_annual_range.csv", "format": {"type": "csv"}},
              "layer": [
                  {"mark": {"type": "area", "color": "#d2e9e8", "opacity": .9},
                   "encoding": {"x": x, "y": {**y, "field": "p10"}, "y2": {"field": "p90"}}},
                  {"mark": {"type": "line", "color": "#087f8c", "strokeWidth": 2.5,
                            "point": {"filled": True, "size": 45}},
                   "encoding": {"x": x, "y": {**y, "field": "median"}, "tooltip": tooltip}}
              ]}
    change_x = {"field": "change_from", "type": "quantitative", "bin": "binned",
                "title": ["Change in each café's median cappuccino price", "2019 to 2025 (%)"],
                "scale": {"domain": [lower, upper], "nice": False},
                "axis": {"labelExpr": "datum.value + '%'", "grid": False}}
    label = f"Median: +{summary['median_change_pct']:.1f}%"
    change_chart = {**common, "description": f"Distribution of percentage changes in plain-cappuccino prices at the same {len(paired)} cafés, 2019 to 2025. Ten-percentage-point bins. Each café contributes one comparison.",
        "layer": [
            {"data": {"url": "data/cc8/cappuccino_matched_changes.csv", "format": {"type": "csv"}},
             "mark": {"type": "bar", "color": "#087f8c", "stroke": "#ffffff", "strokeWidth": 1},
             "encoding": {"x": change_x, "x2": {"field": "change_to"},
                 "y": {"field": "cafes", "type": "quantitative", "title": "Cafés", "axis": {"tickMinStep": 1}},
                 "tooltip": [{"field": "change_from", "type": "quantitative", "title": "Change from (%)"},
                             {"field": "change_to", "type": "quantitative", "title": "To, excluded (%)"},
                             {"field": "cafes", "type": "quantitative", "title": "Cafés", "format": ",d"}]}},
            {"data": {"values": [{"zero": 0}]}, "mark": {"type": "rule", "color": "#7f898e", "strokeDash": [3, 3]},
             "encoding": {"x": {"field": "zero", "type": "quantitative"}}},
            {"data": {"url": "data/cc8/matched_summary.json"},
             "mark": {"type": "rule", "color": "#b4552c", "strokeWidth": 2, "strokeDash": [6, 3]},
             "encoding": {"x": {"field": "median_change_pct", "type": "quantitative"},
                          "tooltip": [{"field": "median_change_pct", "type": "quantitative", "title": "Median change (%)", "format": ".1f"}]}},
            {"data": {"values": [{"median": summary["median_change_pct"], "label": label}]},
             "mark": {"type": "text", "align": "left", "baseline": "top", "dx": 6, "dy": 8, "color": "#9c4825", "fontSize": 12},
             "encoding": {"x": {"field": "median", "type": "quantitative"}, "y": {"value": 0}, "text": {"field": "label"}}}
        ]}
    write_json(CHARTS / "cappuccino_annual_range.json", ranges)
    write_json(CHARTS / "cappuccino_matched_changes.json", change_chart)
    provenance = {
        "source": "LSE Growth Lab, AutoCPI menu-photo dataset, Week 8 teaching extract",
        "source_url": SOURCE, "source_sha256": hashlib.sha256(Path(source_path).read_bytes()).hexdigest(),
        "class_reference": "Class8.pdf, page 23: two charts using menu prices, at least one range or distribution, explanation at most 50 words",
        "notebook_reference": "https://colab.research.google.com/github/jhellingsdata/LSE-PP434/blob/main/weeks/week08/notebooks/DS8_3_Ranges_Over_Time.ipynb",
        "source_rows": len(frame), "columns_read": columns,
        "source_dates": [str(pd.to_datetime(frame["date"]).min().date()), str(pd.to_datetime(frame["date"]).max().date())],
        "selected_years": [2017, 2025], "partial_2026_excluded": True,
        "filters": {"canon": "cappuccino", "vtype": "Cafe & coffee", "normalised_item": ["cappuccino", "cafe cappuccino", "caffe cappuccino"],
                    "price_gbp_inclusive": [1, 10], "venue_id": "non-missing and non-blank"},
        "candidate_rows": len(candidate), "outside_price_band_or_missing_price": int((~valid_price).sum()),
        "missing_venue_ids": int((~valid_venue).sum()), "clean_menu_observations": len(clean),
        "cafe_year_observations": len(venue_year), "annual_rows": len(annual), "histogram_rows": len(histogram),
        "aggregation": "First median price by venue_id and year. Then annual median and percentiles across those café medians. Each café has equal weight within a year.",
        "paired_comparison": "Inner match of café-year medians in 2019 and 2025 on venue_id. Change is 100 × (2025 price / 2019 price - 1). Retain every matched café, including negative changes and the upper tail.",
        "histogram": "Ten-percentage-point bins, inclusive at the lower edge and exclusive at the upper edge. Counts sum to the number of paired cafés.",
        "summary": summary,
        "limitations": ["The source samples 25 UK city regions, not the whole UK or a nationally representative basket.",
                        "Menu photos are irregular, and AI extraction can contain errors. Exact plain-name filtering and a £1–£10 price band improve comparability but are imperfect.",
                        "Cup sizes and menu variants are not held fixed. Pairing cafés does not create an exact product match.",
                        "The annual sample changes. The matched endpoint sample can differ from cafés without observations in both years.",
                        "The shaded range is the 10th–90th percentile of café-year medians, not a confidence interval or the range of all individual prices.",
                        "Prices are nominal pounds. Changes are descriptive and do not identify a causal effect."],
        "website_payload": "Only nine annual rows, histogram bin counts and one summary object. Raw menu observations are not loaded by the charts."
    }
    write_json(DATA / "provenance.json", provenance)
    print(json.dumps({"annual": annual.to_dict("records"), "bins": bins, "audit": provenance}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    args = parser.parse_args()
    if args.input:
        build(args.input)
    else:
        with tempfile.TemporaryDirectory(prefix="pp434-cc8-") as directory:
            source = Path(directory) / "menu_iconic_items.parquet"
            urlretrieve(SOURCE, source)
            build(source)
