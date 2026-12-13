"""Download weather history for Model W: yesterday's forecast vs what actually happened.

For each of the 12 points (same as save_daily.py), hour by hour since 2024-01-01:
- forecast = value predicted 24 h earlier (Open-Meteo Previous Runs API, *_previous_day1)
- actual   = reanalysis (Open-Meteo Historical Weather API, ERA5 / ERA5-Land)

Output: data/weather_history.csv (one row per point per hour, times in UTC).
Runs in GitHub Actions (.github/workflows/weather_history.yml), because Open-Meteo
blocks the shared cloud IP of Claude's chat shell. No API key needed.
Data: Open-Meteo, CC BY 4.0.
"""

import csv
import datetime
import json
import sys
import time
import urllib.error
import urllib.request

# Same points as save_daily.py: (name, lat, lon, elevation m)
POINTS = [
    ("Riksgransen station", 68.4258, 18.1273, 521),
    ("Riksgransfjallet top lift", 68.4180, 18.1046, 909),
    ("Nordalsfjallet", 68.4065, 18.0893, 1051),
    ("Chamonix", 45.9231, 6.8697, 1035),
    ("Plan de l'Aiguille", 45.9016, 6.8849, 2317),
    ("Mont Blanc", 45.8328, 6.8650, 4800),
    ("Val d'Isere", 45.4480, 6.9802, 1850),
    ("Rocher de Bellevarde", 45.4452, 6.9511, 2827),
    ("Grande Casse", 45.4051, 6.8276, 3855),
    ("Courmayeur", 45.7966, 6.9689, 1200),
    ("Pavillon du Mont Frety", 45.8291, 6.9509, 2173),
    ("Punta Helbronner", 45.8458, 6.9317, 3462),
]

VARIABLES = ["temperature_2m", "wind_speed_10m", "wind_gusts_10m"]
SHORT = {"temperature_2m": "temp", "wind_speed_10m": "wind", "wind_gusts_10m": "gust"}

START = datetime.date(2024, 1, 1)          # Previous Runs API starts Jan 2024
END = datetime.date.today() - datetime.timedelta(days=7)   # ERA5 lags ~5 days

FORECAST_URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
ACTUAL_URL = "https://archive-api.open-meteo.com/v1/archive"
OUT_FILE = "data/weather_history.csv"


def year_chunks(start, end):
    """Split [start, end] into pieces of at most one calendar year."""
    chunks = []
    a = start
    while a <= end:
        b = min(datetime.date(a.year, 12, 31), end)
        chunks.append((a, b))
        a = b + datetime.timedelta(days=1)
    return chunks


def get_hourly(base_url, lat, lon, elev, variables, start, end):
    """One API call -> {"time": [...], var: [...]}. Retries on 429 / network errors."""
    url = (
        f"{base_url}?latitude={lat}&longitude={lon}&elevation={elev}"
        f"&hourly={','.join(variables)}&start_date={start}&end_date={end}&timezone=GMT"
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)["hourly"]
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:200]
            print(f"  HTTP {e.code} ({body}), attempt {attempt + 1}")
            if e.code == 400:
                raise
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  network error {e}, attempt {attempt + 1}")
        time.sleep(30 * (attempt + 1))
    raise RuntimeError(f"gave up on {url}")


def main():
    columns = ["time", "point", "elevation"]
    for v in VARIABLES:
        columns += [f"{SHORT[v]}_forecast", f"{SHORT[v]}_actual"]

    rows = []
    for name, lat, lon, elev in POINTS:
        for a, b in year_chunks(START, END):
            print(f"{name} {a} -> {b}")
            fc = get_hourly(FORECAST_URL, lat, lon, elev,
                            [f"{v}_previous_day1" for v in VARIABLES], a, b)
            time.sleep(2)
            ac = get_hourly(ACTUAL_URL, lat, lon, elev, VARIABLES, a, b)
            time.sleep(2)

            if fc["time"] != ac["time"]:
                sys.exit(f"time axes differ for {name} {a}..{b}")

            for i, t in enumerate(fc["time"]):
                row = [t, name, elev]
                for v in VARIABLES:
                    row += [fc[f"{v}_previous_day1"][i], ac[v][i]]
                rows.append(["" if x is None else x for x in row])

    with open(OUT_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)
    print(f"Saved {len(rows)} rows to {OUT_FILE}")


if __name__ == "__main__":
    main()
