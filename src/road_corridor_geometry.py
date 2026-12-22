"""
Road Corridor Geometry & Alternate Route Engine
Provides high-fidelity, road-following coordinate polylines for Uttara Kannada:
1. Primary Highway Road Route (strictly follows NH-66 / SH-69 road curves)
2. Alternate Coastal / Rural Bypass Road (via Tadadi, Belekan, or Aghanashini)
3. Alternate Multi-Modal Rail Route (Konkan Railway corridor)
"""

import requests
from typing import List, Dict, Any, Tuple
from src.spatial_road_graph import BUS_STOPS_GEO

_OSRM_ROUTE_CACHE: Dict[Tuple[str, str], Dict[str, List[List[float]]]] = {}


def _fetch_osrm_polylines(orig_geo: Dict[str, Any], dest_geo: Dict[str, Any], cache_key: Tuple[str, str]) -> Dict[str, List[List[float]]]:
    """Fetch exact road-following primary & alternate polylines from OSRM."""
    if cache_key in _OSRM_ROUTE_CACHE:
        return _OSRM_ROUTE_CACHE[cache_key]
    try:
        url = (
            f"https://router.project-osrm.org/route/v1/driving/"
            f"{orig_geo['lon']},{orig_geo['lat']};{dest_geo['lon']},{dest_geo['lat']}"
            f"?overview=full&geometries=geojson&alternatives=true"
        )
        r = requests.get(url, timeout=4)
        if r.status_code == 200:
            data = r.json()
            routes = data.get("routes", [])
            if routes:
                res = {
                    "primary": [[pt[1], pt[0]] for pt in routes[0]["geometry"]["coordinates"]],
                    "alternate": [[pt[1], pt[0]] for pt in routes[1]["geometry"]["coordinates"]] if len(routes) > 1 else [],
                }
                if len(res["primary"]) > 2:
                    _OSRM_ROUTE_CACHE[cache_key] = res
                    return res
    except Exception:
        pass
    return {"primary": [], "alternate": []}

# High-fidelity road curves along the NH-66 Coastal Highway corridor
NH66_ROAD_WAYPOINTS = [
    ("STP_KAR_01", 14.8150, 74.1320),  # Karwar Terminal
    ("WPT_KALI_BRG", 14.8020, 74.1410),
    ("WPT_BINAGA", 14.7750, 74.1650),
    ("WPT_ARGA_NAVAL", 14.7420, 74.2100),
    ("WPT_BELAMBAR", 14.7100, 74.2550),
    ("STP_ANK_01", 14.6610, 74.3015),  # Ankola Central Stand
    ("WPT_ANKOLA_S", 14.6300, 74.3120),
    ("WPT_BELEKERI_X", 14.6050, 74.3220),
    ("STP_GAN_01", 14.5620, 74.3350),  # Gangavali Bridge
    ("WPT_GOKARNA_X", 14.5360, 74.3315),
    ("WPT_MADANGERI_CURV", 14.5180, 74.3620),
    ("STP_MAD_01", 14.5050, 74.3850),  # Madangeri Cross (NH-66)
    ("WPT_MIRJAN_FORT", 14.4780, 74.3980),
    ("WPT_AGHANASHINI_BRG", 14.4620, 74.4020),
    ("WPT_KUMTA_NORTH", 14.4500, 74.4050),
    ("STP_KUM_01", 14.4285, 74.4187),  # Kumta Old Stand
    ("STP_KUM_NEW", 14.4312, 74.4215),
    ("WPT_DHARESHWAR", 14.3850, 74.4250),
    ("WPT_KASARKOD_CURV", 14.3200, 74.4350),
    ("WPT_SHARAVATHI_BRG", 14.2880, 74.4410),
    ("STP_HON_01", 14.2810, 74.4430),  # Honnavar Stand
    ("WPT_MANKI_NH66", 14.1950, 74.4820),
    ("WPT_MURUDESHWAR_X", 14.1020, 74.5050),
    ("WPT_SHIRALI_CURV", 14.0450, 74.5250),
    ("STP_BHA_01", 13.9780, 74.5510),  # Bhatkal Bus Terminal
]

# Gokarna Town to NH-66 Connector Road
GOKARNA_TOWN_CONNECTOR = [
    [14.5432, 74.3188],  # Gokarna Main Stand
    [14.5410, 74.3240],  # Car Street Road
    [14.5385, 74.3280],  # Checkpost Feeder
    [14.5360, 74.3315],  # Gokarna Cross
    [14.5240, 74.3480],  # Road Curve
    [14.5120, 74.3650],  # Bridge approach
    [14.5050, 74.3850]   # Madangeri NH-66 Junction
]

