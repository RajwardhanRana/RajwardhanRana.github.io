import json
import time
from pathlib import Path
from datetime import datetime, timezone
import requests
import pandas as pd

# Nomis geography codes: combined authorities as of May 2025, not city councils.
regions = [
    ("greater_manchester", "Greater Manchester", 1853882369),
    ("liverpool_city_region", "Liverpool City Region", 1853882372),
    ("west_midlands", "West Midlands", 1853882375),
    ("west_yorkshire", "West Yorkshire", 1853882371),
    ("tees_valley", "Tees Valley", 1853882374),
    ("west_of_england", "West of England", 1853882377),
]
years = list(range(2004, 2026))
# A December endpoint in APS denotes the January-December annual period.
dates = ",".join(f"{year}-12" for year in years)
base_url = "https://www.nomisweb.co.uk/api/v01/dataset/NM_17_5.data.json"
output = Path("data/cc6")
output.mkdir(parents=True, exist_ok=True)
(output / "raw").mkdir(exist_ok=True)
session = requests.Session()
session.headers.update({"User-Agent": "PP434 coursework: UK devolution employment dashboard"})
series_files = {}
source_requests = []

for slug, name, geography in regions:
    params = {"geography": geography, "variable": 45, "measures": 20599, "date": dates}
    response = session.get(base_url, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()
    assert str(payload["header"].get("truncated", "false")).lower() == "false"
    observations = payload.get("obs", [])
    assert len(observations) == len(years), f"Unexpected observation count: {name}"
    (output / "raw" / f"{slug}_nomis_response.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")
    rows = []
    for obs in observations:
        assert obs["geography"]["value"] == geography
        assert obs["geography"]["description"] == name
        assert obs["variable"]["value"] == 45
        assert obs["measures"]["value"] == 20599
        assert obs["unit"]["value"] == "PCT"
        assert obs["time"]["value"].endswith("-12")
        year = int(obs["time"]["value"][:4])
        assert obs["time"]["description"] == f"Jan {year}-Dec {year}"
        value = obs["obs_value"]["value"]
        status = obs.get("obs_status", {}).get("value", "")
        # Retain suppressed or missing estimates as null, never as zero.
        if status != "A" or value is None:
            value = None
        else:
            value = float(value)
            assert 0 <= value <= 100
        rows.append({"year": year, "employment_rate": value,
                     "period": obs["time"]["description"], "status": status})
    rows.sort(key=lambda row: row["year"])
    assert [row["year"] for row in rows] == years
    filename = f"{slug}_employment.json"
    series = {"region": name, "nomis_geography": geography,
              "geography_code": observations[0]["geography"]["geogcode"],
              "geography_vintage": "combined authorities (as of May 2025)",
              "indicator": "Employment rate - aged 16-64", "unit": "%",
              "period_basis": "January-December calendar years",
              "source": "ONS Annual Population Survey via Nomis",
              "source_url": response.url,
              "downloaded_utc": datetime.now(timezone.utc).isoformat(), "data": rows}
    (output / filename).write_text(json.dumps(series, indent=2, allow_nan=False), encoding="utf-8")
    series_files[filename] = series
    source_requests.append({"region": name, "file": filename, "url": response.url})
    print(f"Saved {filename}: {len(rows)} observations; {rows[-1]['year']} = {rows[-1]['employment_rate']}%")
    time.sleep(0.5)

long_data = pd.DataFrame([
    {"region": series["region"], **row}
    for series in series_files.values() for row in series["data"]
])
assert len(series_files) == 6
assert not long_data.duplicated(["region", "year"]).any()
assert long_data.groupby("region")["year"].nunique().eq(22).all()
assert long_data["employment_rate"].dropna().between(0, 100).all()
long_data.to_csv(output / "employment_long.csv", index=False)
manifest = {"dataset": "NM_17_5", "variable": 45, "measure": 20599,
            "indicator": "Employment rate - aged 16-64", "unit": "%",
            "years": years, "geography_vintage": "combined authorities (as of May 2025)",
            "period_basis": "January-December annual estimates, not quarterly employment rates",
            "source": "ONS Annual Population Survey via Nomis", "requests": source_requests,
            "notes": "Survey estimates may fluctuate or be revised. Historical observations use the selected geography definitions and can predate mayoral devolution. Missing or suppressed values are null. These comparisons do not identify a causal effect of devolution."}
(output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(long_data.pivot(index="year", columns="region", values="employment_rate").to_string())
print("Series files:", len(series_files), "| observations:", len(long_data))
