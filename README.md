# Summit Planner

Learning project: a phone app that takes a position and a date and returns a ski-touring route, best start time and a personal summit chance, using my own ML models trained on raw weather and terrain data. Official avalanche bulletins are only used as labels for training and grading, never as model input.

## Status

Stage 1 (coding practice, `practice/`) is done. Next: Stage 2, the first weather-correction model (Model W). The project runs as an ordered queue of steps, one at a time.

- Baselines on Mont-Blanc 2024/25 (the numbers a model has to beat):
  - `practice/stage1/01_baseline.py`: always predict the most common level (2) → 48.4% accuracy (104 of 215 days).
  - `practice/stage1/02_same_as_yesterday.py`: predict yesterday's level → 79.0% (169 of 214 comparable days).
  - `practice/stage1/03_metrics.py`: one reusable `accuracy()` function that scores both baselines and counts how far off the wrong guesses are (always 2: 103 off by 1, 8 off by 2; same as yesterday: 45 off by 1, 0 off by 2).
- `practice/stage1/04_plot.py`: monthly average danger level and day count per month (pandas `groupby`), plus a line chart of `risk_max` over the winter (matplotlib).
- `practice/stage1/05_derivative.py`: numerical derivative `(f(x + h) - f(x)) / h`, checked against (3x+2)² by hand; `h` defaults to `1e-5`.
- `practice/stage1/06_gradient_descent.py`: finds the minimum of a 1-variable function with gradient descent (learning rate 0.01 converges to −0.6667 from both sides; 0.12 diverges).
- `practice/stage1/07_fit_line.py`: fits y = wx + b to made-up points (y = 2x + 1) by gradient descent on the mean squared error, using partial derivatives I worked out by hand (∂/∂w = 2·error·x, ∂/∂b = 2·error) → w 2.0000, b 1.0000.
- `practice/stage1/07b_fit_line_numpy.py`: the same fit with NumPy arrays instead of a loop over the points (same result; on the 308,448-row weather table one pass is ~18× faster).
- `practice/stage1/08_fit_real.py`: the first model on real data. It corrects the raw temperature forecast with one line (actual = 1.0392·forecast − 1.3802), trained with gradient descent on 205,194 hours (2024–2025) and tested on 97,920 hours from 2026 that it never saw:

  | Mean squared error (°C²) | Raw forecast | Model |
  |---|---|---|
  | Train (2024–2025) | 8.98 | 6.97 |
  | Unseen (2026) | 8.84 | 7.27 (−18%) |

- `src/save_daily.py` runs every day on GitHub Actions and saves that day's avalanche bulletins (IT-23, SE, FR) and an Open-Meteo hourly forecast for 12 points to `data/raw/<date>/`. GitHub often starts scheduled runs hours late or skips them, so there is a second (backup) run each afternoon; files that already exist are skipped.
- `data/raw/` holds 35 days of daily data (2026-11-19 → 2026-12-23, none missing) plus one sample day (2026-03-01). Swedish bulletins (`SE.json`) are saved again since 2026-12-16; Riksgränsen (SE-15/16) isn't assessed yet this season.
- Training data, prepared once by separate GitHub Actions workflows (run by hand):
  - `data/mont_blanc_bra.csv`: every Mont-Blanc bulletin since March 2016 (2,201 days, 1,795 with a danger level). The answer key for the avalanche model; its label is `risk_max`, the highest danger level of the day.
  - `data/weather_history.csv`: for 12 points, hour by hour since Jan 2024, the forecast made 24 h earlier next to what actually happened (ERA5 reanalysis). Training data for the weather-correction model.
- `notebooks/week02.ipynb` downloads one winter (2024/25) of Mont-Blanc danger levels from the Météo-France archive and plots them.

## Repo layout

```
src/save_daily.py                    daily download script (run by GitHub Actions)
src/download_bra_history.py          all Mont-Blanc bulletins since 2016 → data/mont_blanc_bra.csv
src/download_weather_history.py      forecast vs actual weather since 2024 → data/weather_history.csv
.github/workflows/save_daily.yml     schedule: every day 09:47 UTC + backup run 16:17 UTC
.github/workflows/bra_history.yml    manual: rebuild the bulletin table
.github/workflows/weather_history.yml manual: rebuild the weather table
practice/stage1/NN_name.py           Stage 1 coding exercises, written from scratch (01_baseline … 08_fit_real)
notebooks/week02.ipynb               one winter of Mont-Blanc danger levels, plotted
data/raw/<date>/<region>.json        raw bulletins, kept forever
data/raw/<date>/Open_Meteo.json      hourly forecast for the 12 points
data/mont_blanc_2024_25.csv          Mont-Blanc danger levels 2024-11-05 → 2025-06-09 (215 days; 2025-02-04/05 missing)
data/mont_blanc_bra.csv              Mont-Blanc bulletins 2016-03-11 → today, one row per day (danger levels, aspects, comments)
data/bra_xml/mont_blanc_xml.tar.xz   the raw bulletin XML files, compressed (embedded images removed)
data/weather_history.csv             12 points × every hour since 2024-01-01: forecast (24 h ahead) vs actual
data/ascent_log.csv                  my own ascents (for the pace model)
requirements.txt                     Python packages for practice/ and notebooks/
notes/learning.md                    what I've learned, in plain words
CLAUDE.md                            rules for Claude sessions working in this repo
```

