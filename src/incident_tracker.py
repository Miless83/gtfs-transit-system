"""
Incident & Student Safety Tracker Module
Handles geotagged incident reports (puncture, accident, breakdown, etc.),
uploaded media handling, student location & boarding status tracking, and teacher alerts.
"""

import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
INCIDENTS_FILE = os.path.join(DATA_DIR, "incidents", "incident_reports.json")
STUDENTS_FILE = os.path.join(DATA_DIR, "incidents", "student_checkins.json")
UPLOADS_DIR = os.path.join(DATA_DIR, "uploads")

os.makedirs(os.path.join(DATA_DIR, "incidents"), exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)


# Default initial incidents for demonstration if file empty
SEED_INCIDENTS = [
    {
        "id": "INC-20261119-01",
        "student_name": "Aditya Hegde",
        "student_id": "4VP22CS014",
        "student_phone": "+91 98451 23412",
        "department": "CSE (6th Sem)",
        "route_code": "Kumta_Gokarna",
        "route_name": "Gokarna -> Kumta",
        "bus_number": "KA-47-F-1204",
        "nearest_stop": "Aghanashini Cross",
        "incident_type": "Tyre Puncture 🛞",
        "severity": "Moderate (15-30 min delay)",
        "estimated_delay_added": 25,
        "description": "Rear left tyre got punctured near Aghanashini turn. Driver is replacing with spare stepney. Expecting 25-30 min delay.",
        "latitude": 14.4820,
        "longitude": 74.3720,
        "photo_filename": "",
        "reported_at": "2026-11-19 21:45:00",
        "status": "Active / Stepney Being Fitted"
    },
    {
        "id": "INC-20261119-02",
        "student_name": "Sneha Naik",
        "student_id": "4VP22EC032",
        "student_phone": "+91 94812 55421",
        "department": "ECE (4th Sem)",
        "route_code": "Kumta_Honnavar",
        "route_name": "Kumta -> Honnavar -> Bhatkal",
        "bus_number": "KA-47-F-0982",
        "nearest_stop": "Dhareshwar",
        "incident_type": "Traffic Gridlock 🚦",
        "severity": "High (>30 min delay)",
        "estimated_delay_added": 30,
        "description": "Bridge maintenance jam on NH-66 near Dhareshwar. Vehicles stuck in long queue.",
        "latitude": 14.3912,
        "longitude": 74.4215,
        "photo_filename": "",
        "reported_at": "2026-11-19 22:10:00",
        "status": "Active / Traffic Alert"
    }
]

# Simulated active students traveling on various buses so Teacher can view their live positions
SEED_STUDENTS = [
    {
        "student_id": "4VP22CS014",
        "student_name": "Aditya Hegde",
        "department": "CSE (6th Sem)",
        "commute_state": "STUCK",  # WAITING, BOARDED, REACHED, STUCK
        "status_label": "Stuck in Bus (Tyre Puncture)",
        "origin": "Gokarna Main Bus Stand",
        "destination": "College Campus / Kumta",
        "bus_number": "KA-47-F-1204",
        "current_location": "Aghanashini Cross",
        "latitude": 14.4820,
        "longitude": 74.3720,
        "delay_mins": 25,
        "timestamp": "08:20 AM",
        "last_updated": "08:20 AM"
    },
    {
        "student_id": "4VP22EC032",
        "student_name": "Sneha Naik",
        "department": "ECE (4th Sem)",
        "commute_state": "BOARDED",
        "status_label": "Onboard Bus (Approaching Dhareshwar)",
        "origin": "Kumta Old Bus Stand",
        "destination": "Bhatkal Bus Terminal",
        "bus_number": "KA-47-F-0982",
        "current_location": "Dhareshwar NH-66",
        "latitude": 14.3912,
        "longitude": 74.4215,
        "delay_mins": 30,
        "timestamp": "08:35 AM",
        "last_updated": "08:35 AM"
    },
    {
        "student_id": "4VP23ME005",
        "student_name": "Rahul Bhat",
        "department": "Mech (2nd Sem)",
        "commute_state": "WAITING",
        "status_label": "Waiting at Stop (Bus arriving in 7m)",
        "origin": "Ankola Central Bus Stand",
        "destination": "College Campus / Kumta",
        "bus_number": "KA-47-F-1550 (Next Incoming)",
        "current_location": "Ankola Central Bus Stand",
        "latitude": 14.6610,
        "longitude": 74.3015,
        "delay_mins": 4,
        "waiting_time": "08:42 AM",
        "timestamp": "08:42 AM",
        "last_updated": "08:42 AM"
    },
    {
        "student_id": "4VP22IS028",
        "student_name": "Pooja Gaonkar",
        "department": "ISE (6th Sem)",
        "commute_state": "BOARDED",
        "status_label": "Onboard Bus (Smooth Journey)",
        "origin": "Kumta Old Bus Stand",
        "destination": "Siddapura Ghat Stand",
        "bus_number": "KA-47-F-0811",
        "current_location": "Urakeri Ghat Road",
        "latitude": 14.4350,
        "longitude": 74.4500,
        "delay_mins": 5,
        "timestamp": "08:45 AM",
        "last_updated": "08:45 AM"
    },
    {
        "student_id": "4VP23CS050",
        "student_name": "Kiran Gouda",
        "department": "CSE (2nd Sem)",
        "commute_state": "REACHED",
        "status_label": "Safely Reached College ✅",
        "origin": "Gokarna Checkpost",
        "destination": "College Campus / Kumta",
        "bus_number": "KA-47-F-1733",
        "current_location": "College Campus / Kumta",
        "latitude": 14.4312,
        "longitude": 74.4215,
        "delay_mins": 0,
        "reached_time": "08:50 AM",
        "timestamp": "08:50 AM",
        "last_updated": "08:50 AM"
    }
]


