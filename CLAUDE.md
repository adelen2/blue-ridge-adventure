# blue-ridge-adventure

Web map of a weekend offroad route in Virginia's Blue Ridge. Data pipelines live in `data_fetching/`.

## Running the pipelines

Run from anywhere — the entry point injects its own path:

```bash
python data_fetching/bin/fetch_and_process.py
```

Output is written to `data_fetching/data/blue_ridge_adventure.gpkg`.

## Project structure

```
data_fetching/
  sources.py          # dataclass config for all data sources
  requirements.txt
  bin/
    fetch_and_process.py  # entry point — runs all pipelines, builds GPKG
  src/
    utils.py          # shared: get_route_bbox_with_buffer, validate_and_reproject, export_to_geojson
    fetch_overpass.py # OSM Overpass pipeline (campgrounds, wineries)
    fetch_mapserver.py# ESRI MapServer pipeline (USFS MVUM roads)
    route.py          # GPX route marker generator
  data/               # GPKG output and GPX source file (va_blue_ridge_route.gpx)
  styles/             # SLD style files (QGIS-compatible)
    route.sld
    usfs_mvum.sld
```

## Architecture

**Bbox**: all pipelines share a single spatial filter — a 10-mile buffer around `va_blue_ridge_route.gpx`, computed by `get_route_bbox_with_buffer()` in `src/utils.py`. The bbox tuple convention throughout is `(south, west, north, east)`.

**Pipeline API**: each `src/` module exposes a `run_*(gpx_path)` function that takes the GPX path and returns `list[tuple[str, gpd.GeoDataFrame]]` — a list of `(layer_name, gdf)` pairs. `fetch_and_process.py` collects all pairs, validates them, and writes them as named layers to the GPKG.

**`src/` is a package**: import pipeline modules via `from src.X import Y`. The `src/*.py` files are not run directly — only `bin/fetch_and_process.py` is the entry point.

**`validate_and_reproject`** (`src/utils.py`): takes a single GDF, fixes invalid geometries with `make_valid`, reprojects to EPSG:4326, and calls `.explode()` to normalize mixed geometry types for QGIS compatibility. Call this on every GDF before writing.

**Adding a new Overpass source**: instantiate `OverpassSource` in `sources.py` and append to `overpass_sources`. Each `osm_tags` entry is a `{key: value}` dict; one `node[...]` statement is emitted per entry. The layer name in the GPKG comes from `out_file_name`.

**Adding a new MapServer source**: instantiate `MapServerSource` in `sources.py` and append to `mapserver_sources`. Set `layer_id` to the correct layer index (MVUM uses layer 1, not 0). The layer name in the GPKG comes from `out_file_name`.

**Shared utilities** (`src/utils.py`): do not duplicate `validate_and_reproject` or `export_to_geojson` in pipeline files — import from there.

## Dependencies

```bash
pip install -r requirements.txt
```

Requires `pyogrio` for reliable multi-layer GPKG writes (included in `requirements.txt`).
