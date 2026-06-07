## blue-ridge-adventure


### Overview

blue-ridge-adventure is a web map of a challenging weekend-long offroad route in Virginia's blue ridge. 

blue-ridge-adventure contains two top level folders:
- data fetching
    - sources.py
        - class based configuration for the following datasets:
        - Campgrounds and wineries (fetch with overpass)
        - USFS MVUM https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_MVUM_01/MapServer
        - stretch goal: waterbodies and waterways
    - pipelines:
        - fetch_overpass.py
           - a data pipeline biult to extract data from the OSM Overpass API. Built using the `requests` library

        - fetch_mapserver.py
          - a data pipeline built to extract data from ESRI mapservers. Built using the tooling from `fetch_and_process.py`, however do not import those, copy them here since this is a separate repository.
        - va_blue_ridge_route.gpx
           - this is the base route that everything else is based on. I want to use the bounding box of this data plus 5 miles to pull campgrounds for overpass.

        both pipelines fetch the data, transform it to a geodataframe, and then export it to geojson. the blue_ridge.gpx file is also 
- app
- `app` is a plain JS application that uses OpenLayers to display a map component and the GeoJSON datasets fetched by the pipeline. The app is built with `vite` and can currently only run on localhost.
https://github.com/openlayers/ol-vite


---
### Project Structure
```
.
├── README.md
├── app
│   ├── data
│   ├── index.html
│   ├── main.js
│   ├── package-lock.json
│   ├── package.json
│   ├── style.css
│   └── vite.config.js
└── data_fetching
    ├── fetch_mapserver.py
    ├── fetch_overpass.py
    ├── requirements.txt
    ├── sources.py
    ├── utils.py
    └── va_blue_ridge_route.gpx
```

This project is divided into two main components: `data_fetching` and `app`. 

`data_fetching` contains a simple Python data extraction and transformation pipeline that is built to fetch publicly available data from ESRI. The pipeline makes a single request to a featureserver, loads that data to a geodataframe, validates the geometry, reprojects it, configures the fields for display, and exports to GeoJSON.

The data sources to be fetched are configured in `/data_fetching/sources.py`, where new Featureservers to fetch from can be added by creating a new instance of `DataSource` and adding it to the list of `data_sources` that the pipeline.


---
### Dependencies and setup
Dependencies are pretty minimal. To run the data pipeline, you'll need a recent Python installation and geopandas in your environment. On the app side, you'll need to have node.js > v20.0.0 installed.

#### Installation
1. If geopandas is not installed in your python environment already, the simplest way to do it is: `pip install geopandas` from your terminal with your desired Python environment active. Alternatively, run `pip install -r requirements.txt`.

2. To Install the app dependencies, run `npm install` from `/app/`

#### Usage
1. To run the data pipeline, run `python data_fetching/fetch_and_process.py` from the repo root. The data pipeline will output two files:
`virginia_public_lands.geojson` and `vsp_deer_areas.geojson` into the `/app/` folder where the app can access them. Note that the two files are already committed to the project and that rerunning the pipeline is configured to overwrite them.

2. To run the app, run `npm start` from the `/app/` directory. The development server is available at  http://localhost:5173

---

### Stretch adds:
- Incorporating slope data
- adding trail statuses from https://usoffroad.org/us-trails.php


### misc TODOS:
- add picture of app to readme
- add claude.md
- refine readme
- refresh `tree` when done
- update requirements.txt
- add section on AI usage

---