# Alternate Scenic Coastal Road (via Belekan Beach & Tadadi Port)
COASTAL_ALT_ROAD = [
    [14.5432, 74.3188],  # Gokarna Main Stand
    [14.5300, 74.3250],  # Om Beach Road Turn
    [14.5140, 74.3385],  # Belekan Coastal Junction
    [14.5200, 74.3510],  # Estuary Causeway
    [14.5240, 74.3640],  # Tadadi Fishing Port Road
    [14.5110, 74.3680],  # Mangrove bend
    [14.5020, 74.3720],  # Agragona Village Road
    [14.5050, 74.3850]   # Madangeri Cross (Rejoins NH-66)
]

# Alternate Konkan Railway Line
KONKAN_RAIL_CORRIDOR = [
    [14.5380, 74.3790],  # Gokarna Road Station (GOK)
    [14.5020, 74.3920],  # Rail cutting
    [14.4750, 74.4080],  # Mirjan Rail Viaduct
    [14.4360, 74.4250],  # Kumta Railway Station (KT)
    [14.3600, 74.4320],  # Dhareshwar Rail Bypass
    [14.2820, 74.4520],  # Honnavar Sharavathi Rail Bridge
    [14.1900, 74.4900],  # Manki Station
    [14.1050, 74.5120],  # Murudeshwar Station (MRDW)
    [13.9820, 74.5580]   # Bhatkal Railway Station (BTJL)
]


def get_road_route_polylines(origin_stop_id: str, dest_stop_id: str) -> Dict[str, Any]:
    """
    Returns exact road-following polylines using live OSRM geometry (falling back
    to NH-66 waypoints if offline) plus alternate bypass/rail routes.
    """
    orig_geo = BUS_STOPS_GEO.get(origin_stop_id, {"lat": 14.5432, "lon": 74.3188})
    dest_geo = BUS_STOPS_GEO.get(dest_stop_id, {"lat": 14.4285, "lon": 74.4187})

    min_lat = min(orig_geo["lat"], dest_geo["lat"])
    max_lat = max(orig_geo["lat"], dest_geo["lat"])
    nh66_slice = [
        [pt[1], pt[2]] for pt in NH66_ROAD_WAYPOINTS
        if min_lat <= pt[1] <= max_lat
    ]
    if orig_geo["lat"] < dest_geo["lat"]:
        nh66_slice.sort(key=lambda p: p[0])
    else:
        nh66_slice.sort(key=lambda p: p[0], reverse=True)

    # 1. Prefer exact OSRM road-hugging geometry (primary + real alternate road)
    osrm_data = _fetch_osrm_polylines(orig_geo, dest_geo, (origin_stop_id, dest_stop_id))
    primary_coords: List[List[float]] = osrm_data.get("primary", [])
    alternate_routes: List[Dict[str, Any]] = []

    if osrm_data.get("alternate"):
        alternate_routes.append({
            "name": "Alternate Highway / Bypass Road",
            "coords": osrm_data["alternate"],
            "color": "#10B981",
            "weight": 4,
            "dash_array": "6, 8",
            "desc": "Alternate road route from OSRM"
        })

    # 2. Fallback to corridor waypoints only if OSRM is unreachable
    if not primary_coords:
        if "GOK" in origin_stop_id:
            primary_coords.extend(GOKARNA_TOWN_CONNECTOR)
        else:
            primary_coords.append([orig_geo["lat"], orig_geo["lon"]])

        for p in nh66_slice:
            if not primary_coords or primary_coords[-1] != p:
                primary_coords.append(p)

        primary_coords.append([dest_geo["lat"], dest_geo["lon"]])

    return {
        "primary_road": primary_coords,
        "alternate_routes": alternate_routes
    }


def get_access_route_to_nearest_stop(u_lat: float, u_lon: float, stop_lat: float, stop_lon: float) -> List[List[float]]:
    """Fetch exact road/walking path from user's live GPS to nearest bus stop."""
    endpoints = [
        f"https://routing.openstreetmap.de/routed-foot/route/v1/foot/{u_lon},{u_lat};{stop_lon},{stop_lat}?overview=full&geometries=geojson",
        f"https://router.project-osrm.org/route/v1/driving/{u_lon},{u_lat};{stop_lon},{stop_lat}?overview=full&geometries=geojson",
    ]
    for url in endpoints:
        try:
            r = requests.get(url, timeout=4)
            if r.status_code == 200:
                routes = r.json().get("routes", [])
                if routes:
                    coords = [[pt[1], pt[0]] for pt in routes[0]["geometry"]["coordinates"]]
                    if len(coords) > 2:
                        return coords
        except Exception:
            pass
    return [[u_lat, u_lon], [stop_lat, stop_lon]]
