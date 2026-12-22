"""Automated tests for src/transit_trip_planner.py."""

import os
import pandas as pd

from src.feature_engineering import FEATURE_COLUMNS
from src.transit_trip_planner import TransitTripPlanner


EXPECTED_PLAN_KEYS = {
    "origin",
    "destination",
    "road_distance_km",
    "scheduled_departure",
    "wait_time_mins",
    "bus_number",
    "bus_live_location",
    "bus_distance_away_km",
    "bus_arriving_in_mins",
    "predicted_delay_mins",
    "ml_model_used",
    "delay_class",
    "is_severe_delay",
    "total_travel_time_mins",
    "estimated_arrival_at_stop",
    "estimated_destination_eta",
    "alternate_buses",
    "multi_modal_options",
    "map_points",
    "bus_lat",
    "bus_lon",
}


def test_build_ml_features_matches_17_feature_columns():
    planner = TransitTripPlanner()
    spatial = {
        "road_distance_km": 22.4,
        "euclidean_distance_km": 16.5,
        "tortuosity_ratio": 1.36,
        "dominant_road_type": "secondary",
        "total_intersections": 6,
    }

    peak_df = planner._build_ml_features(
        spatial=spatial,
        current_time_hhmm="08:15",
        base_travel_mins=38,
        weather_cond="Clear",
        reported_incident_delay=0,
    )
    incident_df = planner._build_ml_features(
        spatial=spatial,
        current_time_hhmm="13:30",
        base_travel_mins=38,
        weather_cond="Heavy Monsoon",
        reported_incident_delay=25,
    )

    assert isinstance(peak_df, pd.DataFrame)
    assert peak_df.shape == (1, 17)
    assert len(FEATURE_COLUMNS) == 17
    assert list(peak_df.columns) == FEATURE_COLUMNS
    assert int(peak_df["is_peak_hour"].iloc[0]) == 1
    assert int(incident_df["is_peak_hour"].iloc[0]) == 0
    assert float(incident_df["lag_delay_prev_stop"].iloc[0]) > float(
        peak_df["lag_delay_prev_stop"].iloc[0]
    )


def test_plan_trip_with_lightgbm_or_fallback(mock_clear_weather):
    planner = TransitTripPlanner()
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    reg_exists = os.path.exists(
        os.path.join(repo_root, "data", "models", "lgb_regressor.joblib")
    )
    clf_exists = os.path.exists(
        os.path.join(repo_root, "data", "models", "lgb_classifier.joblib")
    )

    if reg_exists:
        assert planner.lgb_reg is not None
    if clf_exists:
        assert planner.lgb_clf is not None

    plan = planner.plan_trip("STP_GOK_01", "STP_KUM_01", current_time_hhmm="08:15")

    assert EXPECTED_PLAN_KEYS.issubset(plan.keys())
    assert plan["road_distance_km"] > 0
    assert plan["bus_arriving_in_mins"] >= 1
    assert plan["total_travel_time_mins"] >= 10
    assert len(plan["map_points"]) == 3
    assert len(plan["multi_modal_options"]) >= 1
    assert len(plan["alternate_buses"]) >= 1

    if reg_exists:
        assert plan["ml_model_used"] == "LightGBM Regressor (lgb_regressor.joblib)"
    else:
        assert plan["ml_model_used"] == "Fallback"


def test_plan_trip_fallback_when_models_missing(mock_clear_weather):
    planner = TransitTripPlanner()
    planner.lgb_reg = None
    planner.lgb_clf = None

    plan = planner.plan_trip(
        "STP_GOK_01",
        "STP_KUM_01",
        current_time_hhmm="08:15",
        reported_incident_delay=0,
    )

    assert plan["ml_model_used"] == "Fallback"
    assert plan["predicted_delay_mins"] == 4
    assert plan["delay_class"] == 0
    assert plan["is_severe_delay"] is False


def test_incident_delay_increases_predicted_delay_and_triggers_severe(mock_clear_weather):
    planner = TransitTripPlanner()

    baseline = planner.plan_trip(
        "STP_GOK_01",
        "STP_KUM_01",
        current_time_hhmm="08:15",
        reported_incident_delay=0,
    )
    impacted = planner.plan_trip(
        "STP_GOK_01",
        "STP_KUM_01",
        current_time_hhmm="08:15",
        reported_incident_delay=25,
    )

    assert impacted["predicted_delay_mins"] > baseline["predicted_delay_mins"]
    assert impacted["predicted_delay_mins"] >= 25
    assert impacted["is_severe_delay"] is True


def test_plan_trip_unknown_stops_returns_valid_plan(mock_clear_weather):
    planner = TransitTripPlanner()

    plan = planner.plan_trip(
        "STP_UNKNOWN_ORIGIN",
        "STP_UNKNOWN_DEST",
        current_time_hhmm="10:30",
    )

    assert EXPECTED_PLAN_KEYS.issubset(plan.keys())
    assert plan["origin"] == "STP_UNKNOWN_ORIGIN"
    assert plan["destination"] == "STP_UNKNOWN_DEST"
    assert plan["road_distance_km"] > 0
    assert len(plan["multi_modal_options"]) >= 1
