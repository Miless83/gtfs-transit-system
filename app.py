"""
Real-Time GTFS Transit Intelligence & Student Commute Safety System
Simplified Student Transit Tracker & Faculty Safety Command Center
"""

import sys
import os

# Include paths for dependencies (works on both Windows & Linux/Cloud)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if os.path.isdir(r"D:\site_packages"):
    sys.path.append(r"D:\site_packages")

import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist() -> datetime:
    return datetime.now(IST)


from src.timetable_parser import OFFICIAL_TIMETABLES
from src.spatial_road_graph import BUS_STOPS_GEO, SpatialRoadNetworkGraph
from src.gtfs_engine import GTFSEngine
import src.incident_tracker as tracker
from src.transit_trip_planner import TransitTripPlanner
from src.commuter_assistant import CommuterAssistantLLM
from src.live_location_widget import render_live_gps_countdown_html, find_nearest_stop_and_next_bus
import streamlit.components.v1 as components
from src.map_renderer import render_google_map_html
from src.road_corridor_geometry import get_road_route_polylines, get_access_route_to_nearest_stop, NH66_ROAD_WAYPOINTS, COASTAL_ALT_ROAD, KONKAN_RAIL_CORRIDOR

# Page Configuration
st.set_page_config(
    page_title="College Transit Safety & Live Bus Intelligence",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Minimalist Design System (Apple / Linear / Uber Transit aesthetic) ─────────
st.markdown("""
<style>
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
        color: #111827;
    }
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #F9FAFB !important;
        color: #111827 !important;
    }
    [data-testid="stHeader"] { background-color: #F9FAFB !important; }
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E5E7EB;
    }
    .main .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        max-width: 920px;
    }

    /* ── Header ── */
    .m-header {
        display: flex; justify-content: space-between; align-items: center;
        padding: 4px 0 16px 0;
        border-bottom: 1px solid #E5E7EB;
        margin-bottom: 20px;
    }
    .m-header-title {
        margin: 0; font-size: 24px; font-weight: 700;
        color: #111827; letter-spacing: -0.4px; line-height: 1.2;
    }
    .m-header-sub {
        margin: 4px 0 0 0; font-size: 13px; color: #6B7280; font-weight: 400;
    }
    .m-avatar {
        width: 42px; height: 42px; border-radius: 50%;
        background: #F3F4F6; border: 1px solid #E5E7EB;
        display: inline-flex; align-items: center; justify-content: center;
        font-size: 14px; font-weight: 700; color: #374151;
    }
    .m-avatar-blue {
        width: 46px; height: 46px; border-radius: 50%;
        background: #EFF6FF; border: 2px solid #2563EB;
        display: inline-flex; align-items: center; justify-content: center;
        font-size: 15px; font-weight: 700; color: #2563EB;
        flex-shrink: 0;
    }
    .m-avatar-sm {
        width: 38px; height: 38px; border-radius: 50%;
        background: #F9FAFB; border: 1px solid #E5E7EB;
        display: inline-flex; align-items: center; justify-content: center;
        font-size: 12px; font-weight: 700; color: #2563EB;
        flex-shrink: 0;
    }
    .live-badge {
        display: inline-flex; align-items: center; gap: 6px;
        font-size: 13px; font-weight: 600; color: #16A34A;
    }
    .live-dot {
        width: 8px; height: 8px; background: #22C55E;
        border-radius: 50%; display: inline-block;
    }

    /* ── Section label ── */
    .m-sec-lbl {
        font-size: 13px; font-weight: 700; color: #111827;
        margin: 16px 0 8px 0;
    }
    .m-sec-muted {
        font-size: 13px; font-weight: 600; color: #6B7280;
        margin: 14px 0 8px 0;
    }

    /* ── White Cards ── */
    .m-card {
        background: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }
    .m-hero-route {
        font-size: 11px; font-weight: 600; color: #6B7280;
        text-transform: uppercase; letter-spacing: 0.6px;
    }
    .m-hero-bus {
        font-size: 16px; font-weight: 700; color: #111827;
        margin-top: 4px;
    }
    .m-hero-eta {
        font-size: 42px; font-weight: 800; color: #111827;
        letter-spacing: -1px; line-height: 1.1;
        margin: 14px 0 6px 0;
    }
    .m-hero-sub {
        font-size: 13px; color: #6B7280;
        padding-bottom: 14px;
        border-bottom: 1px solid #F3F4F6;
        margin-bottom: 12px;
    }

    /* ── KPI Strip (Teacher) ── */
    .kpi-strip {
        display: flex; background: #FFFFFF;
        border: 1px solid #E5E7EB; border-radius: 14px;
        padding: 12px 0; margin-bottom: 16px;
    }
    .kpi-cell {
        flex: 1; text-align: center;
        border-right: 1px solid #E5E7EB;
        padding: 2px 6px;
    }
    .kpi-cell:last-child { border-right: none; }
    .kpi-num { font-size: 22px; font-weight: 800; line-height: 1.15; }
    .kpi-lbl { font-size: 11px; color: #6B7280; margin-top: 3px; font-weight: 500; }

    /* ── Pills ── */
    .pill {
        display: inline-block; padding: 3px 11px;
        border-radius: 20px; font-size: 12px; font-weight: 600;
        line-height: 1.4;
    }
    .pill-green { background: #DCFCE7; color: #166534; }
    .pill-blue  { background: #DBEAFE; color: #1E40AF; }
    .pill-amber { background: #FEF3C7; color: #92400E; }
    .pill-red   { background: #FEE2E2; color: #991B1B; }
    .pill-gray  { background: #F3F4F6; color: #4B5563; }

    /* ── Student list rows ── */
    .s-row {
        display: flex; justify-content: space-between; align-items: center;
        padding: 12px 0; border-bottom: 1px solid #F3F4F6;
    }
    .s-row:last-child { border-bottom: none; padding-bottom: 2px; }
    .s-row:first-child { padding-top: 2px; }
    .s-row-left { display: flex; align-items: center; gap: 12px; }
    .s-name { font-size: 14px; font-weight: 600; color: #111827; }
    .s-usn  { font-size: 12px; color: #6B7280; margin-top: 1px; }
    .delay-on  { color: #166534; font-size: 12px; font-weight: 600; }
    .delay-off { color: #92400E; font-size: 12px; font-weight: 600; }
    .delay-bad { color: #991B1B; font-size: 12px; font-weight: 600; }

    /* ── Buttons: Primary = solid dark (#111827), Secondary = clean white ── */
    div.stButton > button {
        border-radius: 10px !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        padding: 10px 14px !important;
        height: auto !important;
        white-space: normal !important;
        transition: all 0.15s ease;
    }
    div.stButton > button[kind="primary"],
    button[data-testid="baseButton-primary"] {
        background-color: #111827 !important;
        color: #FFFFFF !important;
        border: 1px solid #111827 !important;
    }
    div.stButton > button[kind="secondary"],
    button[data-testid="baseButton-secondary"] {
        background-color: #FFFFFF !important;
        color: #374151 !important;
        border: 1px solid #E5E7EB !important;
    }
    div.stButton > button[kind="secondary"]:hover,
    button[data-testid="baseButton-secondary"]:hover {
        background-color: #F3F4F6 !important;
        border-color: #D1D5DB !important;
    }

    /* ── Inputs ── */
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border-color: #E5E7EB !important;
        border-radius: 10px !important;
    }

    /* ── Incident & alt cards ── */
    .incident-box {
        background: #FFFFFF; border: 1px solid #FECACA;
        border-left: 4px solid #EF4444; border-radius: 12px;
        padding: 14px 16px; margin-bottom: 12px;
    }
    .alt-link {
        font-size: 13px; color: #2563EB; font-weight: 500; margin-top: 4px;
    }

    @media (max-width: 768px) {
        .m-header-title { font-size: 20px; }
        .m-hero-eta { font-size: 34px; }
        .kpi-num { font-size: 19px; }
    }
</style>
""", unsafe_allow_html=True)


# Ultra-Fast Cached Engines (Loads in <0.05 seconds)
@st.cache_resource
def get_trip_planner():
    return TransitTripPlanner()

@st.cache_resource
def get_gtfs_engine():
    return GTFSEngine()

@st.cache_resource
def get_commuter_assistant():
    return CommuterAssistantLLM()

planner = get_trip_planner()
gtfs_eng = get_gtfs_engine()
assistant = get_commuter_assistant()

# Cache live vehicle feed for 4s so GPS telemetry smoothly updates in real time
@st.cache_data(ttl=4)
def get_cached_live_buses():
    rt_feed = gtfs_eng.generate_live_gtfs_rt_feed("normal")
    buses = []
    for ent in rt_feed.get("entity", []):
        u = ent["trip_update"]
        v = ent["vehicle"]
        d_val = u.get("delay_minutes", 0)
        b_color = "#EF4444" if d_val > 20 else ("#F59E0B" if d_val >= 10 else "#0284C7")
        buses.append({
            "Label": f"🚌 {ent['id']} ({u['trip']['route_name']})",
            "Bus ID": ent['id'],
            "Route": u['trip']['route_name'],
            "latitude": v["position"]["latitude"],
            "longitude": v["position"]["longitude"],
            "Speed": f"{v['position']['speed_kmh']} km/h",
            "Delay (min)": d_val,
            "Status": u.get("delay_status", "On-Time"),
            "Category": "Live Bus",
            "color": b_color,
            "size": 32
        })
    return buses


# ==============================================================================
# TOP BAR / SIDEBAR: USER & ROLE SELECTOR
# ==============================================================================
st.sidebar.image("https://img.icons8.com/fluency/96/bus.png", width=64)
st.sidebar.title("Campus Transit Portal")

# Allow switching either from the top toggle or the sidebar
col_top_role1, col_top_role2 = st.columns([3, 1])
with col_top_role1:
    portal_choice = st.radio(
        "🔄 Switch Active View:",
        ["🎓 Student Portal (Plan Commute & Status Update)", "🏫 Teacher Portal (Student Radar & Fleet Tracking)"],
        horizontal=True,
        label_visibility="collapsed",
        key="top_portal_choice"
    )
with col_top_role2:
    st.caption("👈 Or use the left sidebar (`>>`)")

is_teacher = ("Teacher" in portal_choice)
active_role = "Teacher Portal" if is_teacher else "Student Portal"

st.sidebar.markdown(f"**Current View:** {'🏫 Teacher Portal' if is_teacher else '🎓 Student Portal'}")

st.sidebar.markdown("---")

if not is_teacher:
    st.sidebar.subheader("👤 Student Profile")
    st.sidebar.caption("💡 Enter your details on the main page under Step 1")
    curr_student_name = st.session_state.get("st_name", "Aditya Hegde")
    curr_student_id = st.session_state.get("st_usn", "4VP22CS014")
    curr_dept = st.session_state.get("st_dept", "CSE (6th Sem)")
    st.sidebar.write(f"**Name:** {curr_student_name}")
    st.sidebar.write(f"**USN:** `{curr_student_id}`")
    st.sidebar.write(f"**Dept:** {curr_dept}")
else:
    st.sidebar.subheader("👨‍🏫 Teacher / Faculty Desk")
    st.sidebar.write("**Faculty In-Charge:** Prof. K. R. Nayak")
    st.sidebar.write("**Department:** Chief Transport Officer / Student Welfare")
    st.sidebar.write("**College:** Govt Engineering College / Campus")

st.sidebar.markdown("---")
st.sidebar.markdown("### 🚨 Emergency Helpline")
st.sidebar.caption("📞 **NWKRTC Bus Stand Enquiry:** 08386-256233")
st.sidebar.caption("📞 **College Transport Coordinator:** +91 8386 220011")
st.sidebar.caption("🚨 **Police Emergency:** 112 | 🚑 **Ambulance:** 108")


stats = tracker.get_commute_stats()
all_incidents = tracker.load_incidents()


def _initials(name: str) -> str:
    parts = [p for p in str(name).strip().split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return (parts[0][:2] if parts else "ST").upper()


# ==============================================================================
# PORTAL 1: STUDENT PORTAL (Matches ui_mockup_student_minimalist.png)
# ==============================================================================
if not is_teacher:
    curr_student_name = st.session_state.get("st_name", "Aditya Hegde")
    curr_student_id = st.session_state.get("st_usn", "4VP22CS014")
    curr_dept = st.session_state.get("st_dept", "CSE (6th Sem)")

    hr = datetime.now().hour
    greeting = "Good morning" if hr < 12 else ("Good afternoon" if hr < 17 else "Good evening")
    first_name = curr_student_name.strip().split()[0] if curr_student_name.strip() else "Student"
    avt = _initials(curr_student_name)

    st.markdown(f"""
    <div class="m-header">
        <div>
            <h1 class="m-header-title">{greeting}, {first_name}</h1>
            <p class="m-header-sub">{curr_student_id} &nbsp;&middot;&nbsp; {curr_dept}</p>
        </div>
        <div class="m-avatar">{avt}</div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("Edit your Name, USN & Department", expanded=False):
        col_id1, col_id2, col_id3 = st.columns([2, 2, 2])
        with col_id1:
            curr_student_name = st.text_input("Full Name", value=curr_student_name, key="input_st_name")
            st.session_state["st_name"] = curr_student_name
        with col_id2:
            curr_student_id = st.text_input("College USN", value=curr_student_id, key="input_st_usn")
            st.session_state["st_usn"] = curr_student_id
        with col_id3:
            dept_options = ["CSE (6th Sem)", "ECE (4th Sem)", "Mech (2nd Sem)", "ISE (6th Sem)", "Civil (4th Sem)", "AI & DS (2nd Sem)"]
            idx_dept = dept_options.index(curr_dept) if curr_dept in dept_options else 0
            curr_dept = st.selectbox("Department", dept_options, index=idx_dept, key="input_st_dept")
            st.session_state["st_dept"] = curr_dept

    # ── Commute status segmented control ───────────────────────────────────────
    st.markdown('<div class="m-sec-lbl">Commute status</div>', unsafe_allow_html=True)

    if "my_state" not in st.session_state:
        st.session_state.my_state = "BOARDED"

    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        if st.button("Waiting", type="primary" if st.session_state.my_state == "WAITING" else "secondary", use_container_width=True, key="btn_w"):
            st.session_state.my_state = "WAITING"
            st.rerun()
    with sc2:
        if st.button("Onboard", type="primary" if st.session_state.my_state == "BOARDED" else "secondary", use_container_width=True, key="btn_b"):
            st.session_state.my_state = "BOARDED"
            st.rerun()
    with sc3:
        if st.button("Reached", type="primary" if st.session_state.my_state == "REACHED" else "secondary", use_container_width=True, key="btn_r"):
            st.session_state.my_state = "REACHED"
            st.rerun()
    with sc4:
        if st.button("Incident", type="primary" if st.session_state.my_state == "STUCK" else "secondary", use_container_width=True, key="btn_s"):
            st.session_state.my_state = "STUCK"
            st.rerun()

    # ── Action form for selected status ────────────────────────────────────────
    if st.session_state.my_state == "WAITING":
        with st.container(border=True):
            c_w1, c_w2, c_w3 = st.columns(3)
            with c_w1:
                wait_stop = st.selectbox("Waiting at stop", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=0)
            with c_w2:
                wait_dest = st.selectbox("Destination", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=8)
            with c_w3:
                wait_delay = st.slider("Expected delay (mins)", 0, 60, 5, step=5, key="w_delay_slider")

            if st.button("Update Teacher Radar (Waiting)", type="primary", key="btn_confirm_wait", use_container_width=True):
                s_info = BUS_STOPS_GEO[wait_stop]
                checkin_time = datetime.now().strftime("%I:%M:%S %p")
                tracker.update_student_commute(
                    student_id=curr_student_id,
                    student_name=curr_student_name,
                    department=curr_dept,
                    commute_state="WAITING",
                    status_label=f"Waiting at {s_info['name']} (since {checkin_time})",
                    origin=s_info['name'],
                    destination=BUS_STOPS_GEO[wait_dest]['name'],
                    bus_number="Upcoming Bus",
                    current_location=s_info['name'],
                    latitude=s_info['lat'],
                    longitude=s_info['lon'],
                    delay_mins=int(wait_delay),
                    timestamp=checkin_time
                )
                st.success(f"Updated at {checkin_time} — Waiting at {s_info['name']} (+{wait_delay}m)")

    elif st.session_state.my_state == "BOARDED":
        with st.container(border=True):
            c_b1, c_b2, c_b3 = st.columns(3)
            with c_b1:
                boarded_bus_no = st.text_input("Bus Number", value="KA-47-F-1204")
            with c_b2:
                boarded_from = st.selectbox("Boarded at", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=0)
            with c_b3:
                approaching_stop = st.selectbox("Currently near", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=5)

            board_delay = st.slider("Bus delay (mins)", min_value=0, max_value=90, value=12, step=1, key="b_delay_slider")
            if st.button("Update Teacher Radar (Onboard)", type="primary", key="btn_confirm_board", use_container_width=True):
                cur_info = BUS_STOPS_GEO[approaching_stop]
                checkin_time = datetime.now().strftime("%I:%M:%S %p")
                tracker.update_student_commute(
                    student_id=curr_student_id,
                    student_name=curr_student_name,
                    department=curr_dept,
                    commute_state="BOARDED",
                    status_label=f"Onboard {boarded_bus_no} (near {cur_info['name']} at {checkin_time})",
                    origin=BUS_STOPS_GEO[boarded_from]['name'],
                    destination="College Campus / Kumta",
                    bus_number=boarded_bus_no,
                    current_location=cur_info['name'],
                    latitude=cur_info['lat'],
                    longitude=cur_info['lon'],
                    delay_mins=int(board_delay),
                    timestamp=checkin_time
                )
                st.success(f"Updated at {checkin_time} — Onboard {boarded_bus_no} (+{board_delay}m delay)")

    elif st.session_state.my_state == "REACHED":
        with st.container(border=True):
            arr_delay = st.slider("Minutes late for college (0 if on time)", 0, 60, 0, step=5, key="arr_delay_slider")
            if st.button("Confirm Safe Arrival at Campus", type="primary", key="btn_confirm_reached", use_container_width=True):
                col_info = BUS_STOPS_GEO["STP_KUM_01"]
                checkin_time = datetime.now().strftime("%I:%M:%S %p")
                tracker.update_student_commute(
                    student_id=curr_student_id,
                    student_name=curr_student_name,
                    department=curr_dept,
                    commute_state="REACHED",
                    status_label=f"Safely Reached College at {checkin_time}",
                    origin="Home Stop",
                    destination="College Campus / Kumta",
                    bus_number="Arrived",
                    current_location="College Campus / Kumta",
                    latitude=col_info['lat'],
                    longitude=col_info['lon'],
                    delay_mins=int(arr_delay),
                    timestamp=checkin_time
                )
                st.success(f"Arrival verified at {checkin_time} for {curr_student_name} ({curr_student_id})")

    elif st.session_state.my_state == "STUCK":
        with st.form("student_incident_upload_form"):
            st.markdown('<div class="m-sec-lbl" style="margin-top:0;">Report Bus Breakdown / Delay Incident</div>', unsafe_allow_html=True)
            col_i1, col_i2, col_i3 = st.columns(3)
            with col_i1:
                inc_choice = st.selectbox(
                    "Issue Type",
                    [
                        "Tyre Puncture",
                        "Bus Breakdown / Engine Failure",
                        "Road Accident / Collision",
                        "Traffic Gridlock / Construction",
                        "Road Block / Landslide",
                        "Heavy Rain / Waterlogging"
                    ]
                )
            with col_i2:
                inc_bus_no = st.text_input("Bus Number", value="KA-47-F-1204")
            with col_i3:
                inc_stop = st.selectbox("Nearest Stop", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=1)

            inc_photo = st.file_uploader("Upload Photo (optional)", type=["jpg", "png", "jpeg"])
            inc_desc = st.text_area("Description", value="Bus had a tyre puncture near Aghanashini turn. Driver fitting spare wheel.", height=70)
            inc_delay_est = st.slider("Estimated extra delay (mins)", 10, 90, 25, step=5)
            submit_inc = st.form_submit_button("Send Incident Report to Teachers", type="primary", use_container_width=True)

        if submit_inc:
            s_geo = BUS_STOPS_GEO[inc_stop]
            photo_bytes = inc_photo.read() if inc_photo else None
            ext = os.path.splitext(inc_photo.name)[1] if inc_photo else ".jpg"
            new_rep = tracker.add_incident(
                student_name=curr_student_name,
                student_id=curr_student_id,
                student_phone="+91 98451 23412",
                department=curr_dept,
                route_code="Kumta_Gokarna",
                route_name="Kumta <-> Gokarna Corridor",
                bus_number=inc_bus_no,
                nearest_stop=s_geo["name"],
                incident_type=inc_choice,
                severity=f"Delay +{inc_delay_est}m",
                estimated_delay_added=inc_delay_est,
                description=inc_desc,
                latitude=s_geo["lat"],
                longitude=s_geo["lon"],
                uploaded_image_bytes=photo_bytes,
                image_ext=ext
            )
            st.error(f"Incident #{new_rep['id']} sent to teachers with GPS coordinates.")

    # ── Capture Live GPS from query_params & sync to Map + Teacher Radar ──────
    try:
        qp_lat = st.query_params.get("gps_lat")
        qp_lon = st.query_params.get("gps_lon")
        if qp_lat and qp_lon:
            st.session_state["live_gps_lat"] = float(qp_lat)
            st.session_state["live_gps_lon"] = float(qp_lon)
    except Exception:
        pass

    live_lat = st.session_state.get("live_gps_lat")
    live_lon = st.session_state.get("live_gps_lon")
    default_orig_idx = 0

    if live_lat is not None and live_lon is not None:
        nearest_info = find_nearest_stop_and_next_bus(live_lat, live_lon)
        stop_keys = list(BUS_STOPS_GEO.keys())
        if nearest_info["stop_id"] in stop_keys:
            default_orig_idx = stop_keys.index(nearest_info["stop_id"])

        gps_sig = f"{curr_student_id}:{live_lat:.4f},{live_lon:.4f}"
        if st.session_state.get("_last_gps_synced") != gps_sig:
            checkin_time = datetime.now().strftime("%I:%M:%S %p")
            tracker.update_student_commute(
                student_id=curr_student_id,
                student_name=curr_student_name,
                department=curr_dept,
                commute_state=st.session_state.get("my_state", "WAITING"),
                status_label=f"Live GPS near {nearest_info['stop_name']} ({checkin_time})",
                origin=nearest_info["stop_name"],
                destination="College Campus / Kumta",
                bus_number="Live GPS",
                current_location=f"{nearest_info['stop_name']} (Live GPS)",
                latitude=live_lat,
                longitude=live_lon,
                delay_mins=0,
                timestamp=checkin_time,
            )
            st.session_state["_last_gps_synced"] = gps_sig

    # ── Live GPS Nearest Bus Stand & 1s Ticking Countdown ─────────────────────
    components.html(render_live_gps_countdown_html(), height=175)

    loc_c1, loc_c2 = st.columns([3, 2])
    with loc_c1:
        manual_stop_id = st.selectbox(
            "My Current Location / Nearest Stop:",
            list(BUS_STOPS_GEO.keys()),
            format_func=lambda x: BUS_STOPS_GEO[x]["name"],
            index=default_orig_idx,
            key="student_live_stop_pick",
        )
    with loc_c2:
        st.write("")
        if st.button("Share My Location to Map & Teacher", type="primary", use_container_width=True, key="btn_share_loc"):
            if live_lat is not None and live_lon is not None:
                s_lat, s_lon = live_lat, live_lon
                loc_label = f"{BUS_STOPS_GEO[manual_stop_id]['name']} (Live GPS)"
            else:
                s_info = BUS_STOPS_GEO[manual_stop_id]
                s_lat, s_lon = s_info["lat"], s_info["lon"]
                loc_label = s_info["name"]
            st.session_state["live_gps_lat"] = s_lat
            st.session_state["live_gps_lon"] = s_lon
            checkin_time = datetime.now().strftime("%I:%M:%S %p")
            tracker.update_student_commute(
                student_id=curr_student_id,
                student_name=curr_student_name,
                department=curr_dept,
                commute_state=st.session_state.get("my_state", "WAITING"),
                status_label=f"Live Location: {loc_label} ({checkin_time})",
                origin=BUS_STOPS_GEO[manual_stop_id]["name"],
                destination="College Campus / Kumta",
                bus_number="Live GPS",
                current_location=loc_label,
                latitude=s_lat,
                longitude=s_lon,
                delay_mins=0,
                timestamp=checkin_time,
            )
            st.success(f"Location shared at {checkin_time}: {loc_label} ({s_lat:.4f}°N, {s_lon:.4f}°E)")

    if live_lat is not None and live_lon is not None:
        st.caption(f"Live Location active on Map & Teacher Radar: `{live_lat:.4f}°N, {live_lon:.4f}°E`")

    # ── Route Selection (compact) ──────────────────────────────────────────────
    with st.expander("Route & Time Settings", expanded=False):
        col_orig, col_dest, col_tm = st.columns([2, 2, 2])
        with col_orig:
            plan_orig = st.selectbox("Origin", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=default_orig_idx)
        with col_dest:
            plan_dest = st.selectbox("Destination", list(BUS_STOPS_GEO.keys()), format_func=lambda x: BUS_STOPS_GEO[x]["name"], index=16)
        with col_tm:
            time_mode = st.radio("Clock", ["Real-Time", "Simulation"], horizontal=True)
        sim_time_choice = "08:15 AM"
        if time_mode == "Simulation":
            sim_time_choice = st.selectbox("Departure Time", ["08:15 AM", "09:00 AM", "10:30 AM", "01:30 PM", "04:45 PM", "06:15 PM"], index=0)

    if plan_orig == plan_dest:
        st.warning("Origin and Destination cannot be the same.")
    else:
        def render_live_student_commute(p_orig, p_dest, mode, sim_val):
            now_dt = now_ist()
            t_hhmm = now_dt.strftime("%H:%M") if mode == "Real-Time" else datetime.strptime(sim_val, "%I:%M %p").strftime("%H:%M")
            active_inc_delay = tracker.get_active_incident_delay(p_orig, p_dest)
            plan = planner.plan_trip(p_orig, p_dest, current_time_hhmm=t_hhmm, reported_incident_delay=active_inc_delay)

            delay_val = plan['predicted_delay_mins']
            if delay_val <= 5:
                d_pill = '<span class="pill pill-green">On time</span>'
                d_msg = "On schedule for 1st period"
            elif delay_val <= 20:
                d_pill = f'<span class="pill pill-amber">+{delay_val}m delay</span>'
                d_msg = "Running late for 1st period"
            else:
                d_pill = f'<span class="pill pill-red">+{delay_val}m delay</span>'
                d_msg = "Severe delay — consider alternate route"

            inc_badge = (
                f'<span class="pill pill-red">+{active_inc_delay}m active incident delay</span>'
                if active_inc_delay > 0 else ""
            )

            # ── Hero ETA Card (Matches student mockup) ─────────────────────────
            st.markdown(f"""
            <div class="m-card">
                <div class="m-hero-route">{plan['origin'].upper()} &rarr; {plan['destination'].upper()}</div>
                <div class="m-hero-bus">{plan['bus_number']}</div>
                <div class="m-hero-eta">{plan['bus_arriving_in_mins']} min</div>
                <div class="m-hero-sub">Arriving at {plan['estimated_arrival_at_stop']} &middot; {plan['bus_distance_away_km']} km away &middot; ETA {plan['estimated_destination_eta']}</div>
                <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
                    {d_pill}
                    {inc_badge}
                    <span style="font-size:13px; color:#6B7280;">{d_msg}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # ── Live Route Map Card ────────────────────────────────────────────
            orig_geo = BUS_STOPS_GEO.get(p_orig, {"name": "Origin", "lat": 14.5432, "lon": 74.3188})
            dest_geo = BUS_STOPS_GEO.get(p_dest, {"name": "Destination", "lat": 14.4285, "lon": 74.4187})
            bus_lt = plan.get("bus_lat", round(orig_geo["lat"] + 0.015, 4))
            bus_ln = plan.get("bus_lon", round(orig_geo["lon"] + 0.015, 4))

            st_markers = [
                {"lat": orig_geo["lat"], "lon": orig_geo["lon"], "type": "Student Location",
                 "label": f"Stop: {orig_geo['name']}", "title": f"Your Stop: {orig_geo['name']}",
                 "desc": f"Scheduled: {plan.get('scheduled_departure', '08:15')}"},
                {"lat": bus_lt, "lon": bus_ln, "type": "Live Bus",
                 "label": f"Bus {plan.get('bus_number', 'KA-47-F-1204')}", "title": f"Bus {plan.get('bus_number', 'KA-47-F-1204')}",
                 "desc": f"{plan.get('bus_distance_away_km', 5.2)} km away &bull; ~{plan.get('bus_arriving_in_mins', 10)} mins",
                 "speed": "38 km/h", "delay": delay_val},
                {"lat": dest_geo["lat"], "lon": dest_geo["lon"], "type": "Destination Stop",
                 "label": f"{dest_geo['name']}", "title": f"Destination: {dest_geo['name']}",
                 "desc": f"ETA: {plan.get('estimated_destination_eta', '')}"}
            ]
            cur_live_lat = st.session_state.get("live_gps_lat")
            cur_live_lon = st.session_state.get("live_gps_lon")
            if cur_live_lat is not None and cur_live_lon is not None:
                st_markers.append({
                    "lat": cur_live_lat, "lon": cur_live_lon, "type": "Student Location",
                    "label": f"My Live GPS ({curr_student_name})",
                    "title": f"My Live GPS: {curr_student_name} ({curr_student_id})",
                    "desc": f"Live coordinates synced to Teacher Radar",
                })
            road_paths = get_road_route_polylines(p_orig, p_dest)
            access_pts = []
            if cur_live_lat is not None and cur_live_lon is not None:
                n_info = find_nearest_stop_and_next_bus(cur_live_lat, cur_live_lon)
                ns_geo = BUS_STOPS_GEO.get(n_info["stop_id"], orig_geo)
                access_pts = get_access_route_to_nearest_stop(cur_live_lat, cur_live_lon, ns_geo["lat"], ns_geo["lon"])
            with st.container(border=True):
                st_gmap_html = render_google_map_html(
                    markers=st_markers,
                    primary_route_polyline=road_paths["primary_road"],
                    alternate_routes=road_paths["alternate_routes"],
                    access_route=access_pts,
                    center_lat=orig_geo["lat"], center_lon=orig_geo["lon"],
                    zoom=11, height=320
                )
                components.html(st_gmap_html, height=330)
                st.caption(f"Live GPS updated 4s ago &middot; {bus_lt:.4f}°N, {bus_ln:.4f}°E &middot; Road distance {plan['road_distance_km']} km")

            # ── Faster Alternative Card (Matches student mockup) ───────────────
            if plan.get("multi_modal_options"):
                top_alt = plan["multi_modal_options"][0]
                st.markdown(f"""
                <div class="m-card" style="padding:14px 18px;">
                    <div style="font-size:14px; font-weight:700; color:#111827;">Faster alternative available</div>
                    <div class="alt-link">{top_alt['service_name']} ({top_alt['mode']}) &middot; Saves ~{top_alt['time_saved_min']} mins &rarr;</div>
                </div>
                """, unsafe_allow_html=True)

            with st.expander("View all upcoming buses & alternate transport", expanded=False):
                c_ab, c_am = st.columns(2)
                with c_ab:
                    st.markdown("**Upcoming Timetable Buses**")
                    for ab in plan['alternate_buses']:
                        st.markdown(f"- **{ab['service']}** — `{ab['time']}` ({ab['type']})")
                with c_am:
                    st.markdown("**Train / Ferry / Auto Options**")
                    for alt in plan['multi_modal_options']:
                        st.markdown(f"- **{alt['mode']}**: {alt['service_name']} ({alt['fare']}) — Saves ~{alt['time_saved_min']}m")

        render_live_student_commute(plan_orig, plan_dest, time_mode, sim_time_choice)

    # ── Passenger Commuter Assistant Chatbot (Outside 6s fragment) ─────────────
    with st.expander("Ask Transit Assistant (Uttara Kannada)", expanded=False):
        q_col1, q_col2 = st.columns([4, 1])
        with q_col1:
            user_q = st.text_input(
                "Ask about delays, bus timings, or train/ferry alternatives:",
                placeholder="e.g. Is my bus delayed? or Gokarna to Kumta bus timings",
                key="student_chat_input",
                label_visibility="collapsed",
            )
        with q_col2:
            ask_clicked = st.button("Ask", type="primary", use_container_width=True, key="btn_ask_assistant")

        if ask_clicked or user_q.strip():
            query_text = user_q.strip() or "Is my bus delayed?"
            now_hhmm = now_ist().strftime("%H:%M") if time_mode == "Real-Time" else datetime.strptime(sim_time_choice, "%I:%M %p").strftime("%H:%M")
            ctx_inc_delay = tracker.get_active_incident_delay(plan_orig, plan_dest) if plan_orig != plan_dest else 0
            live_ctx_plan = planner.plan_trip(plan_orig, plan_dest, current_time_hhmm=now_hhmm, reported_incident_delay=ctx_inc_delay) if plan_orig != plan_dest else {}
            ctx = {
                "predicted_delay": live_ctx_plan.get("predicted_delay_mins", 12),
                "route": f"{BUS_STOPS_GEO[plan_orig]['name']} -> {BUS_STOPS_GEO[plan_dest]['name']}",
                "stop": BUS_STOPS_GEO[plan_orig]["name"],
            }
            reply = assistant.answer_query(query_text, context=ctx)
            st.markdown(f'<div class="m-card" style="margin-top:8px;">{reply}</div>', unsafe_allow_html=True)


# ==============================================================================
# PORTAL 2: TEACHER PORTAL (Matches ui_mockup_teacher_mobile_minimalist.png)
# ==============================================================================
else:
    # ── Header ─────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="m-header">
        <div>
            <h1 class="m-header-title">Campus Radar</h1>
            <p class="m-header-sub">Prof. K. R. Nayak &nbsp;&middot;&nbsp; Civil Dept</p>
        </div>
        <div class="live-badge"><span class="live-dot"></span>Live</div>
    </div>
    """, unsafe_allow_html=True)

    # ── 4-Metric KPI Strip ─────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="kpi-strip">
        <div class="kpi-cell">
            <div class="kpi-num" style="color:#166534;">{stats['reached']}</div>
            <div class="kpi-lbl">Reached</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-num" style="color:#1E40AF;">{stats['boarded']}</div>
            <div class="kpi-lbl">Onboard</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-num" style="color:#92400E;">{stats['waiting']}</div>
            <div class="kpi-lbl">Waiting</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-num" style="color:#991B1B;">{stats['stuck']}</div>
            <div class="kpi-lbl">Incident</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    students_list = tracker.load_students()

    # ── Search Bar + Quick Select ──────────────────────────────────────────────
    col_s1, col_s2 = st.columns([3, 2])
    with col_s1:
        search_usn_query = st.text_input(
            "Search student",
            placeholder="Search student USN or name...",
            key="t_search_student_query",
            label_visibility="collapsed"
        )
    with col_s2:
        roster_choices = ["-- All Students --"]
        choice_obj_map = {}
        for s in students_list:
            s_usn = s.get("student_id", "")
            s_nm = s.get("student_name", "Student")
            lbl = f"{s_nm} ({s_usn})"
            roster_choices.append(lbl)
            choice_obj_map[lbl] = s
        dropdown_choice = st.selectbox(
            "Select student",
            roster_choices,
            key="t_select_dropdown_student",
            label_visibility="collapsed"
        )

    isolated_student = None
    if search_usn_query.strip():
        q_term = search_usn_query.strip().lower()
        matched = [s for s in students_list if q_term in s.get("student_id", "").lower() or q_term in s.get("student_name", "").lower()]
        if matched:
            isolated_student = matched[0]
        else:
            st.warning(f"No student found matching '{search_usn_query}'.")
    elif dropdown_choice and not dropdown_choice.startswith("--"):
        isolated_student = choice_obj_map.get(dropdown_choice)

    # Spotlight defaults to first student if none searched (just like the mockup!)
    spotlight = isolated_student if isolated_student else (students_list[0] if students_list else None)

    # ── Student Spotlight Card ─────────────────────────────────────────────────
    if spotlight:
        st.markdown('<div class="m-sec-muted">Student Spotlight</div>', unsafe_allow_html=True)
        iso_name = spotlight.get("student_name", "Student")
        iso_id = spotlight.get("student_id", "USN")
        iso_state = spotlight.get("commute_state", "BOARDED")
        iso_loc = spotlight.get("current_location") or spotlight.get("current_stop", "En Route")
        iso_bus = spotlight.get("bus_number", "KA-47-F-1204")
        iso_delay = int(spotlight.get("delay_mins", 0))
        iso_avt = _initials(iso_name)

        if iso_state == "REACHED":
            st_pill = '<span class="pill pill-green">Reached</span>'
        elif iso_state == "WAITING":
            st_pill = '<span class="pill pill-amber">Waiting</span>'
        elif iso_state == "STUCK":
            st_pill = '<span class="pill pill-red">Incident</span>'
        else:
            st_pill = '<span class="pill pill-blue">Onboard</span>'

        if iso_delay <= 5:
            d_pill = '<span class="pill pill-green">On time</span>'
        elif iso_delay <= 20:
            d_pill = f'<span class="pill pill-amber">+{iso_delay} min delay</span>'
        else:
            d_pill = f'<span class="pill pill-red">+{iso_delay} min delay</span>'

        st.markdown(f"""
        <div class="m-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
                <div style="display:flex; gap:14px; align-items:flex-start;">
                    <div class="m-avatar-blue">{iso_avt}</div>
                    <div>
                        <div style="font-size:17px; font-weight:700; color:#111827;">{iso_name}</div>
                        <div style="font-size:13px; color:#6B7280; margin-bottom:8px;">USN &nbsp;{iso_id}</div>
                        {d_pill}
                    </div>
                </div>
                <div>{st_pill}</div>
            </div>
            <div style="font-size:13px; color:#6B7280; margin-top:14px; padding-top:10px; border-top:1px solid #F3F4F6;">
                &#128205; Near {iso_loc} &nbsp;&middot;&nbsp; Bus {iso_bus}
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_act1, col_act2 = st.columns([4, 1] if isolated_student else [1, 0.001])
        with col_act1:
            if st.button("Issue Late Attendance Pass", type="primary", use_container_width=True, key="btn_issue_iso_exempt"):
                st.success(f"Late attendance pass issued for {iso_name} ({iso_id}) — +{iso_delay}m delay recorded.")
        if isolated_student:
            with col_act2:
                if st.button("Clear", type="secondary", use_container_width=True, key="btn_reset_iso"):
                    st.session_state["t_search_student_query"] = ""
                    st.session_state["t_select_dropdown_student"] = "-- All Students --"
                    st.rerun()

    # ── All Students List Card ─────────────────────────────────────────────────
    display_students = [isolated_student] if isolated_student else students_list
    st.markdown(f"""
    <div style="display:flex; justify-content:space-between; align-items:center; margin:18px 0 8px 0;">
        <span style="font-size:13px; font-weight:600; color:#6B7280;">All Students</span>
        <span style="font-size:13px; font-weight:500; color:#2563EB;">{len(display_students)} tracked</span>
    </div>
    """, unsafe_allow_html=True)

    rows_html = ""
    for s in display_students:
        c_state = s.get("commute_state") or ("REACHED" if "Reached" in s.get("status", "") else ("WAITING" if "Waiting" in s.get("status", "") else ("STUCK" if "Delayed" in s.get("status", "") else "BOARDED")))
        s_name = s.get("student_name", "Student")
        s_id = s.get("student_id", "USN")
        s_delay = int(s.get("delay_mins", 0))
        s_avt = _initials(s_name)

        if c_state == "REACHED":
            sp = '<span class="pill pill-green">Reached</span>'
        elif c_state == "WAITING":
            sp = '<span class="pill pill-amber">Waiting</span>'
        elif c_state == "STUCK":
            sp = '<span class="pill pill-red">Incident</span>'
        else:
            sp = '<span class="pill pill-blue">Onboard</span>'

        if s_delay <= 5:
            dc, dl = "delay-on", "On time"
        elif s_delay <= 20:
            dc, dl = "delay-off", f"+{s_delay} min"
        else:
            dc, dl = "delay-bad", f"+{s_delay} min"

        rows_html += (
            f'<div class="s-row">'
            f'<div class="s-row-left">'
            f'<div class="m-avatar-sm">{s_avt}</div>'
            f'<div><div class="s-name">{s_name}</div><div class="s-usn">{s_id}</div></div>'
            f'</div>'
            f'<div style="text-align:right;">{sp}<br>'
            f'<span class="{dc}" style="display:inline-block; margin-top:4px;">{dl}</span></div>'
            f'</div>'
        )

    st.markdown(f'<div class="m-card" style="padding:12px 18px;">{rows_html}</div>', unsafe_allow_html=True)

    # ── Live Bus Delay Summary Card ────────────────────────────────────────────
    avg_d = stats.get("avg_delay_mins", 0)
    affected = stats.get("delayed_count", 0)
    st.markdown(f"""
    <div class="m-card">
        <div style="font-size:15px; font-weight:700; color:#111827;">Live Bus Delay Summary</div>
        <div style="font-size:13px; color:#6B7280; margin:4px 0 10px 0;">Bus KA-47-F-1204 &nbsp;&middot;&nbsp; NWKRTC Corridor</div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <span class="pill pill-amber">+{avg_d} min avg delay</span>
            <span class="pill pill-gray">{affected} students affected</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Clean Tabs for Radar Map, Fleet, & Incidents ───────────────────────────
    tab_map, tab_fleet, tab_inc = st.tabs(["Live Radar Map", "Bus Fleet", f"Incidents ({len(all_incidents)})"])

    raw_buses = get_cached_live_buses()
    live_buses = [{
        "lat": b["latitude"], "lon": b["longitude"], "type": "Live Bus", "Category": "Live Bus",
        "label": f"{b['Bus ID']} ({b['Route']})", "title": f"Bus {b['Bus ID']} - {b['Route']}",
        "desc": f"Status: {b['Status']}", "speed": b["Speed"], "delay": b["Delay (min)"],
        "Bus ID": b["Bus ID"], "Route": b["Route"], "Speed": b["Speed"],
        "Delay (min)": b["Delay (min)"], "Status": b["Status"]
    } for b in raw_buses]

    with tab_map:
        student_markers = [{
            "lat": s.get("latitude", 14.4312), "lon": s.get("longitude", 74.4215),
            "type": "Student", "Category": "Student", "label": s.get("student_name", "Student"),
            "title": f"{s.get('student_name', 'Student')} ({s.get('student_id', 'USN')})",
            "desc": f"Delay: +{int(s.get('delay_mins', 0))}m"
        } for s in students_list]

        incident_markers = [{
            "lat": inc["latitude"], "lon": inc["longitude"], "type": "Incident", "Category": "Incident",
            "label": inc["incident_type"].split()[0], "title": inc["incident_type"],
            "desc": inc.get("description", "")
        } for inc in all_incidents]

        if isolated_student:
            map_dataset = [{
                "lat": float(isolated_student.get("latitude", 14.4312)),
                "lon": float(isolated_student.get("longitude", 74.4215)),
                "type": "Student", "Category": "Student",
                "label": isolated_student.get("student_name", "Student"),
                "title": f"{isolated_student.get('student_name', 'Student')} ({isolated_student.get('student_id', '')})",
                "desc": f"Delay: +{isolated_student.get('delay_mins', 0)} mins"
            }]
            c_lat, c_lon, c_zoom = map_dataset[0]["lat"], map_dataset[0]["lon"], 13
        else:
            map_dataset = live_buses + student_markers + incident_markers
            c_lat, c_lon, c_zoom = 14.5050, 74.3850, 10

        corridor_paths = get_road_route_polylines("STP_KAR_01", "STP_BHA_01")
        t_gmap_html = render_google_map_html(
            markers=map_dataset, primary_route_polyline=corridor_paths["primary_road"],
            alternate_routes=corridor_paths["alternate_routes"], center_lat=c_lat, center_lon=c_lon,
            zoom=c_zoom, height=400
        )
        components.html(t_gmap_html, height=410)

    with tab_fleet:
        df_live_bus_tbl = pd.DataFrame(live_buses)[["Bus ID", "Route", "Speed", "Delay (min)", "Status"]]
        st.dataframe(df_live_bus_tbl, use_container_width=True, height=280)

    with tab_inc:
        if not all_incidents:
            st.markdown('<div class="m-card"><p style="color:#6B7280; margin:0;">No active incidents — all routes operating smoothly.</p></div>', unsafe_allow_html=True)
        else:
            for inc in all_incidents:
                photo_file = inc.get("photo_filename")
                photo_path = os.path.join(tracker.UPLOADS_DIR, photo_file) if photo_file else None
                col_inc_txt, col_inc_img = st.columns([2, 1])
                with col_inc_txt:
                    st.markdown(f"""
                    <div class="incident-box">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                            <span style="font-size:15px; font-weight:700; color:#991B1B;">{inc['incident_type']}</span>
                            <span class="pill pill-gray">{inc['latitude']:.4f}°N, {inc['longitude']:.4f}°E</span>
                        </div>
                        <div style="font-size:13px; color:#111827;"><b>{inc['student_name']}</b> ({inc['student_id']}) &middot; {inc.get('bus_number', 'NWKRTC')}</div>
                        <div style="font-size:13px; color:#6B7280; margin-top:4px;">{inc.get('description', '')}</div>
                        <div style="font-size:12px; color:#991B1B; margin-top:6px; font-weight:600;">+{inc.get('estimated_delay_added', 25)} min delay &middot; {inc.get('reported_at', '')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_inc_img:
                    if photo_path and os.path.exists(photo_path):
                        st.image(photo_path, caption=inc['student_name'], use_container_width=True)
