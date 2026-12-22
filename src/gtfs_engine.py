"""
GTFS & GTFS-Realtime (GTFS-RT) Ingestion & Streaming Engine
Generates official static GTFS specification files and handles live/streaming GTFS-RT telemetry.
"""

import os
import json
import csv
import zipfile
import time
import math
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

try:
    from google.transit import gtfs_realtime_pb2
    HAS_GTFS_RT_PB = True
except ImportError:
    HAS_GTFS_RT_PB = False

from src.timetable_parser import OFFICIAL_TIMETABLES
from src.spatial_road_graph import BUS_STOPS_GEO, SpatialRoadNetworkGraph

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GTFS_DIR = os.path.join(BASE_DIR, "data", "gtfs_raw")

_WEATHER_CACHE = {"ts": 0.0, "label": "Clear", "rain_mm": 0.0, "source": "Fallback"}


def fetch_live_uttara_kannada_weather(lat: float = 14.4285, lon: float = 74.4187) -> Dict[str, Any]:
    """
    Fetch real-time weather for Kumta / Uttara Kannada via Open-Meteo API (no key required).
    Cached for 300s to keep UI instant; falls back cleanly to 'Clear' if offline.
    """
    now = time.time()
    if now - _WEATHER_CACHE["ts"] < 300 and _WEATHER_CACHE["ts"] > 0:
        return dict(_WEATHER_CACHE)
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&current=precipitation,rain,weather_code,wind_speed_10m&timezone=Asia%2FKolkata"
        )
        r = requests.get(url, timeout=3)
        if r.status_code == 200:
            cur = r.json().get("current", {})
            rain_mm = float(cur.get("rain", cur.get("precipitation", 0.0)) or 0.0)
            wcode = int(cur.get("weather_code", 0) or 0)
            if rain_mm >= 7.5 or wcode in (65, 82, 95, 96, 99):
                label = "Heavy Monsoon"
            elif rain_mm > 0.2 or wcode in (51, 53, 55, 61, 63, 80, 81):
                label = "Moderate Rain"
            elif wcode in (45, 48):
                label = "Coastal Fog"
            else:
                label = "Clear"
            _WEATHER_CACHE.update({"ts": now, "label": label, "rain_mm": rain_mm, "source": "Open-Meteo Live API"})
            return dict(_WEATHER_CACHE)
    except Exception:
        pass
    return dict(_WEATHER_CACHE)