## Data sources

### Daily bulletins

EAWS bulletin mirror, no API key, daily files since 2021-01-25:
`https://static.avalanche.report/eaws_bulletins/<DATE>/<DATE>-<REGION>.json`

- `<DATE>` is the day the bulletin is **valid for** (checked: the 2026-03-01 FR file has `mainDate: 2026-03-01`, published 2026-02-28 16:00).
- Unofficial mirror, no licence file found. Raw files are saved daily in case it disappears.
- Off-season the file simply doesn't exist (HTTP 404). The script skips it and continues.

### French bulletin archive (2016–2026)

Météo-France BRA archive on data.gouv.fr, Licence Ouverte 2.0:
`https://files.data.gouv.fr/meteofrance/data/BULLETIN/BRA/YYYY/MM/DD/xml/` (also `/pdf/`)

- Files are named `<Massif>_<YYYYMMDDHHMMSS>.xml`; the timestamp is the issue time, so list the folder first and take the last file (the amended bulletin).
- Starts March 2016, winter months only. Before ~autumn 2023 the files are named `MONT-BLANC_…` (upper case).
- `DATEBULLETIN` = day written, `DATEVALIDITE` = the day it is valid for (next day). 2016 files only have `DATEECHEANCE` (same day).
- Danger levels are in `CARTOUCHERISQUE/RISQUE`: `RISQUE1` (below `ALTITUDE`), `RISQUE2` (above; empty if one level for all heights), `EVOLURISQUE1/2` (the level it changes to during the day), `RISQUEMAXI` = the highest of these four (true in all 1,796 full bulletins).
- Early and late season of winters 2016/17–2020/21 only got "reduced information" bulletins with no danger level (`RISQUEMAXI="/"`); those days have an empty label in the table.

### Weather history

Open-Meteo, CC BY 4.0, no API key. Forecast = Previous Runs API (`*_previous_day1`, predicted 24 h before), actual = Historical Weather API (ERA5 reanalysis, a ~25 km grid, so at summits it is itself a model, not a measurement).

## Region IDs

| Region | File | ID(s) | How found |
|---|---|---|---|
| Riksgränsen (Abisko/RGN Väst) | SE.json | SE-15 | `SE.json` has only IDs; names are in `SE.raw.json` (raw `area_id` N = SE-N) |
| Abisko/RGN Öst | SE.json | SE-16 | same |
| Courmayeur – Val Ferret | IT-23.json | IT-23-AO-14 | names in `IT-23.json` → `bulletins[].regions[]` |
| Courmayeur – Val Veny | IT-23.json | IT-23-AO-22 | same |
| Mont-Blanc | FR.json | FR-03 | `FR.json` has 36 IDs (FR-01…FR-23, FR-40, FR-41, FR-64…FR-74), no names; FR-NN matches Météo-France massif number NN (3 = Mont-Blanc, 6 = Haute-Tarentaise). FR-03 confirmed in the archive XML (`ID="3" MASSIF="Mont-Blanc"`); FR-06 confirmed against the archive (same levels and altitude split every day, Nov–Dec 2026). |
| Haute-Tarentaise | FR.json | FR-06 | same |

Other Swedish IDs: SE-01 V. Vindelfjällen, SE-03 S. Jämtlandsfjällen, SE-07 V. Härjedalsfjällen, SE-08 Kebnekaisefjällen, SE-09 S. Lapplandsfjällen.

**Graph over the data I use for Open-Meteo:**
| # | Point | Lat | Lon | Height |
|---|---|---|---|---|
| 1 | Riksgränsen station | 68.4258 | 18.1273 | 521 |
| 2	| Riksgränsfjället (top lift)	| 68.4180	| 18.1046	| 909	|
| 3 | Nordalsfjället	| 68.4065	| 18.0893	| 1051 |
| 4	| Chamonix	| 45.9231	| 6.8697	| 1035 | 
| 5	| Plan de l'Aiguille	| 45.9016	| 6.8849	| 2317 |
| 6	| Mont Blanc	| 45.8328	| 6.8650	| 4800 |
| 7	| Val d'Isère	| 45.4480	| 6.9802	| 1850 |	
| 8	| Rocher de Bellevarde	| 45.4452	| 6.9511 | 2827	|
| 9	| Grande Casse	| 45.4051	| 6.8276	| 3855 |
| 10 | Courmayeur	| 45.7966	| 6.9689	|1200	|
| 11	| Pavillon du Mont Fréty	| 45.8291	| 6.9509	| 2173 |
| 12	| Punta Helbronner	| 45.8458	| 6.9317	| 3462	|
