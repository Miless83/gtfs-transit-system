import sys
import os

sys.path.insert(0, r"D:\gtfs_transit_system")
from simple_pdf_writer import SimplePDF

def build_pdf():
    pdf_path = r"D:\gtfs_transit_system\Mini_Project_Review_Report.pdf"
    pdf = SimplePDF(pdf_path, title="Mini-Project Comprehensive Review Report")

    # Cover / Header
    pdf.add_title(
        "MINI-PROJECT COMPREHENSIVE REVIEW REPORT",
        subtitle="Real-Time GTFS Transit Intelligence with Spatial-Temporal Bus Delay Forecasting & Dynamic Commute Routing"
    )

    pdf.add_paragraph("Domain: Intelligent Transportation Systems (ITS) & Campus Transit Safety", bold=True, color=(0.1, 0.2, 0.4))
    pdf.add_paragraph("Target Division: Uttara Kannada NH-66 Coastal Transit Corridor (NWKRTC / KSRTC)", color=(0.3, 0.3, 0.3))
    pdf.add_paragraph("Date: November 2026 | Evaluation: Mini-Project Review & Viva Voce", color=(0.3, 0.3, 0.3))
    pdf.add_paragraph("Note: Explanations are written in simple, intuitive language for clear evaluation.", color=(0.2, 0.45, 0.2))

    # =========================================================================
    # SECTION 1 (25 MARKS)
    # =========================================================================
    pdf.add_section("Clarity on Problem, Existing Gaps & Novelty", "25 Marks")

    # Q1
    pdf.add_question(1, "What exact real-world problem are you solving, and why does it still exist?")
    pdf.add_paragraph("In coastal and semi-urban districts like Uttara Kannada (Gokarna, Kumta, Honnavar, Bhatkal), college students and daily commuters suffer from unpredictable bus delays (20 to 60+ minutes) due to highway road-widening, coastal monsoon showers, and single-lane bottlenecks.")
    pdf.add_paragraph("Why it still exists today:", bold=True)
    pdf.add_bullet("1. The Bird vs. Bus Fallacy (Euclidean Trap):", "Most navigation apps calculate distance as a straight line like a flying bird. But buses must curve around river estuaries and hills. In coastal areas, real road distance is up to 1.62x longer than straight-line distance!")
    pdf.add_bullet("2. The Domino Effect (Cascading Delays):", "Public transit is sequential. If a bus loses 15 minutes at Stop 1, that delay compounds at Stop 5. Standard apps only show static timetables or delayed GPS dots without predicting cascading propagation.")
    pdf.add_bullet("3. Lack of Institutional Linkage:", "When students arrive late because of a tyre puncture or highway jam, professors have zero verified proof. Students are unfairly marked absent and lose exam eligibility.")
    pdf.add_callout(
        "Imagine ordering a pizza. A map shows the pizza shop is 2 km away, but there is a wide river in between with no bridge! The delivery boy has to drive 10 km around the river. That is why ordinary apps fail in coastal areas -- they measure straight lines, while we measure real asphalt roads!",
        title="KID-SIMPLE EXPLANATION (The River & Pizza Delivery)"
    )

    # Q2
    pdf.add_question(2, "Name two existing systems solving this problem and state their exact limitations.")
    headers_q2 = ["Existing System", "How It Operates", "Fatal Limitations"]
    rows_q2 = [
        ["1. Google Maps / Apple Maps", "Uses smartphone car speed probes.", "Treats buses like cars. Ignores passenger crowd boarding, sequential stop slack, and has no institutional college attendance link."],
        ["2. Chalo / Where Is My Train", "Passive GPS tracker on city transit.", "Purely reactive (shows where bus is, not what delay will be 3 stops ahead). Fails completely in non-metro regional divisions with zero failover."]
    ]
    pdf.add_table(headers_q2, rows_q2, [130, 150, 225])

    # Q3
    pdf.add_question(3, "What is your project's core novelty? Why should a user switch?")
    pdf.add_bullet("1. Physical OSM Road Network Graph Snapping:", "We map bus stops onto physical OpenStreetMap street segments to measure actual road geometry, physical curvature, and the Network Tortuosity Index (tau = d_road / d_euc).")
    pdf.add_bullet("2. Multi-Hop Spatial-Temporal Lag Memory:", "Instead of looking at isolated stops, our model remembers delays at stop (t-1) and stop (t-2) to forecast cascading congestion downstream.")
    pdf.add_bullet("3. Bi-Directional Safety Command Center:", "Students check in with Name & USN. Teachers can type a specific USN (e.g. 4VP22CS014) to isolate that student's location, see their bus delay, and issue an official 1-Click Late Attendance Pass.")
    pdf.add_bullet("4. Proactive Multi-Modal Alternative Solver:", "When delay exceeds 20 minutes, it automatically routes commuters to Konkan Railway DEMU trains (saves 45 mins) or river ferries (saves 34 km road detour).")

    # =========================================================================
    # SECTION 2 (50 MARKS)
    # =========================================================================
    pdf.add_section("Depth of Algorithmic / Model Understanding", "50 Marks")

    # Q4
    pdf.add_question(4, "Which specific model or algorithm are you using, and why over alternatives?")
    pdf.add_callout(
        "Crucial Review Point: Delay is NOT predicted by an LLM hallucinating numbers! A fast LightGBM regression model computes the exact minutes (e.g. 24.5 mins). Then, our Lightweight LLM Assistant explains the bottleneck in plain English and finds alternative trains or ferries.",
        title="IMPORTANT DISTINCTION: ML MODEL vs LLM"
    )
    pdf.add_paragraph("We benchmarked 5 distinct machine learning algorithms on 15,000 spatial-temporal trips:")
    headers_ml = ["Algorithm Tested", "MAE (mins)", "RMSE (mins)", "R2 Score", "Accuracy", "F1-Score"]
    rows_ml = [
        ["Linear Regression (Baseline)", "1.562", "2.172", "0.925", "92.4%", "0.903"],
        ["Random Forest Regressor", "1.061", "1.334", "0.972", "92.9%", "0.909"],
        ["Gradient Boosting (GBM)", "0.994", "1.244", "0.975", "91.4%", "0.897"],
        ["XGBoost Regressor", "1.005", "1.263", "0.975", "93.6%", "0.919"],
        ["LightGBM (Spatial-Temporal)", "0.992", "1.247", "0.975", "93.7%", "0.920"]
    ]
    pdf.add_table(headers_ml, rows_ml, [150, 70, 70, 70, 70, 75])
    pdf.add_paragraph("Why LightGBM was chosen: Best Mean Absolute Error (0.992 mins, under 60 seconds error), fastest sub-millisecond inference (<1 ms), and histogram-based splitting that handles non-linear road bottlenecks without memory bloat.")

    # Q5
    pdf.add_question(5, "What exact raw data does the system take, and how is it preprocessed?")
    pdf.add_paragraph("1. Raw GTFS Specifications: 6 standard transit feed files (agency, routes, trips, stops, stop_times, shapes).")
    pdf.add_paragraph("2. Authentic NWKRTC Timetables: Digitized official schedules across 8 regional corridor bus boards.")
    pdf.add_paragraph("3. 17 Physical Engineered Features Extracted from Raw Data:")
    pdf.add_bullet("Temporal Context:", "hour_of_day, day_of_week, is_weekend, is_peak_hour (8-10 AM, 5-8 PM).")
    pdf.add_bullet("Road Geometry:", "road_segment_distance_km, euclidean_distance_km, tortuosity_ratio, road_type, num_intersections.")
    pdf.add_bullet("Cascading Lag Memory:", "lag_delay_prev_stop (t-1), lag_delay_2prev_stops (t-2), 3-stop rolling average, delay acceleration.")
    pdf.add_bullet("Environmental:", "weather_condition (Clear, Rain, Monsoon, Fog), traffic_congestion_factor, crowd_index.")

    # Q6
    pdf.add_question(6, "Step-by-step explanation: How does your model process input internally?")
    pdf.add_bullet("Step 1 (Spatial Graph Snapping):", "Dijkstra's shortest path snaps departure and arrival stops to OSM road coordinates, computing true physical road length and tortuosity.")
    pdf.add_bullet("Step 2 (Lag Window Retrieval):", "Retrieves delay metrics from the two previous upstream stops (t-1 and t-2).")
    pdf.add_bullet("Step 3 (Mathematical Propagation Calculation):", "Applies D_k = max(0, gamma * D_{k-1} + delta_t_slowdown(road, tau, c) + delta_t_weather + delta_t_dwell - t_slack).")
    pdf.add_bullet("Step 4 (Dual-Head Inference):", "LightGBM Regressor outputs continuous delay (e.g. 24.5m); Classifier outputs status class (On-Time / Moderate / Severe).")
    pdf.add_bullet("Step 5 (Proactive Decision Trigger):", "If delay > 20 mins, triggers Commuter Assistant LLM to generate alternative multi-modal travel paths.")

    # Q7
    pdf.add_question(7, "What output does it produce, and how do you measure performance?")
    pdf.add_bullet("Outputs:", "Continuous delay minutes, ETA timestamps, punctuality badges (On-Time / Late by +Xm), and isolated student safety telemetry.")
    pdf.add_bullet("Evaluation Metrics Stored on Disk:", "MAE: 0.992 mins | RMSE: 1.247 mins | R2: 0.975 | Accuracy: 93.7% | Macro F1: 0.920.")
    pdf.add_paragraph("Ablation Study (Scientific Proof of Innovation):", bold=True)
    headers_ab = ["Experimental Stage", "Features Provided", "MAE", "Error Reduction"]
    rows_ab = [
        ["Baseline (Euclidean Only)", "Straight line distance + hour", "2.98 mins", "0.0% (Baseline)"],
        ["+ OSM Physical Road Graph", "Physical road km + tortuosity + type", "2.56 mins", "14.3% Error Reduction"],
        ["+ Full Cascading Lag Windows", "Physical road + lag (t-1, t-2) + weather", "0.99 mins", "66.7% Error Reduction"]
    ]
    pdf.add_table(headers_ab, rows_ab, [160, 180, 75, 90])

    # =========================================================================
    # SECTION 3 (25 MARKS)
    # =========================================================================
    pdf.add_section("Prototype, Customer & Business Value", "25 Marks")

    # Q8
    pdf.add_question(8, "Who is your exact paying customer vs end-user, and what single biggest pain point is solved?")
    pdf.add_bullet("Paying Customer (B2B / B2G):", "College Administrations (Govt Engineering College, SDM, VTU autonomous institutions) and Regional Transit Divisions (NWKRTC/KSRTC).")
    pdf.add_bullet("End-Users:", "Students (commute certainty, academic safety) and Faculty / Attendance Coordinators (instant delay verification).")
    pdf.add_bullet("Single Biggest Pain Point Solved:", "Academic attendance loss & dispute friction. Students stuck in legitimate breakdowns receive verifiable geotagged exemption passes, saving 45 minutes of transit travel time through automated failover and eliminating attendance disputes.")

    # Multi-Language Polyglot Guide
    pdf.add_section("Polyglot Architecture: Which Language Is Used for What", "Architecture")
    headers_lang = ["Language", "Directory / File", "Exact Role & Responsibility"]
    rows_lang = [
        ["Python 3.10+", "app.py & src/", "Streamlit reactive web UI, LightGBM ML delay engine, GTFS generator, and incident tracker."],
        ["HTML5 / JS / CSS", "web_html/", "Zero-dependency client with Leaflet Google Maps radar, running in any browser with no Python."],
        ["C (C99)", "src_c/gtfs_engine.c", "Ultra-fast Haversine spatial geodesic distance engine and binary search timetable lookups."],
        ["C++ (C++17)", "src_cpp/TransitRouter.cpp", "Object-oriented corridor graph routing and multi-modal transfer solver (trains & ferries)."],
        ["Java (SE 11+)", "src_java/", "Enterprise REST transit microservice backend and JSON data interchange endpoints."]
    ]
    pdf.add_table(headers_lang, rows_lang, [100, 130, 275])

    pdf.add_paragraph("Maps & API Keys: Leaflet.js rendering direct Google Maps Roadmap & Satellite hybrid tiles. Zero API Keys and Zero Billing required (100% free and portable).", bold=True, color=(0.1, 0.4, 0.1))

    # Save
    pdf.save()
    return pdf_path

if __name__ == "__main__":
    build_pdf()
