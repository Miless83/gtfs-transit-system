"""
Live GPS Nearest Bus Stop / Stand & Real-Time Departure Countdown Widget.
Uses browser Geolocation API (navigator.geolocation) to detect the user's
coordinates, finds the nearest Uttara Kannada stop in BUS_STOPS_GEO, and
displays a live 1-second ticking countdown to the next bus leaving that stop.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional

from src.spatial_road_graph import BUS_STOPS_GEO, haversine_distance_km
from src.timetable_parser import OFFICIAL_TIMETABLES, get_next_departure, now_ist

STOP_TO_TIMETABLE_KEY = {
    "STP_GOK_01": "Gokarna_NWKSRTC_Stand",
    "STP_GOK_CHK": "Gokarna_NWKSRTC_Stand",
    "STP_BEL_01": "Gokarna_NWKSRTC_Stand",
    "STP_TAD_01": "Gokarna_NWKSRTC_Stand",
    "STP_AGR_01": "Gokarna_NWKSRTC_Stand",
    "STP_JUG_01": "Gokarna_NWKSRTC_Stand",
    "STP_MAD_01": "Kumta_Madangeri",
    "STP_GAN_01": "Kumta_Ankola_Karwar",
    "STP_ANK_01": "Kumta_Ankola_Karwar",
    "STP_KAR_01": "Interregional_Karwar_Panaji",
    "STP_KUM_01": "Kumta_Gokarna",
    "STP_KUM_NEW": "Kumta_Gokarna",
    "STP_HEG_01": "Kumta_Hegade",
    "STP_AGH_01": "Kumta_Aghanashini",
    "STP_VAN_01": "Kumta_Vanalli",
    "STP_KAP_01": "Kumta_Kagal",
    "STP_HON_01": "Kumta_Honnavar",
    "STP_BHA_01": "Kumta_Honnavar",
    "STP_YAN_01": "Kumta_Siddapura",
    "STP_SID_01": "Kumta_Siddapura",
}


def _extract_times_for_stop(stop_id: str) -> List[str]:
    route_key = STOP_TO_TIMETABLE_KEY.get(stop_id, "Kumta_Gokarna")
    schedules = OFFICIAL_TIMETABLES.get(route_key, {}).get("schedules", [])
    times = sorted({s.get("time", "") for s in schedules if s.get("time")})
    return times


def find_nearest_stop_and_next_bus(
    lat: float,
    lon: float,
    current_time_hhmm: Optional[str] = None,
) -> Dict[str, Any]:
    """Find the nearest bus stop/stand to (lat, lon) and its next departing bus."""
    if current_time_hhmm is None:
        current_time_hhmm = now_ist().strftime("%H:%M")

    nearest_id = None
    nearest_dist = float("inf")
    for sid, info in BUS_STOPS_GEO.items():
        d = haversine_distance_km(lat, lon, info["lat"], info["lon"])
        if d < nearest_dist:
            nearest_dist = d
            nearest_id = sid

    info = BUS_STOPS_GEO[nearest_id]
    route_key = STOP_TO_TIMETABLE_KEY.get(nearest_id, "Kumta_Gokarna")
    dep = get_next_departure(route_key, current_time_hhmm)
    return {
        "stop_id": nearest_id,
        "stop_name": info["name"],
        "stop_type": info.get("type", "Stop"),
        "zone": info.get("zone", "Uttara Kannada"),
        "distance_km": round(nearest_dist, 2),
        "route_key": route_key,
        "next_departure": dep.get("next_departure", "--:--"),
        "wait_minutes": dep.get("wait_minutes", 0),
        "destination": dep.get("destination", "Kumta / Gokarna"),
    }


def render_live_gps_countdown_html() -> str:
    """Return a self-contained HTML/JS card for live browser geolocation + 1s bus countdown."""
    stops_payload = []
    for sid, info in BUS_STOPS_GEO.items():
        route_key = STOP_TO_TIMETABLE_KEY.get(sid, "Kumta_Gokarna")
        route_label = OFFICIAL_TIMETABLES.get(route_key, {}).get("route_name", route_key.replace("_", " "))
        stops_payload.append({
            "id": sid,
            "name": info["name"],
            "type": info.get("type", "Stop"),
            "lat": info["lat"],
            "lon": info["lon"],
            "route_label": route_label,
            "times": _extract_times_for_stop(sid),
        })

    stops_json = json.dumps(stops_payload)

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; }}
  body {{ margin: 0; padding: 0; background: transparent; color: #111827; }}
  .gps-card {{
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 16px;
    padding: 16px 18px;
  }}
  .gps-top {{
    display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
  }}
  .gps-eyebrow {{
    font-size: 11px; font-weight: 600; color: #6B7280; text-transform: uppercase; letter-spacing: 0.6px;
  }}
  .gps-btn {{
    background: #111827; color: #FFFFFF; border: none; border-radius: 9px;
    padding: 8px 14px; font-size: 13px; font-weight: 600; cursor: pointer;
  }}
  .gps-btn:hover {{ background: #1F2937; }}
  .gps-main {{
    display: flex; justify-content: space-between; align-items: center;
    margin-top: 12px; padding-top: 12px; border-top: 1px solid #F3F4F6; gap: 12px; flex-wrap: wrap;
  }}
  .stop-name {{ font-size: 17px; font-weight: 700; color: #111827; }}
  .stop-meta {{ font-size: 13px; color: #6B7280; margin-top: 3px; }}
  .cd-box {{ text-align: right; }}
  .cd-time {{
    font-size: 30px; font-weight: 800; color: #2563EB; letter-spacing: -0.5px;
    font-variant-numeric: tabular-nums; line-height: 1.1;
  }}
  .cd-sub {{ font-size: 12px; color: #6B7280; margin-top: 3px; }}
  .pill {{
    display: inline-block; padding: 2px 9px; border-radius: 20px; font-size: 11px; font-weight: 600;
    background: #DBEAFE; color: #1E40AF; margin-left: 6px;
  }}
  .gps-status {{ font-size: 13px; color: #6B7280; margin-top: 10px; }}
</style>
</head>
<body>
<div class="gps-card">
  <div class="gps-top">
    <div>
      <div class="gps-eyebrow">&#128205; Live Location &amp; Nearest Bus Stand Countdown</div>
    </div>
    <button class="gps-btn" onclick="detectLocation()">Use My Live Location</button>
  </div>
  <div id="gps-body" class="gps-status">
    Click <b>Use My Live Location</b> to find your nearest bus stop/stand and live departure countdown.
  </div>
</div>

<script>
const STOPS = {stops_json};
let activeStop = null;
let userDistKm = null;
let userCoords = null;
let timerId = null;

function haversineKm(lat1, lon1, lat2, lon2) {{
  const R = 6371.0;
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = Math.sin(dLat/2)**2 + Math.cos(lat1*Math.PI/180)*Math.cos(lat2*Math.PI/180)*Math.sin(dLon/2)**2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
}}

function findNextBusSeconds(times) {{
  if (!times || times.length === 0) return {{ nextStr: "--:--", secs: 0 }};
  const now = new Date();
  const nowSec = now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds();
  for (let i = 0; i < times.length; i++) {{
    const parts = times[i].split(":");
    if (parts.length !== 2) continue;
    const depSec = parseInt(parts[0], 10) * 3600 + parseInt(parts[1], 10) * 60;
    if (depSec >= nowSec) {{
      return {{ nextStr: times[i], secs: depSec - nowSec }};
    }}
  }}
  // Next day first bus
  const firstParts = times[0].split(":");
  const firstSec = parseInt(firstParts[0], 10) * 3600 + parseInt(firstParts[1], 10) * 60;
  return {{ nextStr: times[0] + " (tomorrow)", secs: (24 * 3600 - nowSec) + firstSec }};
}}

function formatCountdown(totalSecs) {{
  const h = Math.floor(totalSecs / 3600);
  const m = Math.floor((totalSecs % 3600) / 60);
  const s = totalSecs % 60;
  const pad = n => String(n).padStart(2, "0");
  return h > 0 ? `${{h}}:${{pad(m)}}:${{pad(s)}}` : `${{pad(m)}}:${{pad(s)}}`;
}}

function renderCountdown() {{
  if (!activeStop) return;
  const nextInfo = findNextBusSeconds(activeStop.times);
  const cdStr = formatCountdown(nextInfo.secs);
  const distLabel = userDistKm < 1 ? `${{Math.round(userDistKm * 1000)}} m away` : `${{userDistKm.toFixed(1)}} km away`;
  document.getElementById("gps-body").innerHTML = `
    <div class="gps-main">
      <div>
        <div class="stop-name">${{activeStop.name}} <span class="pill">${{activeStop.type}}</span></div>
        <div class="stop-meta">${{distLabel}} &middot; ${{activeStop.route_label}}</div>
        <div class="stop-meta" style="font-size:11px; margin-top:4px;">Your GPS: ${{userCoords.lat.toFixed(4)}}°N, ${{userCoords.lon.toFixed(4)}}°E</div>
      </div>
      <div class="cd-box">
        <div class="cd-time">${{cdStr}}</div>
        <div class="cd-sub">Next bus leaves at <b>${{nextInfo.nextStr}}</b></div>
      </div>
    </div>
  `;
}}

function onPosition(pos) {{
  const uLat = pos.coords.latitude;
  const uLon = pos.coords.longitude;
  userCoords = {{ lat: uLat, lon: uLon }};
  let best = STOPS[0];
  let bestD = Infinity;
  for (const st of STOPS) {{
    const d = haversineKm(uLat, uLon, st.lat, st.lon);
    if (d < bestD) {{ bestD = d; best = st; }}
  }}
  activeStop = best;
  userDistKm = bestD;
  renderCountdown();
  if (timerId) clearInterval(timerId);
  timerId = setInterval(renderCountdown, 1000);

  // Sync GPS coordinates to parent Streamlit query_params once so Map & Teacher Radar receive them
  try {{
    const pUrl = new URL(window.parent.location.href);
    const curLat = parseFloat(pUrl.searchParams.get("gps_lat") || "0");
    const curLon = parseFloat(pUrl.searchParams.get("gps_lon") || "0");
    if (Math.abs(curLat - uLat) > 0.0005 || Math.abs(curLon - uLon) > 0.0005) {{
      pUrl.searchParams.set("gps_lat", uLat.toFixed(5));
      pUrl.searchParams.set("gps_lon", uLon.toFixed(5));
      window.parent.location.replace(pUrl.toString());
    }}
  }} catch (e) {{}}
}}

function fallbackIpLocation(reason) {{
  document.getElementById("gps-body").textContent = "Browser GPS blocked (" + reason + ") — checking approximate network location...";
  fetch("https://ipwho.is/")
    .then(r => r.json())
    .then(d => {{
      if (d && d.success && d.latitude && d.longitude) {{
        onPosition({{ coords: {{ latitude: d.latitude, longitude: d.longitude }} }});
      }} else {{
        document.getElementById("gps-body").innerHTML =
          `<span style="color:#B45309;">Could not auto-detect location (${{reason}}). Use the stop selector below to set your location on the Map &amp; Teacher Radar.</span>`;
      }}
    }})
    .catch(() => {{
      document.getElementById("gps-body").innerHTML =
        `<span style="color:#B45309;">Browser location unavailable (${{reason}}). Use the stop selector below to set your location on the Map &amp; Teacher Radar.</span>`;
    }});
}}

function onError(err) {{
  fallbackIpLocation(err.message || "permission denied");
}}

function detectLocation() {{
  if (!navigator.geolocation) {{
    fallbackIpLocation("unsupported");
    return;
  }}
  document.getElementById("gps-body").textContent = "Detecting your live GPS location...";
  navigator.geolocation.getCurrentPosition(onPosition, onError, {{ enableHighAccuracy: true, timeout: 6000 }});
}}

// Auto-detect silently if permission was already granted
if (navigator.permissions && navigator.permissions.query) {{
  navigator.permissions.query({{ name: "geolocation" }}).then(res => {{
    if (res.state === "granted") detectLocation();
  }}).catch(() => {{}});
}}
</script>
</body>
</html>"""
