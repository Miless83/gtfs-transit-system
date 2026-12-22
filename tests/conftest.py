"""Shared pytest configuration and offline-safe fixtures."""

import os
import sys
import pytest
import requests

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

OPTIONAL_SITE_PACKAGES = r"D:\site_packages"
if (
    os.path.isdir(OPTIONAL_SITE_PACKAGES)
    and os.access(OPTIONAL_SITE_PACKAGES, os.R_OK)
    and OPTIONAL_SITE_PACKAGES not in sys.path
):
    sys.path.append(OPTIONAL_SITE_PACKAGES)


@pytest.fixture(autouse=True)
def offline_environment(monkeypatch):
    """Ensure tests never hit external HTTP APIs and always start with a clean weather cache."""
    import src.gtfs_engine as gtfs_engine

    def _reset_cache():
        gtfs_engine._WEATHER_CACHE.clear()
        gtfs_engine._WEATHER_CACHE.update(
            {"ts": 0.0, "label": "Clear", "rain_mm": 0.0, "source": "Fallback"}
        )

    _reset_cache()

    def _offline_requests_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError(
            "Network calls are disabled during automated tests"
        )

    monkeypatch.setattr(requests, "get", _offline_requests_get)
    yield
    _reset_cache()


@pytest.fixture
def mock_clear_weather(monkeypatch):
    """Provide deterministic Clear weather without relying on external APIs or cache state."""
    payload = {
        "ts": 1000.0,
        "label": "Clear",
        "rain_mm": 0.0,
        "source": "Mocked Offline",
    }

    def _fake_weather(lat: float = 14.4285, lon: float = 74.4187):
        return dict(payload)

    monkeypatch.setattr("src.gtfs_engine.fetch_live_uttara_kannada_weather", _fake_weather)
    monkeypatch.setattr(
        "src.transit_trip_planner.fetch_live_uttara_kannada_weather", _fake_weather
    )
    return payload
