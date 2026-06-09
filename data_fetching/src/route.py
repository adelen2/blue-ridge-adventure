import logging
from pathlib import Path

import geopandas as gpd

from sources import route

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_route_markers(
    gpx_path: Path,
    interval_miles: float,
) -> gpd.GeoDataFrame:
    """Interpolate points at regular intervals along the GPX route.

    Args:
    ----
    gpx_path: Path
        Path to the GPX file.
    interval_miles: float
        Distance between markers in miles.

    Returns:
    ----
    GeoDataFrame:
        Point features with a distance_miles property.
    """
    route_gdf = gpd.read_file(gpx_path, layer="tracks")
    line = route_gdf.to_crs(epsg=3857).geometry.iloc[0]

    interval_meters = interval_miles * 1609.34
    records = []
    d = 0.0
    while d <= line.length:
        records.append({
            "geometry": line.interpolate(d),
            "distance_miles": round(d / 1609.34, 2),
        })
        d += interval_meters

    gdf = gpd.GeoDataFrame(records, crs=3857).to_crs(4326)
    logger.info(f"Generated {len(gdf)} markers at {interval_miles}-mile intervals")
    return gdf


def run_route(gpx_path: Path) -> list[tuple[str, gpd.GeoDataFrame]]:
    gdfs = []
    for interval in route.marker_intervals:
        gdfs.append((f"route_markers_{interval}mi", generate_route_markers(gpx_path, interval)))
    return gdfs
