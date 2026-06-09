import logging
from pathlib import Path

import geopandas as gpd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_route_bbox_with_buffer(
    gpx_path: Path,
    buffer_dist_miles: float
) -> tuple[float, float, float, float]:
    """Read a GPX track, buffer it, and return a WGS84 bounding box.

    Returns:
        (south, west, north, east) in WGS84 degrees
    """
    route_gdf = gpd.read_file(gpx_path, layer="tracks")
    if route_gdf.crs != 3857:
        route_gdf = route_gdf.to_crs(epsg=3857)
    buffer_dist_meters = buffer_dist_miles * 1609.34
    buffered_route = route_gdf.buffer(buffer_dist_meters)
    buffered_route_4326 = gpd.GeoSeries(buffered_route, crs=3857).to_crs(4326)
    west, south, east, north = buffered_route_4326.total_bounds
    return (south, west, north, east)


def validate_and_reproject(
    feature_gdf: gpd.GeoDataFrame, to_crs: int = 4326
) -> gpd.GeoDataFrame:
    """Attempts to fix invalid geometries using make_valid.

    Reprojects gdf to EPSG:4326 if it is not set to that CRS already.

    Args:
    ----
    features_gdf: GeoDataFrame:
        Input geodataframes containing unprocessed data from a source server
    to_crs: int = 4326:
        CRS to project to

    Returns:
    ----
    GeoDataFrame:
        Reprojected output data with invalid geometry corrected or removed.
    """

    if not all(feature_gdf.geometry.is_valid):
        logger.info("Invalid features found, attempting to fix..")
        feature_gdf = feature_gdf[feature_gdf.geometry.notna()].copy()
        feature_gdf["geometry"] = feature_gdf.geometry.make_valid()

        if not all(feature_gdf.geometry.is_valid):
            logger.warning("Invalid features remaining")
        else:
            logger.info("All invalid geometries fixed or removed")

    if to_crs and feature_gdf.crs != to_crs:
        logger.info(
            f"Feature CRS: {feature_gdf.crs} not equal to "
            f"Desired CRS: {to_crs}, reprojecting..."
        )
        feature_gdf = feature_gdf.to_crs(to_crs)

    # explode geoms to handle mixed geometry types.
    feature_gdf = feature_gdf.explode(index_parts=False).reset_index(drop=True)

    return feature_gdf


def export_to_geojson(
    features_gdf: gpd.GeoDataFrame,
    file_name: str,
    file_dir: str,
    overwrite: bool = True,
):
    """Exports a geodataframe to a geojson file.
    
    currently unused in the pipeline but useful for validating
    individual files while debugging.
    """
    out_file = Path(__file__).parent.parent.parent / file_dir / f"{file_name}.geojson"
    logger.info(f"Exporting features gdf to file: {out_file}")
    if out_file.exists() and overwrite is True:
        logger.warning(f"File at location {out_file} already exists, overwriting!")

    features_gdf.to_file(out_file, driver="GeoJSON", overwrite=overwrite)
    logger.info(f"File: {file_name} exported!")