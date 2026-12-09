# Data sources, scripts and updating

Interactive chart of the twelve courses for the Pacific Northwest Intercollegiate
Offshore Regatta (13–15 Nov 2026, J/105), with NOAA chart data, depth shading,
predicted currents, a wind forecast and J/105 polars. A planning aid, not for navigation.

`pnwior-course-plotter.html` is the page body. It loads two files that sit next to it after it first paints:
`pnwior-field.json` (current field and live forecast) and `pnwior-depth.png`
(depth grid). All three must be published together. To open it locally, wrap the
page in `<html><body>` and serve the folder over HTTP; opened straight from disk,
the browser blocks the two data files.

## Data

| File | Source |
| --- | --- |
| `data/raw/enc/*.zip` | NOAA ENC cells (charts.noaa.gov), downloaded 9 Nov 2026 |
| `data/raw/ncei_dem_1arcsec.tif` | NOAA NCEI DEM mosaic, 1 arc-second export, metres (not in the repo: 19 MB; export it from NOAA NCEI) |
| `data/raw/noaa_current_stations.json` | NOAA CO-OPS current prediction station list |
| `data/raw/sscofs/*.npz` | NOAA Salish Sea model (SSCOFS) surface currents, hourly nowcasts 25 Oct – 9 Nov 2026, racing-area cells only (not in the repo: 54 MB; `scripts/fetch.py` downloads it) |
| `data/raw/nws_gridpoint_SEW_123_72.json` | National Weather Service gridded forecast for the start area |
| `data/raw/orc/j105_orc_certificates_2026.json` | ORC 2026 certificates for J/105s (data.orc.org) |
| `data/processed/chart.json` | Land, shoal areas, buoys, lights, hazards, traffic lanes from the ENC cells |
| `data/processed/currents.json` | Half-hourly NOAA current predictions, 15 stations, 13–15 Nov (local time) |
| `data/processed/refpred.json` | Reference-station predictions for the model period (GMT) |
| `data/processed/field_modes.json` | Current field at the model's native cells: 12 spatial modes driven by four station predictions (`scripts/field_native.py`; comparison of fits in `scripts/field_eval.py`) |
| `data/processed/field.json` | Earlier gridded current field (superseded) |
| `data/processed/dem.json` | Depth grid encoded as an 8-bit PNG (feet at MLLW, matched to chart soundings) |
| `data/processed/routes.json` | Courses routed around land and water under 15 ft |
| `data/processed/polar.json` | J/105 speed table from the ORC certificate for Kinship (USA 295) |
| `data/processed/wx.json` | Hourly wind rows built from the NWS forecast |

## Updating before a race day

```bash
python3 scripts/update.py --day0 2026-11-13 --days 3
```

This refreshes everything that depends on the date and rebuilds
`pnwior-course-plotter.html`:

- NOAA station current predictions for the window (half-hourly, local time)
- the National Weather Service wind forecast for the start area
- the newest 48-hour NOAA HRRR 3 km wind forecast run, hourly, as a wind field over the Sound
- the newest complete NOAA Salish Sea model (SSCOFS) forecast run, surface layer,
  for 07:00 to 18:00 local on each day it reaches (it runs 72 hours ahead)

The model forecast is stored as a correction to the tidal fit, so hours it covers
show the model's own current lines and wind-driven flow, and hours it does not
cover fall back to the tidal estimate. The page header says which is which.
Needs Python with numpy, scipy and eccodes, and network access to
api.tidesandcurrents.noaa.gov, api.weather.gov, nomads.ncep.noaa.gov and
opendap.co-ops.nos.noaa.gov.

## Putting it on a website

`site/pnwior/` is the plotter as a standalone page: `index.html` plus its two data
files. Copy that folder to the web root as `pnwior/` and it is served at `/pnwior/`.
`scripts/update.py` regenerates it on every run.

The page carries `noindex,nofollow,noarchive`, so search engines that honour it
will not list it. To keep it unlisted, do not link to it from other pages and leave
it out of the sitemap. Anyone with the address can open it.

## Scripts

The scripts in `scripts/` were run in this order: `cat.py` (find ENC cells),
`extract.py`, `cur.py`, `wx.py`, `dem.py`, `route.py`, `refpred.py`, `fetch.py`,
`field.py`, then `build.py` through `build10.py` to assemble the page from
`source/plotter-v1-published.html`. The build and update scripts find the repository from their own location; the
one-off data scripts (`extract.py`, `route.py`, `dem.py` and others) still contain
paths from the session they were written in.

## Known limits

- Mark positions come from the sailing instructions' Appendix A as transcribed into
  the first version of the page; rounding sides should be checked against the SI.
- The current field smooths the strongest flow close to points and explains about
  three quarters of the model's variation.
- The depth model is on a 30 m grid and agrees with chart soundings to about ±2 ft
  in shallow water.