def load_incidents() -> List[Dict[str, Any]]:
    """Load all incident reports from storage."""
    if not os.path.exists(INCIDENTS_FILE):
        save_incidents(SEED_INCIDENTS)
        return SEED_INCIDENTS
    try:
        with open(INCIDENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else SEED_INCIDENTS
    except Exception:
        return SEED_INCIDENTS


def save_incidents(incidents: List[Dict[str, Any]]) -> None:
    """Save all incident reports to storage."""
    with open(INCIDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(incidents, f, indent=2, ensure_ascii=False)


def add_incident(
    student_name: str,
    student_id: str,
    student_phone: str,
    department: str,
    route_code: str,
    route_name: str,
    bus_number: str,
    nearest_stop: str,
    incident_type: str,
    severity: str,
    estimated_delay_added: int,
    description: str,
    latitude: float,
    longitude: float,
    uploaded_image_bytes: Optional[bytes] = None,
    image_ext: str = ".jpg"
) -> Dict[str, Any]:
    """Create a new geotagged incident report."""
    incidents = load_incidents()
    inc_id = f"INC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:6].upper()}"

    photo_filename = ""
    if uploaded_image_bytes:
        photo_filename = f"{inc_id}{image_ext}"
        target_path = os.path.join(UPLOADS_DIR, photo_filename)
        with open(target_path, "wb") as f:
            f.write(uploaded_image_bytes)

    new_report = {
        "id": inc_id,
        "student_name": student_name,
        "student_id": student_id,
        "student_phone": student_phone,
        "department": department,
        "route_code": route_code,
        "route_name": route_name,
        "bus_number": bus_number or "NWKRTC Bus",
        "nearest_stop": nearest_stop,
        "incident_type": incident_type,
        "severity": severity,
        "estimated_delay_added": int(estimated_delay_added),
        "description": description,
        "latitude": float(latitude),
        "longitude": float(longitude),
        "photo_filename": photo_filename,
        "reported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Active / Faculty Alerted"
    }

    # Insert at top
    incidents.insert(0, new_report)
    save_incidents(incidents)

    # Also update student state to STUCK
    update_student_commute(
        student_id=student_id,
        student_name=student_name,
        department=department,
        commute_state="STUCK",
        status_label=f"Stuck: {incident_type} (+{estimated_delay_added}m delay)",
        origin=nearest_stop,
        destination="College Campus / Kumta",
        bus_number=bus_number,
        current_location=nearest_stop,
        latitude=float(latitude),
        longitude=float(longitude),
        delay_mins=int(estimated_delay_added)
    )

    return new_report


def load_students() -> List[Dict[str, Any]]:
    """Load list of student check-in positions for teachers."""
    if not os.path.exists(STUDENTS_FILE):
        save_students(SEED_STUDENTS)
        return SEED_STUDENTS
    try:
        with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else SEED_STUDENTS
    except Exception:
        return SEED_STUDENTS


def save_students(students: List[Dict[str, Any]]) -> None:
    """Save student check-ins."""
    with open(STUDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(students, f, indent=2, ensure_ascii=False)


def update_student_commute(
    student_id: str,
    student_name: str,
    department: str,
    commute_state: str,
    status_label: str,
    origin: str,
    destination: str,
    bus_number: str,
    current_location: str,
    latitude: float,
    longitude: float,
    delay_mins: int = 0,
    timestamp: Optional[str] = None,
    expected_eta: Optional[str] = None
) -> Dict[str, Any]:
    """Update student commute status (Waiting, Onboard, Reached, Stuck) with verified timestamp and delay lateness metrics."""
    now_dt = datetime.now()
    time_str = timestamp or now_dt.strftime("%I:%M:%S %p")
    date_str = now_dt.strftime("%d %b %Y")

    # Evaluate punctuality & lateness impact
    if commute_state == "REACHED":
        lateness_status = "On-Time (Arrived)" if delay_mins <= 5 else f"Arrived Late (+{delay_mins}m)"
        punctuality_tag = "ON_TIME" if delay_mins <= 5 else "LATE_ARRIVAL"
    elif delay_mins <= 5:
        lateness_status = "On-Time (Smooth)"
        punctuality_tag = "ON_TIME"
    elif delay_mins <= 15:
        lateness_status = f"Minor Delay (+{delay_mins}m Late)"
        punctuality_tag = "MINOR_DELAY"
    else:
        lateness_status = f"Severe Delay (+{delay_mins}m Late)"
        punctuality_tag = "CRITICAL_DELAY"

    students = load_students()
    updated_record = None
    found = False

    for s in students:
        if s.get("student_id") == student_id:
            s["student_name"] = student_name
            s["department"] = department
            s["commute_state"] = commute_state
            s["status_label"] = status_label
            s["origin"] = origin
            s["destination"] = destination
            s["bus_number"] = bus_number
            s["current_location"] = current_location
            s["latitude"] = latitude
            s["longitude"] = longitude
            s["delay_mins"] = int(delay_mins)
            s["lateness_status"] = lateness_status
            s["punctuality_tag"] = punctuality_tag
            s["expected_eta"] = expected_eta or s.get("expected_eta", "09:00 AM")
            s["timestamp"] = time_str
            s["date"] = date_str
            s["last_updated"] = f"{time_str} ({date_str})"
            if commute_state == "REACHED":
                s["reached_time"] = time_str
            elif commute_state == "WAITING":
                s["waiting_time"] = time_str
            elif commute_state == "BOARDED":
                s["boarded_time"] = time_str
            found = True
            updated_record = s
            break

    if not found:
        new_s = {
            "student_id": student_id,
            "student_name": student_name,
            "department": department,
            "commute_state": commute_state,
            "status_label": status_label,
            "origin": origin,
            "destination": destination,
            "bus_number": bus_number,
            "current_location": current_location,
            "latitude": latitude,
            "longitude": longitude,
            "delay_mins": int(delay_mins),
            "lateness_status": lateness_status,
            "punctuality_tag": punctuality_tag,
            "expected_eta": expected_eta or "09:00 AM",
            "timestamp": time_str,
            "date": date_str,
            "last_updated": f"{time_str} ({date_str})"
        }
        if commute_state == "REACHED":
            new_s["reached_time"] = time_str
        elif commute_state == "WAITING":
            new_s["waiting_time"] = time_str
        elif commute_state == "BOARDED":
            new_s["boarded_time"] = time_str
        students.append(new_s)
        updated_record = new_s

    save_students(students)
    return updated_record


def get_commute_stats() -> Dict[str, Any]:
    """Return count of students in each commute state and delay analytics."""
    students = load_students()
    stats = {
        "total": len(students),
        "reached": 0,
        "boarded": 0,
        "waiting": 0,
        "stuck": 0,
        "ontime_count": 0,
        "delayed_count": 0,
        "avg_delay_mins": 0
    }
    delays = []
    for s in students:
        st = s.get("commute_state", "BOARDED")
        d_val = int(s.get("delay_mins", 0))
        delays.append(d_val)
        if d_val > 5:
            stats["delayed_count"] += 1
        else:
            stats["ontime_count"] += 1

        if st == "REACHED":
            stats["reached"] += 1
        elif st == "BOARDED":
            stats["boarded"] += 1
        elif st == "WAITING":
            stats["waiting"] += 1
        elif st == "STUCK":
            stats["stuck"] += 1

    if delays:
        stats["avg_delay_mins"] = round(sum(delays) / len(delays), 1)
    return stats


def filter_students(query: str = "") -> List[Dict[str, Any]]:
    """Filter students by USN ID, Name, Department, or Bus Number."""
    students = load_students()
    if not query or query.strip() == "":
        return students
    q = query.strip().lower()
    return [
        s for s in students
        if q in s.get("student_id", "").lower()
        or q in s.get("student_name", "").lower()
        or q in s.get("department", "").lower()
        or q in s.get("bus_number", "").lower()
        or q in s.get("current_location", "").lower()
    ]


_CORRIDOR_SPECS = (
    {
        "tokens": ("GOK",),
        "route_codes": {"Kumta_Gokarna", "Gokarna_NWKSRTC_Stand"},
        "bus_numbers": {"KA-47-F-1204"},
        "keywords": ("gokarna", "aghanashini", "madangeri"),
    },
    {
        "tokens": ("HON", "BHA"),
        "route_codes": {"Kumta_Honnavar"},
        "bus_numbers": {"KA-47-F-0982"},
        "keywords": ("honnavar", "bhatkal", "dhareshwar"),
    },
    {
        "tokens": ("ANK", "KAR"),
        "route_codes": {"Kumta_Ankola_Karwar"},
        "bus_numbers": {"KA-47-F-1550"},
        "keywords": ("ankola", "karwar", "gangavali"),
    },
    {
        "tokens": ("SID",),
        "route_codes": {"Kumta_Siddapura"},
        "bus_numbers": {"KA-47-F-0811"},
        "keywords": ("siddapura", "yana", "urakeri"),
    },
)


def _safe_int_delay(value: Any) -> int:
    try:
        return max(0, int(float(value or 0)))
    except (TypeError, ValueError):
        return 0


def get_active_incident_delay(origin_stop_id: str, dest_stop_id: str) -> int:
    """Return max active incident delay (mins) matching the planned stop corridor."""
    orig_id = str(origin_stop_id or "").upper()
    dest_id = str(dest_stop_id or "").upper()
    corridor_ids = f"{orig_id} {dest_id}"

    try:
        from src.spatial_road_graph import BUS_STOPS_GEO
        orig_name = str(BUS_STOPS_GEO.get(origin_stop_id, {}).get("name", "")).lower()
        dest_name = str(BUS_STOPS_GEO.get(dest_stop_id, {}).get("name", "")).lower()
    except Exception:
        orig_name = orig_id.lower()
        dest_name = dest_id.lower()

    active_specs = [
        spec for spec in _CORRIDOR_SPECS
        if any(tok in corridor_ids for tok in spec["tokens"])
    ]

    # Stop code prefix tokens (e.g., GOK, HON, BHA, ANK, KAR, SID, KUM, AGH, MAD, GAN, YAN)
    stop_prefixes = [
        part for sid in (orig_id, dest_id)
        for part in sid.split("_")
        if len(part) >= 3 and part not in {"STP", "CHK", "NEW"}
    ]

    delays: List[int] = []
    for inc in load_incidents():
        if not isinstance(inc, dict):
            continue
        status = str(inc.get("status", "")).lower()
        if any(term in status for term in ("resolved", "closed", "cleared")):
            continue

        route_code = str(inc.get("route_code", "") or "")
        route_name = str(inc.get("route_name", "") or "").lower()
        bus_number = str(inc.get("bus_number", "") or "").strip()
        nearest_stop = str(inc.get("nearest_stop", "") or "").strip().lower()

        matched = False
        for spec in active_specs:
            if (
                route_code in spec["route_codes"]
                or bus_number in spec["bus_numbers"]
                or any(kw in route_name for kw in spec["keywords"])
                or (nearest_stop and any(kw in nearest_stop for kw in spec["keywords"]))
            ):
                matched = True
                break

        if not matched and nearest_stop:
            if (orig_name and (nearest_stop in orig_name or orig_name in nearest_stop)) or (
                dest_name and (nearest_stop in dest_name or dest_name in nearest_stop)
            ):
                matched = True
            elif any(pref.lower() in nearest_stop for pref in stop_prefixes if pref != "KUM"):
                matched = True

        if matched:
            delays.append(_safe_int_delay(inc.get("estimated_delay_added", 0)))

    return max(delays, default=0)
