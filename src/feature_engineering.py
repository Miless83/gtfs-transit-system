"""
Spatial-Temporal Feature Engineering & Dataset Generation
Extracts lag-window spatial features, cascading route congestion,
road-segment network attributes vs Euclidean distance.
"""

import os
import random
import math
import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from src.spatial_road_graph import BUS_STOPS_GEO, SpatialRoadNetworkGraph

ROAD_TYPE_MAP = {
    "residential": 0,
    "unclassified": 0,
    "tertiary": 1,
    "urban_terminal": 1,
    "secondary": 2,
    "primary": 3,
    "trunk": 3
}

WEATHER_MAP = {
    "Clear": 0,
    "Moderate Rain": 1,
    "Heavy Monsoon": 2,
    "Coastal Fog": 3
}

def generate_spatial_temporal_dataset(num_samples: int = 15000, random_seed: int = 42) -> pd.DataFrame:
    """
    Synthesizes realistic historical transit telemetry with cascading route congestion,
    spatial road network graph metrics, lag windows, weather, and traffic variations.
    """
    np.random.seed(random_seed)
    random.seed(random_seed)
    road_net = SpatialRoadNetworkGraph()

    stop_keys = list(BUS_STOPS_GEO.keys())
    records = []

    # Common transit corridors
    corridors = [
        ["STP_GOK_01", "STP_GOK_CHK", "STP_MAD_01", "STP_KUM_01"],
        ["STP_KUM_01", "STP_MAD_01", "STP_GAN_01", "STP_ANK_01", "STP_KAR_01"],
        ["STP_GOK_01", "STP_GOK_CHK", "STP_BEL_01", "STP_TAD_01", "STP_AGR_01"],
        ["STP_KUM_01", "STP_HEG_01", "STP_KAP_01", "STP_AGH_01"],
        ["STP_KUM_01", "STP_HON_01", "STP_BHA_01"],
        ["STP_KUM_01", "STP_YAN_01", "STP_SID_01"]
    ]

    for i in range(num_samples):
        corridor = random.choice(corridors)
        stop_seq_len = len(corridor)
        stop_idx = random.randint(1, stop_seq_len - 1)

        prev_stop = corridor[stop_idx - 1]
        curr_stop = corridor[stop_idx]
        prev_prev_stop = corridor[stop_idx - 2] if stop_idx >= 2 else prev_stop

        # Temporal Context
        hour = random.choices(
            population=list(range(6, 23)),
            weights=[3, 6, 12, 14, 10, 8, 8, 8, 7, 6, 8, 14, 15, 12, 8, 5, 3] # Peak at 8-10 AM & 5-8 PM
        )[0]
        day_of_week = random.randint(0, 6) # 0=Mon, 6=Sun
        is_weekend = 1 if day_of_week >= 5 else 0
        is_peak_hour = 1 if (8 <= hour <= 10 or 17 <= hour <= 20) else 0

        # Weather Condition
        weather_p = [0.60, 0.22, 0.13, 0.05] if is_weekend == 0 else [0.65, 0.20, 0.10, 0.05]
        weather_cond = np.random.choice(["Clear", "Moderate Rain", "Heavy Monsoon", "Coastal Fog"], p=weather_p)
        weather_enc = WEATHER_MAP[weather_cond]

        # Spatial Road Network Graph Metrics
        metrics = road_net.compute_segment_metrics(prev_stop, curr_stop)
        road_dist = metrics["road_distance_km"]
        euclidean_dist = metrics["euclidean_distance_km"]
        tortuosity = metrics["tortuosity_ratio"]
        road_type_enc = ROAD_TYPE_MAP.get(metrics["dominant_road_type"], 2)
        intersections = metrics["total_intersections"]
        free_flow_speed = metrics["estimated_free_flow_speed_kmh"]

        # Base scheduled travel time
        scheduled_travel_time_min = max(5, int((road_dist / max(free_flow_speed, 20.0)) * 60) + 1)

        # Cascading Delay Simulation
        # Delay at previous stops (lag-window features)
        lag_2prev = max(0.0, np.random.exponential(scale=3.5))
        if is_peak_hour:
            lag_2prev += np.random.uniform(2.0, 7.0)

        # Delay cascades from t-2 to t-1
        cascading_shock = np.random.normal(loc=1.2, scale=1.5)
        lag_prev = max(0.0, (0.85 * lag_2prev) + cascading_shock)

        rolling_avg_delay = (lag_prev + lag_2prev) / 2.0
        delay_accel = lag_prev - lag_2prev

        # Congestion factor (0.0 to 1.0)
        base_congestion = 0.2
        if is_peak_hour:
            base_congestion += 0.35
        if is_weekend and "GOK" in prev_stop: # Tourist beach congestion
            base_congestion += 0.25
        if weather_enc == 2: # Heavy monsoon
            base_congestion += 0.30
        congestion_factor = min(1.0, max(0.05, base_congestion + np.random.normal(0, 0.08)))

        # Boarding passenger crowd index
        crowd_index = 1.0 + (0.8 if is_peak_hour else 0.2) + (0.5 if "01" in curr_stop else 0.0)

        # Actual delay at current stop (target)
        # Cascades from lag_prev + slowdown on current road segment
        segment_slowdown_min = (road_dist * tortuosity * 0.45 * congestion_factor)
        weather_penalty_min = (weather_enc * 2.8)
        dwell_delay_min = (crowd_index - 1.0) * 2.2
        buffer_recovery_min = 2.0 if not is_peak_hour else 0.5 # Scheduled buffer slack

        actual_delay = max(
            0.0,
            (0.88 * lag_prev) + segment_slowdown_min + weather_penalty_min + dwell_delay_min - buffer_recovery_min + np.random.normal(0, 1.2)
        )
        actual_delay = round(actual_delay, 2)

        # Categorize delay class
        if actual_delay < 5.0:
            delay_class = 0 # On-Time
        elif actual_delay <= 20.0:
            delay_class = 1 # Moderate Delay
        else:
            delay_class = 2 # Severe Delay (>20 min)

        records.append({
            "route_corridor": f"{BUS_STOPS_GEO[prev_stop]['name']} -> {BUS_STOPS_GEO[curr_stop]['name']}",
            "origin_stop_id": prev_stop,
            "destination_stop_id": curr_stop,
            "hour_of_day": hour,
            "day_of_week": day_of_week,
            "is_weekend": is_weekend,
            "is_peak_hour": is_peak_hour,
            "weather_condition": weather_cond,
            "weather_encoded": weather_enc,
            "road_segment_distance_km": road_dist,
            "euclidean_distance_km": euclidean_dist,
            "tortuosity_ratio": tortuosity,
            "dominant_road_type": metrics["dominant_road_type"],
            "road_type_encoded": road_type_enc,
            "num_intersections": intersections,
            "free_flow_speed_kmh": free_flow_speed,
            "scheduled_travel_time_min": scheduled_travel_time_min,
            "traffic_congestion_factor": round(congestion_factor, 3),
            "passenger_crowd_index": round(crowd_index, 2),
            "lag_delay_prev_stop": round(lag_prev, 2),
            "lag_delay_2prev_stops": round(lag_2prev, 2),
            "lag_delay_rolling_avg_3stops": round(rolling_avg_delay, 2),
            "delay_acceleration": round(delay_accel, 2),
            "target_delay_minutes": actual_delay,
            "target_delay_class": delay_class
        })

    df = pd.DataFrame(records)
    return df

