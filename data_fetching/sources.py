from dataclasses import dataclass

@dataclass
class RouteSource:
    gpx_file: str
    buffer_miles: float
    marker_intervals: list[int]
    out_dir: str = "app/data"


@dataclass
class OverpassSource:
    name: str
    osm_tags: list[dict]
    out_file_name: str
    out_dir: str = "app/data"


@dataclass
class MapServerSource:
    name: str
    url: str
    layer_id: int
    out_file_name: str
    field_mapping: dict
    feature_query: str = "1=1"
    out_dir: str = "app/data"


campgrounds = OverpassSource(
    name="campgrounds",
    osm_tags=[{"tourism": "camp_site"}, {"amenity": "camping"}],
    out_file_name="campgrounds",
)

wineries = OverpassSource(
    name="wineries",
    osm_tags=[{"craft": "winery"}, {"amenity": "winery"}],
    out_file_name="wineries",
)

usfs_mvum = MapServerSource(
    name="USFS MVUM Roads",
    url="https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_MVUM_01/MapServer",
    layer_id=1,
    out_file_name="usfs_mvum",
    field_mapping={"geometry": "geometry"},
)

route = RouteSource(
    gpx_file="data/va_blue_ridge_route.gpx",
    buffer_miles=10,
    marker_intervals=[3, 10],
)

overpass_sources = [campgrounds, wineries]
mapserver_sources = [usfs_mvum]
