import logging
from pathlib import Path

import geopandas as gpd
import overpass

from sources import ROUTE_GPX, ROUTE_BUFFER_MILES, overpass_sources
from utils import export_to_geojson, get_route_bbox_with_buffer, validate_and_reproject

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def build_overpass_query(bbox: tuple, osm_tags: list[dict]) -> str:
    """Build an Overpass QL union statement for the given bbox and tag filters."""
    south, west, north, east = bbox
    bbox_str = f"{south},{west},{north},{east}"

    statements = []
    for tag_dict in osm_tags:
        for key, value in tag_dict.items():
            statements.append(f'node["{key}"="{value}"]({bbox_str})')

    return "(" + ";".join(statements) + ";)"


def fetch_from_overpass(query: str, source_name: str) -> gpd.GeoDataFrame:
    """Execute an Overpass query and return results as a GeoDataFrame."""
    api = overpass.API()
    try:
        logger.info(f"Fetching data from Overpass for: {source_name}")
        response = api.get(query, verbosity="geom")
    except Exception as e:
        logger.error(f"Failed to fetch from Overpass for: {source_name}")
        raise e

    features = response["features"]
    logger.info(f"Fetched {len(features)} features for: {source_name}")
    feats_gdf = gpd.GeoDataFrame.from_features(features, crs=4326)
    return feats_gdf


if __name__ == "__main__":
    gpx_path = Path(__file__).parent / ROUTE_GPX
    bbox = get_route_bbox_with_buffer(gpx_path, ROUTE_BUFFER_MILES)

    for source in overpass_sources:
        query = build_overpass_query(bbox, source.osm_tags)
        gdf = fetch_from_overpass(query, source.name)
        gdf = validate_and_reproject(gdf)
        export_to_geojson(gdf, source.out_file_name, source.out_dir)
