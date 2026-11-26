import requests
import os
import math
import polyline
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def haversine_distance(pt1, pt2):
    """Calculate the great-circle distance in meters between two points
    on the earth (specified in decimal degrees).
    """
    lat1, lon1 = pt1
    lat2, lon2 = pt2
    R = 6371e3

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2) * math.sin(delta_phi / 2) + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2) * math.sin(delta_lambda / 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c

OSRM_URL = os.environ.get('OSRM_URL', 'http://localhost:5000').rstrip('/')

_session = None

def _get_session():
    global _session
    if _session is not None:
        return _session

    s = requests.Session()
    s.headers["Connection"] = "close"
    retries = Retry(
        total=int(os.environ.get('OSRM_MAX_RETRIES', '5')),
        backoff_factor=float(os.environ.get('OSRM_BACKOFF_FACTOR', '1.0')),
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"],
        raise_on_status=False
    )
    adapter = HTTPAdapter(max_retries=retries)
    s.mount('http://', adapter)
    s.mount('https://', adapter)
    _session = s
    return _session

def as_lonlat(pt):
    """Convert (lat, lon) -> (lon, lat)"""
    lat, lon = pt
    return lon, lat

def as_latlon(pt):
    """Convert (lon, lat) -> (lat, lon)"""
    lon, lat = pt
    return lat, lon


_osrm_cache = {}

def clear_osrm_cache():
    """Clear the OSRM cache."""
    global _osrm_cache
    _osrm_cache = {}

def get_route_details(start_coords, waypoints):
    """Return routing information for start_coords -> waypoints.

    If the environment variable ``USE_EUCLIDEAN`` is set to ``1`` the route is
    computed using simple Euclidean distance with constant speed given by the
    ``METERS_PER_MINUTE`` environment variable (default 320).  Otherwise the
    route is requested from the OSRM server at ``OSRM_URL``
    (default ``http://localhost:5000``).
    """

    use_euclidean = os.environ.get('USE_EUCLIDEAN') == '1'

    cache_key = (use_euclidean, start_coords) + tuple(waypoints)
    if cache_key in _osrm_cache:
        return _osrm_cache[cache_key]

    if use_euclidean:
        speed = float(os.environ.get("METERS_PER_MINUTE", 320))
        coords = [start_coords] + waypoints
        distance = 0.0
        legs = []
        for a, b in zip(coords[:-1], coords[1:]):
            seg = haversine_distance(a, b)
            distance += seg
            leg_duration = (seg / speed) * 60.0
            legs.append({"duration": leg_duration, "distance": seg, "steps": [{"maneuver": {"location": (b[1], b[0])}}]})
        duration_sec = (distance / speed) * 60.0
        geometry = polyline.encode(coords)
        result = {"distance": distance, "duration": duration_sec, "geometry": geometry, "legs": legs, "routing_source": "euclidean"}
        _osrm_cache[cache_key] = result
        return result

    points = [start_coords] + waypoints
    coordinates = ";".join(
        f"{lon},{lat}" for lon, lat in map(as_lonlat, points)
    )
    url = f"{OSRM_URL}/route/v1/driving/{coordinates}"
    params = {"overview": "simplified"}

    try:
        session = _get_session()
        response = session.get(url, params=params, timeout=float(os.environ.get('OSRM_TIMEOUT', '60')))
        response.raise_for_status()
        data = response.json()
        code = data.get('code')
        if code == 'Ok' and data.get('routes'):
            result = data['routes'][0]
            result['routing_source'] = 'osrm'
            _osrm_cache[cache_key] = result
            return result

        msg = data.get('message') if isinstance(data, dict) else None
        print(f"OSRM returned code={code} message={msg}")

    except requests.exceptions.HTTPError as e:
        print(f"OSRM HTTP error: {e} (status={getattr(e.response, 'status_code', None)})")
    except Exception as e:
        import traceback
        traceback.print_exc()

    fallback = os.environ.get('USE_EUCLIDEAN_ON_FAILURE', '1') == '1'
    if fallback:
        try:
            print(f"OSRM fallback: using Euclidean routing for {start_coords} -> {waypoints}")
            speed = float(os.environ.get("METERS_PER_MINUTE", 320))
            coords = [start_coords] + waypoints
            distance = 0.0
            legs = []
            for a, b in zip(coords[:-1], coords[1:]):
                seg = haversine_distance(a, b)
                distance += seg
                leg_duration = (seg / speed) * 60.0
                legs.append({"duration": leg_duration, "distance": seg, "steps": [{"maneuver": {"location": (b[1], b[0])}}]})
            duration_sec = (distance / speed) * 60.0
            geometry = polyline.encode(coords)
            return {"distance": distance, "duration": duration_sec, "geometry": geometry, "legs": legs, "routing_source": "euclidean_fallback"}
        except Exception as e:
            print(f"Euclidean fallback failed: {e}")

    return None

