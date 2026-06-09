## blue-ridge-adventure
![](blue_ridge_adventure.png)
### Overview
blue-ridge-adventure is a multimodal offroad route in Virginia's Blue Ridge intended to be completed over the course of multiple days. The route is 146 miles long with 17k feet of elevation gain. The route starts at the popular [Sherando Lake Recreation Area](https://www.fs.usda.gov/r08/gwj/recreation/sherando-lake-recreation-area) campground and primarily follows US Forest Service Roads and OHV trails in the George Washington and Jefferson National Forest for the first 90 miles. The remaining miles loop back to the start via the [Blue Ridge Parkway](https://www.blueridgeparkway.org/). The route was built with both offroad cycling and offroad vehicles in mind - the entire route can be completed with either.

In general, the route provides ample possibilities for dispersed camping, but several campgrounds along and near the route are highlighted on the map. Finally, Virginia's Blue Ridge is wine country, so wineries within 10 miles of the route are also highlighted as well that could serve as a place to start or end the trip.

---
### Project Structure
```
.

├── CLAUDE.md
├── README.md
├── blue_ridge_adventure.png
└── data_fetching
    ├── bin
    │   ├── __init__.py
    │   └── fetch_and_process.py
    ├── data
    │   ├── blue_ridge_adventure.gpkg
    │   ├── va_blue_ridge_route.gpx
    ├── requirements.txt
    ├── sources.py
    ├── src
    │   ├── __init__.py
    │   ├── fetch_mapserver.py
    │   ├── fetch_overpass.py
    │   ├── route.py
    │   └── utils.py
    └── styles
        ├── campgrounds.qml
        ├── route.qml
        ├── route_markers_10mi.qml
        ├── usfs_mvum.qml
        └── wineries.qml
```

This project contains three simple Python data pipelines used to fetch data from the following data sources:
- USFS Motor Vehicle Use Map (MVUM) for the area covering the route, fetched from one of USFS' ESRI web services: https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_MVUM_01/MapServer. Note that there are several mismatches between the OSM-based .gpx route and the MVUM. For now, I am sticking with the OSM-based route, but investigating the differences and determining the more accurate source / conflating them would be an important follow up step.
- OpenStreetMap data for campgrounds and wineries nearby the route, fetched via the [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API)
- The route itself is a .gpx track exported from Ride With GPS. The route was hand-built while referencing an OSM basemap. 

`data_fetching` contains the three pipelines that fetch and/or process data from for the three sources above, which can be run together with  `python data/fetching/bin/fetch_and_process.py`. The pipeline fetches data for the USFS MVUMs and OSM layers, creates mile markers from the route, loads each into a geodataframe, validates the geodataframes, and exports it to a geopackage which can be loaded into QGIS for display. 

The data sources to be fetched are configured in `/data_fetching/sources.py`, where new Mapserver/Overpass sources can quickly be added by adding a new instance of the corresponding dataclass and adding it to `overpass_sources` or `mapserver_sources`.

Finally, the `data_fetching/styles` folder contains QML files that were created by hand in QGIS to style the fetched data in QGIS or wherever is desired. 


---
### Dependencies and setup
Dependencies are pretty minimal. To run the data pipelines, you'll need a Python environment. This is typically easiest done with a virtual environment (conda, uv, poetry, venv, etc.).

To install the Python dependencies, run `pip install -r requirements.txt` from `/data_fetching/` with your Python environment of choice active.

---

### Usage
1. To run the data pipeline, run `python data_fetchingbin/fetch_and_process.py` from the repo root. The data pipeline will output a single geopackage: `blue_ridge_adventure.gpkg` into the `data_fetching/data/` folder

---

### Potential next steps
This project is definitely still rough around the edges and could use much refinement, and there are plenty of things left to do if I had more time! Ideally this would be displayed as a web application, but I tried to keep this project scoped to the given time box.

TODOS:
- Take the time to create a prettier map in QGIS!
- create styles programmatically and/or wrap into the GPKG.
- Adding a web application
- Incorporating new datasets:
    - contours
    - waterways
    - trail statuses from https://usoffroad.org/us-trails.php
- Adding tests
- Conflation between OSM-based route track and MVUM

---

### A note on AI usage
This project was built with the assistance of Claude Code. The project was instantiated by writing a stub of the `Project Structure` section of this readme, stubbing out the overall code patterns (using `@dataclass` to declare data sources for instance) and architecture by hand. The patterns used here are ones I use frequently, and I also provided examples of that work. From there, iterated primarily at the function or file level with Claude and hand edited outputs as needed. For me, using Claude this way has been a good balance: I'm able to iterate extremely quickly on ideas, but I'm still following code patterns that are common for me and maintain a full understanding of Claude's outputs. 
