import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import geopandas as gpd

from src.fetch_mapserver import run_mapserver
from src.fetch_overpass import run_overpass
from src.route import run_route
from src.utils import validate_and_reproject
from sources import route

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

EXPORT_PATH = Path(__file__).parent.parent / 'data' / 'blue_ridge_adventure.gpkg'


def build_geopackage(gdfs: list[tuple[str, gpd.GeoDataFrame]]) -> None:
    if EXPORT_PATH.exists():
        EXPORT_PATH.unlink()
    for name, gdf in gdfs:
        gdf.to_file(EXPORT_PATH, layer=name)
    logger.info(f"GeoPackage written to {EXPORT_PATH}")


if __name__ == "__main__":
    gpx_path = Path(__file__).parent.parent / route.gpx_file
    gdfs = run_route(gpx_path)
    gdfs += run_overpass(gpx_path)
    gdfs += run_mapserver(gpx_path)
    gdfs = [(name, validate_and_reproject(gdf)) for name, gdf in gdfs]
    build_geopackage(gdfs)
