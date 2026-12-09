# PNWIOR Course Plotter

Quinn Brighton · Brown Sailing

I drove Brown's J/105 at the **2026 Pacific Northwest Intercollegiate Offshore Regatta** (Puget Sound, 13–15 November 2026), and built this planning tool to prepare our team for it. It merges NOAA charts, depth, tidal currents, the Salish Sea ocean model and several wind forecasts into a single time-indexed picture of the race area. It then routes all twelve courses through that picture with an isochrone search.

**[Open the live plotter →](https://datadrivensailing.com/pnwior/)**

<img src="media/driving.jpg" width="49%" alt="Quinn driving Brown's J/105 at PNWIOR 2026"> <img src="media/team_win.jpg" width="49%" alt="Brown Sailing at the PNWIOR 2026 awards">

*Left: me driving, 14 November. Right: the Brown team at the awards.*

The local teams sail this water all year, and home-field advantage at a venue like this is huge. This was how we closed the gap. In the weeks before the regatta we used it to learn the venue: how the current moves around the race area, what a mix of hyperlocal and regional forecasts was saying, and what the routing said for a J/105 in those conditions. It was a preparation tool, not something we raced with, and it meant we went into each race with a picture of the venue that gave us confidence in our decisions on the water.

---

## What it does

![The plotter: course 5 with the route cost layer, current arrows, the fastest route and the VMG centreline](media/plotter.jpg)

- **All 12 courses** from the sailing instructions on a NOAA chart, routed around land and water under 15 ft.
- **A time bar** across the regatta days in 15-minute steps. Current, wind and every derived map update together.
- **11 map layers:** current, wind at 10 m and 80 m, wind shear, upwind and downwind speed over ground, route cost, excursion gain, tack heatmap and tack rule.
- **Routing:** the fastest route for each leg by isochrones, Monte Carlo races through random wind shifts, and a tack rule from stochastic dynamic programming.
- **A one-page PDF** of the twelve courses with the GFS and HRRR forecast for the race days.

---

## How the data sources are merged

![Pipeline: four groups of public sources are processed and merged into one time-indexed field of depth, current and wind, which drives the planning tools](media/pipeline.svg)

Every source is public NOAA, NWS or ORC data. The work was turning them into one consistent field you could ask "what's the depth, current and wind here, at this time?", for any point on the race area.

### Chart and depth
- **NOAA ENC chart cells:** extracted land, shoal areas, buoys, lights, hazards and traffic lanes.
- **NOAA NCEI 1-arc-second elevation model:** resampled to a 30 m depth grid in feet at MLLW, and matched to the chart's soundings to about ±2 ft in shallow water. This sets the 15 ft keep-out used by every route.

### Currents
- **NOAA CO-OPS predictions** at 15 current stations, half-hourly over the race window.
- **NOAA Salish Sea model (SSCOFS):** two weeks of hourly surface-current nowcasts over 43,528 model cells in the race area.
- **The fit:** I compressed the model's tidal response into 12 spatial patterns driven by the predictions at four reference stations, with time lags. The result is a current map for any minute, including race days beyond the model's forecast range. It explains about three quarters of the model's variation, and the comparison against simpler fits is in `scripts/field_eval.py`.
- **The live forecast:** when a new SSCOFS run is out, it's stored as a correction to that tidal fit. Hours the model covers show its own current lines and wind-driven flow, and later hours fall back to the tidal estimate.

### Wind
- **NOAA HRRR (3 km, hourly):** the newest 48-hour run, at 10 m and 80 m. The difference between them gives shear speed and angle.
- **NOAA GFS (0.25°)** and the **NWS hourly forecast**, used beyond HRRR's range.
- **Scoring the sources:** I scored each one against every station with wind in the chart area (`scripts/source_eval.py`): HRRR at different lead times, an average of recent HRRR runs, GFS as is, and GFS with a shoreline and terrain model on top. HRRR scored best, so it's the default wind; past the end of the HRRR run, the plotter switches to the hourly NWS forecast.
- **What-if control:** turns and scales the forecast field, to see how the picture changes if the real wind differs from the forecast.

### Boat and course
- **J/105 polar** from a 2026 ORC certificate: boat speed at each wind speed and angle, plus best upwind and downwind angles.
- **Mark positions** transcribed from the sailing instructions, Appendix A.

The merge happens on a common grid and clock. Boat speed comes from the wind *relative to the water*, so a foul current changes the apparent wind as well as the speed over ground.

---

## Routing: isochrones and the planning tools

<img src="media/current.jpg" width="49%" alt="Current speed layer with current arrows"> <img src="media/wind.jpg" width="49%" alt="HRRR 10 m wind layer">
<img src="media/tackrule.jpg" width="49%" alt="Tack rule layer from stochastic dynamic programming"> <img src="media/routecost.jpg" width="49%" alt="Route cost layer: time lost by sailing through each point">

*Top: current speed and the HRRR 10 m wind. Bottom: the tack rule, and route cost (time lost by sailing through each point compared with the fastest route).*

**Isochrone routing** is how offshore routing software such as Expedition, PredictWind and qtVlm plans a passage. From the start, work out everywhere the boat could be after one time step on every heading. Keep only the outer edge, the isochrone, and step again from it until you reach the mark. Tracing back through the steps gives the fastest route.

Those tools are built for ocean passages with a single weather file. This race is a short inshore course where the current changes across the course and over the hour, so I wrote my own router for the merged field:
- **Physics:** boat speed from the J/105 polar in the water-relative wind, plus the current, at every step.
- **Constraints:** land and water under 15 ft are walls, and so are obstruction lines. Legs run to the next rounded mark.
- **Manoeuvres:** each tack or gybe costs 6 seconds, so the router doesn't zig-zag for tiny gains.
- **Wind uncertainty:**
  - Shifts are modelled as a random, damped oscillation (±6° by default).
  - The router can plan through one shift pattern, or run **Monte Carlo races** (100 by default) to see which side of the course wins most often.
  - A **27-wind sweep** reruns the routing for 27 different winds.
- **Tack rule:** a policy from **stochastic dynamic programming**. For each place, board and wind shift, it says whether to tack. A Monte Carlo boat follows it so you can check it against the routed tracks.
- **Route cost and forced via points:** the time lost by going anywhere other than the fastest route. You can click points the route must pass and see the cost of each one.

The goal was intuition, not a route to follow: knowing before the regatta where the current turns first, which shores pay in which tide, and how big a shift has to be before it's worth tacking for.

![One-page PDF: the twelve courses and the GFS/HRRR forecast for the regatta days](media/pdf_page.jpg)

---

## Running it

- **Live:** https://datadrivensailing.com/pnwior/
- **Locally:** serve the `site/pnwior/` folder over HTTP (for example `python3 -m http.server`) and open `index.html`. Opened straight from disk, the browser blocks the data files.
- **Refresh the forecast and rebuild:** `python3 scripts/update.py --day0 2026-11-13 --days 3`
- **Data sources, script order and known limits:** [docs/DATA_AND_SCRIPTS.md](docs/DATA_AND_SCRIPTS.md)

**Stack:** Python (NumPy, SciPy, scikit-image, eccodes for GRIB), JavaScript/SVG for the plotter, Playwright for the PDF, and NOAA CO-OPS, NWS, HRRR, GFS and SSCOFS data.

*A planning aid, not for navigation. Photos © 2026 Stephen R. Cloutier.*
