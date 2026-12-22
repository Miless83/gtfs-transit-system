"""Automated tests for src/live_location_widget.py."""

from src.live_location_widget import (
    find_nearest_stop_and_next_bus,
    render_live_gps_countdown_html,
)


def test_find_nearest_stop_kumta_and_gokarna():
    kumta_res = find_nearest_stop_and_next_bus(14.4286, 74.4188, current_time_hhmm="08:00")
    assert kumta_res["stop_id"] == "STP_KUM_01"
    assert "Kumta" in kumta_res["stop_name"]
    assert kumta_res["distance_km"] < 0.2
    assert kumta_res["next_departure"] != "--:--"

    gok_res = find_nearest_stop_and_next_bus(14.5460, 74.3191, current_time_hhmm="08:00")
    assert gok_res["stop_id"] == "STP_GOK_01"
    assert "Gokarna" in gok_res["stop_name"]
    assert gok_res["distance_km"] < 0.2


def test_render_live_gps_countdown_html_contains_geolocation_and_stops():
    html = render_live_gps_countdown_html()
    assert "navigator.geolocation.getCurrentPosition" in html
    assert "Gokarna Main Bus Stand" in html
    assert "Kumta Old Bus Stand" in html
    assert "setInterval(renderCountdown, 1000)" in html