class GTFSEngine:
    def __init__(self, output_dir: str = GTFS_DIR):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.road_net = SpatialRoadNetworkGraph()
        self.routes = []
        self.stops = []
        self.trips = []
        self.stop_times = []
        self._build_routes_and_trips()

    def generate_static_gtfs(self):
        """Builds all 6 standard GTFS files based on authentic NWKRTC schedules."""
        self._write_agency()
        self._write_stops()
        self._write_calendar()
        self._build_routes_and_trips()
        self._write_routes()
        self._write_trips()
        self._write_stop_times()
        self._write_shapes()
        print(f"GTFS static dataset generated successfully in {self.output_dir}")

    def _write_agency(self):
        path = os.path.join(self.output_dir, "agency.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang", "agency_phone"])
            writer.writerow(["NWKRTC", "North Western Karnataka Road Transport Corporation", "https://nwkrtc.karnataka.gov.in", "Asia/Kolkata", "en", "08386-256233"])

    def _write_stops(self):
        path = os.path.join(self.output_dir, "stops.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["stop_id", "stop_name", "stop_lat", "stop_lon", "zone_id", "location_type", "wheelchair_boarding"])
            for stop_id, s in BUS_STOPS_GEO.items():
                writer.writerow([stop_id, s["name"], s["lat"], s["lon"], s["zone"], "0", "1"])

    def _write_calendar(self):
        path = os.path.join(self.output_dir, "calendar.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"])
            writer.writerow(["DAILY_ALL", "1", "1", "1", "1", "1", "1", "1", "20260101", "20271231"])
            writer.writerow(["WEEKEND_SPL", "0", "0", "0", "0", "0", "1", "1", "20260101", "20271231"])

    def _build_routes_and_trips(self):
        # Master Route Definitions
        self.routes = [
            {"route_id": "R_GOK_KUM", "route_short_name": "101", "route_long_name": "Gokarna - Madangeri - Kumta Main Line", "route_type": "3", "route_color": "1E88E5", "stops": ["STP_GOK_01", "STP_GOK_CHK", "STP_MAD_01", "STP_KUM_01"]},
            {"route_id": "R_KUM_ANK_KAR", "route_short_name": "102", "route_long_name": "Kumta - Ankola - Karwar Express (NH-66)", "route_type": "3", "route_color": "E53935", "stops": ["STP_KUM_01", "STP_MAD_01", "STP_GAN_01", "STP_ANK_01", "STP_KAR_01"]},
            {"route_id": "R_GOK_COASTAL", "route_short_name": "103", "route_long_name": "Gokarna - Belekan - Tadadi Coastal Shuttle", "route_type": "3", "route_color": "43A047", "stops": ["STP_GOK_01", "STP_GOK_CHK", "STP_BEL_01", "STP_TAD_01", "STP_AGR_01"]},
            {"route_id": "R_KUM_AGH", "route_short_name": "104", "route_long_name": "Kumta - Hegade - Aghanashini Estuary Route", "route_type": "3", "route_color": "8E24AA", "stops": ["STP_KUM_01", "STP_HEG_01", "STP_KAP_01", "STP_AGH_01"]},
            {"route_id": "R_KUM_HON_BHA", "route_short_name": "105", "route_long_name": "Kumta - Honnavar - Bhatkal South Corridor", "route_type": "3", "route_color": "FB8C00", "stops": ["STP_KUM_01", "STP_HON_01", "STP_BHA_01"]},
            {"route_id": "R_KUM_SID", "route_short_name": "106", "route_long_name": "Kumta - Katagal - Siddapura Ghat Route", "route_type": "3", "route_color": "00ACC1", "stops": ["STP_KUM_01", "STP_YAN_01", "STP_SID_01"]},
            {"route_id": "R_BLR_GOK_EXP", "route_short_name": "107", "route_long_name": "Bengaluru - Kumta - Gokarna Interstate Deluxe", "route_type": "3", "route_color": "3949AB", "stops": ["STP_KUM_01", "STP_MAD_01", "STP_GOK_CHK", "STP_GOK_01"]}
        ]

        # Extract trips from Gokarna board
        trip_counter = 1000
        for sch in OFFICIAL_TIMETABLES["Gokarna_NWKSRTC_Stand"]["schedules"]:
            dest = sch["destination"].lower()
            if "kumta" in dest:
                r_id = "R_GOK_KUM"
            elif "ankola" in dest:
                r_id = "R_KUM_ANK_KAR"
            elif any(x in dest for x in ["bele", "tada", "agra", "juga", "ganga"]):
                r_id = "R_GOK_COASTAL"
            else:
                r_id = "R_BLR_GOK_EXP"

            trip_id = f"TRIP_GOK_{trip_counter}"
            trip_counter += 1
            self.trips.append({
                "route_id": r_id,
                "service_id": "DAILY_ALL",
                "trip_id": trip_id,
                "trip_headsign": sch["destination"],
                "direction_id": "0",
                "shape_id": f"SHP_{r_id}"
            })
            self._create_stop_times_for_trip(trip_id, r_id, sch["time"])

        # Extract trips from Kumta board to Gokarna
        kum_gok_times = OFFICIAL_TIMETABLES.get("Kumta_Gokarna", {}).get("departure_times") or []
        for t_str in kum_gok_times:
            clean_time = t_str.split()[0]
            trip_id = f"TRIP_KUM_GOK_{trip_counter}"
            trip_counter += 1
            self.trips.append({
                "route_id": "R_GOK_KUM",
                "service_id": "DAILY_ALL",
                "trip_id": trip_id,
                "trip_headsign": "Gokarna Main Stand",
                "direction_id": "1",
                "shape_id": "SHP_R_GOK_KUM_REV"
            })
            self._create_stop_times_for_trip(trip_id, "R_GOK_KUM", clean_time, reverse=True)

        # Extract Kumta to Ankola / Karwar
        kum_kar_scheds = OFFICIAL_TIMETABLES.get("Kumta_Ankola_Karwar", {}).get("schedules") or []
        for item in kum_kar_scheds:
            trip_id = f"TRIP_KUM_KAR_{trip_counter}"
            trip_counter += 1
            self.trips.append({
                "route_id": "R_KUM_ANK_KAR",
                "service_id": "DAILY_ALL",
                "trip_id": trip_id,
                "trip_headsign": item.get("destination") or item.get("to") or "Karwar",
                "direction_id": "0",
                "shape_id": "SHP_R_KUM_ANK_KAR"
            })
            self._create_stop_times_for_trip(trip_id, "R_KUM_ANK_KAR", item.get("time", "08:00"))

        # Extract Kumta Siddapura
        kum_sid_scheds = OFFICIAL_TIMETABLES.get("Kumta_Siddapura", {}).get("schedules") or []
        for item in kum_sid_scheds[:20]:
            trip_id = f"TRIP_KUM_SID_{trip_counter}"
            trip_counter += 1
            self.trips.append({
                "route_id": "R_KUM_SID",
                "service_id": "DAILY_ALL",
                "trip_id": trip_id,
                "trip_headsign": item.get("destination") or item.get("to") or "Siddapura",
                "direction_id": "0",
                "shape_id": "SHP_R_KUM_SID"
            })
            self._create_stop_times_for_trip(trip_id, "R_KUM_SID", item.get("time", "08:00"))

    def _create_stop_times_for_trip(self, trip_id: str, route_id: str, dep_time_str: str, reverse: bool = False):
        route_meta = next(r for r in self.routes if r["route_id"] == route_id)
        stops = list(reversed(route_meta["stops"])) if reverse else list(route_meta["stops"])

        try:
            curr_time = datetime.strptime(dep_time_str, "%H:%M")
        except ValueError:
            curr_time = datetime.strptime("08:00", "%H:%M")

        for seq, stop_id in enumerate(stops):
            if seq > 0:
                prev_stop = stops[seq - 1]
                metrics = self.road_net.compute_segment_metrics(prev_stop, stop_id)
                travel_min = max(6, int((metrics["road_distance_km"] / max(metrics["estimated_free_flow_speed_kmh"], 20.0)) * 60) + 2)
                curr_time += timedelta(minutes=travel_min)

            arr_str = curr_time.strftime("%H:%M:%S")
            dep_str = (curr_time + timedelta(minutes=1)).strftime("%H:%M:%S")

            self.stop_times.append({
                "trip_id": trip_id,
                "arrival_time": arr_str,
                "departure_time": dep_str,
                "stop_id": stop_id,
                "stop_sequence": seq + 1
            })

    def _write_routes(self):
        path = os.path.join(self.output_dir, "routes.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["route_id", "agency_id", "route_short_name", "route_long_name", "route_type", "route_color", "route_text_color"])
            for r in self.routes:
                writer.writerow([r["route_id"], "NWKRTC", r["route_short_name"], r["route_long_name"], r["route_type"], r["route_color"], "FFFFFF"])

    def _write_trips(self):
        path = os.path.join(self.output_dir, "trips.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["route_id", "service_id", "trip_id", "trip_headsign", "direction_id", "shape_id"])
            for t in self.trips:
                writer.writerow([t["route_id"], t["service_id"], t["trip_id"], t["trip_headsign"], t["direction_id"], t["shape_id"]])

    def _write_stop_times(self):
        path = os.path.join(self.output_dir, "stop_times.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"])
            for st in self.stop_times:
                writer.writerow([st["trip_id"], st["arrival_time"], st["departure_time"], st["stop_id"], st["stop_sequence"]])

    def _write_shapes(self):
        path = os.path.join(self.output_dir, "shapes.txt")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["shape_id", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence", "shape_dist_traveled"])
            seq = 1
            for stop_id, s in BUS_STOPS_GEO.items():
                writer.writerow(["SHP_MASTER_NETWORK", s["lat"], s["lon"], seq, round(seq * 3.5, 2)])
                seq += 1

    def create_gtfs_zip(self, zip_filename: str = os.path.join(BASE_DIR, "data", "gtfs_feed.zip")) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(zip_filename)), exist_ok=True)
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(self.output_dir):
                for file in files:
                    if file.endswith(".txt"):
                        full_p = os.path.join(root, file)
                        zipf.write(full_p, arcname=file)
        return zip_filename

    def generate_live_gtfs_rt_feed(self, scenario: str = "normal", seed_time: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Produces GTFS-Realtime streaming FeedMessage containing TripUpdates and VehiclePositions.
        Simulates live GPS telemetry, cascading stop delays, and congestion events.
        """
        now = seed_time or datetime.now()
        feed_message = {
            "header": {
                "gtfs_realtime_version": "2.0",
                "incrementality": "FULL_DATASET",
                "timestamp": int(time.time()),
                "agency": "NWKRTC - Uttara Kannada Division"
            },
            "entity": []
        }

        # Select a sample of active vehicles running at the current hour
        active_sample_trips = self.trips[:12]
        for idx, tr in enumerate(active_sample_trips):
            r_meta = next(r for r in self.routes if r["route_id"] == tr["route_id"])
            stops = r_meta["stops"]

            # Scenario-based delay propagation
            if scenario == "heavy_monsoon":
                base_delay = 22.0 + (idx * 3.5)
                congestion_desc = "Severe coastal monsoon downpour and waterlogging on NH 66"
            elif scenario == "peak_traffic":
                base_delay = 14.0 + (idx * 2.0)
                congestion_desc = "Evening commuter rush & Gangavali river bridge bottleneck"
            elif scenario == "road_work_severe":
                base_delay = 26.0 + (idx * 4.0)
                congestion_desc = "NH 66 4-laning bridge expansion detour near Madangeri"
            else:
                base_delay = max(0.0, (idx % 4) * 3.0)
                congestion_desc = "Normal smooth traffic operations"

            stop_updates = []
            accumulated_delay = base_delay
            for s_idx, stop_id in enumerate(stops):
                # Cascading delay: increases slightly with each bottleneck stop
                if s_idx > 0:
                    accumulated_delay += 1.5 if accumulated_delay > 10 else 0.5

                stop_updates.append({
                    "stop_sequence": s_idx + 1,
                    "stop_id": stop_id,
                    "stop_name": BUS_STOPS_GEO[stop_id]["name"],
                    "arrival": {
                        "delay": int(accumulated_delay * 60), # seconds
                        "delay_min": round(accumulated_delay, 1)
                    },
                    "departure": {
                        "delay": int(accumulated_delay * 60)
                    }
                })

            curr_stop = stops[min(idx % len(stops), len(stops) - 1)]
            curr_geo = BUS_STOPS_GEO[curr_stop]

            # Dynamic GPS drift & speed variation based on real-time clock
            t_sec = int(time.time())
            lat_drift = 0.0007 * math.sin((t_sec / 12.0) + (idx * 1.5))
            lon_drift = 0.0007 * math.cos((t_sec / 12.0) + (idx * 1.5))
            live_spd = round(max(18.0, 50.0 - (accumulated_delay * 1.1) + math.sin(t_sec + idx) * 3.5), 1)
            live_del = round(max(0.0, accumulated_delay + 0.8 * math.sin((t_sec / 20.0) + idx)), 1)

            entity = {
                "id": f"VEH_{tr['trip_id']}",
                "trip_update": {
                    "trip": {
                        "trip_id": tr["trip_id"],
                        "route_id": tr["route_id"],
                        "route_name": r_meta["route_short_name"],
                        "headsign": tr["trip_headsign"],
                        "start_time": "08:00:00"
                    },
                    "stop_time_update": stop_updates,
                    "delay_minutes": live_del,
                    "delay_status": "Severe Delay (>20m)" if live_del > 20 else ("Moderate Delay" if live_del >= 5 else "On-Time")
                },
                "vehicle": {
                    "trip": {"trip_id": tr["trip_id"], "route_id": tr["route_id"]},
                    "position": {
                        "latitude": round(curr_geo["lat"] + lat_drift, 5),
                        "longitude": round(curr_geo["lon"] + lon_drift, 5),
                        "bearing": 180 if idx % 2 == 0 else 0,
                        "speed_kmh": live_spd
                    },
                    "current_stop_id": curr_stop,
                    "current_status": "IN_TRANSIT_TO",
                    "congestion_level": "RUNNING_SMOOTHLY" if live_del < 5 else ("SEVERE_CONGESTION" if live_del > 20 else "MODERATE_CONGESTION")
                }
            }
            feed_message["entity"].append(entity)

        return feed_message

    def encode_gtfs_rt_protobuf(self, feed_dict: Dict[str, Any]) -> bytes:
        """Encode GTFS-RT dict into standard binary Protocol Buffer (.pb) bytes."""
        if not HAS_GTFS_RT_PB:
            return b""
        msg = gtfs_realtime_pb2.FeedMessage()
        msg.header.gtfs_realtime_version = "2.0"
        msg.header.timestamp = int(feed_dict.get("header", {}).get("timestamp", time.time()))
        for ent in feed_dict.get("entity", []):
            e = msg.entity.add()
            e.id = str(ent["id"])
            tu = ent.get("trip_update", {})
            e.trip_update.trip.trip_id = str(tu.get("trip", {}).get("trip_id", ""))
            e.trip_update.trip.route_id = str(tu.get("trip", {}).get("route_id", ""))
            e.trip_update.delay = int(float(tu.get("delay_minutes", 0)) * 60)
            veh = ent.get("vehicle", {})
            pos = veh.get("position", {})
            e.vehicle.trip.trip_id = str(veh.get("trip", {}).get("trip_id", ""))
            e.vehicle.position.latitude = float(pos.get("latitude", 0.0))
            e.vehicle.position.longitude = float(pos.get("longitude", 0.0))
            e.vehicle.position.speed = float(pos.get("speed_kmh", 0.0)) / 3.6
        return msg.SerializeToString()

    def decode_gtfs_rt_protobuf(self, pb_bytes: bytes) -> Dict[str, Any]:
        """Decode standard binary GTFS-RT Protocol Buffer (.pb) bytes."""
        if not HAS_GTFS_RT_PB or not pb_bytes:
            return {"entity": []}
        msg = gtfs_realtime_pb2.FeedMessage()
        msg.ParseFromString(pb_bytes)
        entities = []
        for e in msg.entity:
            entities.append({
                "id": e.id,
                "trip_id": e.trip_update.trip.trip_id if e.HasField("trip_update") else e.vehicle.trip.trip_id,
                "delay_sec": e.trip_update.delay if e.HasField("trip_update") else 0,
                "lat": round(e.vehicle.position.latitude, 5) if e.HasField("vehicle") else None,
                "lon": round(e.vehicle.position.longitude, 5) if e.HasField("vehicle") else None,
            })
        return {"version": msg.header.gtfs_realtime_version, "timestamp": msg.header.timestamp, "entity": entities}

    def fetch_external_gtfs_rt_pb(self, feed_url: str, timeout: int = 5) -> Dict[str, Any]:
        """Fetch & decode any external municipal GTFS-RT .pb URL, with fallback."""
        try:
            resp = requests.get(feed_url, timeout=timeout)
            if resp.status_code == 200 and resp.content:
                return self.decode_gtfs_rt_protobuf(resp.content)
        except Exception:
            pass
        return self.generate_live_gtfs_rt_feed("normal")

if __name__ == "__main__":
    engine = GTFSEngine()
    engine.generate_static_gtfs()
    zip_path = engine.create_gtfs_zip()
    print(f"GTFS zip file generated: {zip_path}")
    rt_feed = engine.generate_live_gtfs_rt_feed("normal")
    print(f"GTFS-RT feed generated with {len(rt_feed['entity'])} live tracked vehicles.")