FEATURE_COLUMNS = [
    "hour_of_day",
    "day_of_week",
    "is_weekend",
    "is_peak_hour",
    "weather_encoded",
    "road_segment_distance_km",
    "euclidean_distance_km",
    "tortuosity_ratio",
    "road_type_encoded",
    "num_intersections",
    "scheduled_travel_time_min",
    "traffic_congestion_factor",
    "passenger_crowd_index",
    "lag_delay_prev_stop",
    "lag_delay_2prev_stops",
    "lag_delay_rolling_avg_3stops",
    "delay_acceleration"
]

def save_historical_dataset(csv_path: str = os.path.join(BASE_DIR, "data", "historical_bus_delays.csv")):
    os.makedirs(os.path.dirname(os.path.abspath(csv_path)), exist_ok=True)
    df = generate_spatial_temporal_dataset(num_samples=15000)
    df.to_csv(csv_path, index=False)
    print(f"Historical bus delays dataset saved to {csv_path} with {len(df)} samples.")
    return df

if __name__ == "__main__":
    df = save_historical_dataset()
    print("Dataset Summary:")
    print(df[["target_delay_minutes", "target_delay_class", "road_segment_distance_km", "tortuosity_ratio"]].describe())
    print("\nClass distribution:")
    print(df["target_delay_class"].value_counts(normalize=True))
