import json
import logging
from pathlib import Path
import requests

import geopandas as gpd

from sources import ROUTE_GPX, ROUTE_BUFFER_MILES, mapserver_sources
from utils import export_to_geojson, get_route_bbox_with_buffer, validate_and_reproject

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_features_from_mapserver(
    source_url: str,
    layer_id: int,
    source_name: str,
    source_query: str,
    bbox: tuple[float, float, float, float],
) -> gpd.GeoDataFrame:
    """Fetch features from a MapServer layer as geojson and load to gdf.

    Args:
    ----
    source_url: str
        Base URL of the MapServer (without layer id).
    layer_id: int
        Layer index within the MapServer.
    source_name: str
        Name to refer to the source layer.
    source_query: str
        WHERE clause to filter features. Use "1=1" to fetch all.
    bbox: tuple
        Spatial filter as (south, west, north, east) in WGS84 degrees.

    Returns:
    ----
    GeoDataFrame:
        gdf containing features fetched from the server.
    """
    south, west, north, east = bbox
    query_url = f"{source_url}/{layer_id}/query"
    query_params = {
        "where": source_query,
        "f": "geojson",
        "outFields": "*",
        "geometry": f"{west},{south},{east},{north}", # TODO: might be able to simplify how bbox is used
        "geometryType": "esriGeometryEnvelope",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "returnGeometry": "true",
        "outSR": 4326,
    }

    try:
        logger.info(f"Fetching data from source: {source_name}")
        res = requests.get(query_url, params=query_params)
        res_json = json.loads(res.content)
        features = res_json["features"]
        logger.info(f"Fetched {len(features)} features from source")
    except Exception as e:
        logger.error(f"Failed to fetch features from source: {source_name}")
        raise e

    features_gdf = gpd.GeoDataFrame.from_features(features, crs=query_params['outSR'])
    return features_gdf


def drop_and_rename_fields(features_gdf, field_map) -> gpd.GeoDataFrame:
    """Drops and renames fields from the source using source.field_mapping

    Note all fields not contained in the mapping are dropped.

    Args:
    ----
    features_gdf: GeoDataFrame
        Input geodataframe containing all original fields from source
    field_map: dict
        Field map object containing pairs of old_name:new_name to map with.

    Returns:
    ----
    GeoDataFrame:
        Output geodataframe with fields removed and renamed.
    """
    features_gdf = features_gdf[list(field_map.keys())]
    features_gdf.rename(columns=field_map, inplace=True)

    return features_gdf


if __name__ == "__main__":
    gpx_path = Path(__file__).parent / ROUTE_GPX
    bbox = get_route_bbox_with_buffer(gpx_path, ROUTE_BUFFER_MILES)

    for source in mapserver_sources:
        features = fetch_features_from_mapserver(
            source.url, source.layer_id, source.name, source.feature_query, bbox
        )
        validated_gdf = validate_and_reproject(features)
        processed_gdf = drop_and_rename_fields(validated_gdf, source.field_mapping)
        export_to_geojson(processed_gdf, source.out_file_name, source.out_dir)
