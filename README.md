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
- **Map layers:** current, wind at 10 m and 80 m, wind shear, upwind and downwind speed over ground, route cost and excursion gain.
- **Routing:** the fastest route for each leg by isochrones, and Monte Carlo races through different starting winds and random wind shifts.
- **A one-page PDF** of the twelve courses with the GFS and HRRR forecast for the race days.

---

## How the data sources are merged

![Pipeline: four groups of public sources are processed and merged into one time-indexed field of depth, current and wind, which drives the planning tools](media/pipeline.svg)

Every source is public: NOAA, NWS, the University of Washington and ORC. The work was turning them into one consistent field you could ask "what's the depth, current and wind here, at this time?", for any point on the race area.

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
- **UW WRF (1.33 km):** the University of Washington runs a high-resolution model of Puget Sound, the most local wind forecast available, but it's published only as map images on a webpage, not as data. I scraped the maps and digitised them back into numbers: each image georeferenced to the chart, wind speed and direction decoded from the pixels, and resampled onto a 44 × 102 grid over the race area for every forecast frame. Spot checks against the source maps came out within about ±2.5 kn and ±10°. It's available in the plotter as a wind-model option next to HRRR.
- **Scoring the sources:** I scored each one against every station with wind in the chart area (`scripts/source_eval.py`): HRRR at different lead times, an average of recent HRRR runs, GFS as is, and GFS with a shoreline and terrain model on top. HRRR scored best, so it's the default wind; past the end of the HRRR run, the plotter switches to the hourly NWS forecast.
- **What-if control:** turns and scales the forecast field, to see how the picture changes if the real wind differs from the forecast.

### Boat and course
- **J/105 polar** from a 2026 ORC certificate: boat speed at each wind speed and angle, plus best upwind and downwind angles.
- **Mark positions** transcribed from the sailing instructions, Appendix A.

The merge happens on a common grid and clock. Boat speed comes from the wind *relative to the water*, so a foul current changes the apparent wind as well as the speed over ground.

---

## Routing: isochrones and the planning tools

<img src="media/current.jpg" width="49%" alt="Current speed layer with current arrows"> <img src="media/wind.jpg" width="49%" alt="HRRR 10 m wind layer">

*Current speed and the HRRR 10 m wind.*

<img src="media/beat_3treepoint.jpg" width="49%" alt="Course 11, West Point to 3 Tree Point: 13 tacks on the upwind SOG map"> <img src="media/run_scatchet.jpg" width="49%" alt="Course 10, West Point to Scatchet Head: 11 gybes on the downwind SOG map">

*Left: course 11's beat from West Point to 3 Tree Point on the upwind speed-over-ground map. Into a 17 kn southerly, the fastest route works 13 tacks to stay in the fastest water along the east side of the Sound: 16.2 nm sailed for 13.0 nm straight, 2 h 32 m. Right: course 10's run from West Point to Scatchet Head on the downwind map. Eleven gybes keep the boat in the bright band of wind and favourable current, 1 h 41 m for 14.8 nm. Brighter is faster, and the numbers on the route are minutes.*

**Isochrone routing** is how offshore routing software such as Expedition, PredictWind and qtVlm plans a passage. From the start, work out everywhere the boat could be after one time step on every heading. Keep only the outer edge, the isochrone, and step again from it until you reach the mark. Tracing back through the steps gives the fastest route.

Those tools are built for ocean passages with a single weather file. This race is a short inshore course where the current changes across the course and over the hour, so I wrote my own router for the merged field:
- **Physics:** boat speed from the J/105 polar in the water-relative wind, plus the current, at every step.
- **Constraints:** land and water under 15 ft are walls, and so are obstruction lines. Legs run to the next rounded mark.
- **Manoeuvres:** each tack or gybe costs 6 seconds, so the router doesn't zig-zag for tiny gains.
- **Wind uncertainty:**
  - Shifts are modelled as a random, damped oscillation (±6° by default).
  - The router can plan through one shift pattern, or run **Monte Carlo races** (100 by default) to see which side of the course wins most often.
  - A **27-wind sweep** reruns the routing for 27 different winds.
- **Route cost and forced via points:** the time lost by going anywhere other than the fastest route. You can click points the route must pass and see the cost of each one.

![Course 8, Scatchet Head to the finish: the fastest route crosses to the Kingston shore and back, 5 tacks](media/beat_scatchet.jpg)
*Course 8's 13 nm beat home from Scatchet Head. Instead of short-tacking the rhumb line, the router takes long boards: across to the west shore first, then back, in 5 tacks. 16.2 nm sailed, 2 h 33 m.*

### Simulating many starts

Course 1's windward mark is set upwind on the day, so I ran its first leg (start to windward mark, with the forecast current) under many different starting conditions.

**27 steady winds:** the forecast direction ±20° in 5° steps, at 80%, 100% and 120% of the forecast strength. The fastest route went right of the straight line in 20 of the 27 and opened on port in 20. It only flipped to starboard-first, left side, when the wind veered 10° or more.

![Fastest route for 27 different starting winds](media/mc_winds.jpg)

**100 races through random shifts:** each race draws its own shift pattern (about ±6°, turning over roughly every 8 minutes) around the same forecast. Then each opening plan is scored against the winner. Winners opened on port 57% of the time, and the winning time was 7:36–7:56. Holding the first board for 10 minutes lost least on average (11 s behind the winner), and tacking on every small header was the worst plan, 45–49 s behind.

![Monte Carlo results: opening plans ranked by average time behind the winner](media/mc_plans.jpg)

The takeaway for a leg like this: the current makes the right side pay in most winds, and holding a board beats chasing small shifts.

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
