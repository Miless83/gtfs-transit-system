"""Automated tests for src/gtfs_engine.py."""

import os
import zipfile
from types import SimpleNamespace
import requests

import src.gtfs_engine as gtfs_engine
from src.gtfs_engine import (
    GTFSEngine,
    fetch_live_uttara_kannada_weather,
)


EXPECTED_GTFS_FILES = {
    "agency.txt",
    "stops.txt",
    "calendar.txt",
    "routes.txt",
    "trips.txt",
    "stop_times.txt",
    "shapes.txt",
}


def test_base_dir_and_gtfs_dir_portability():
    expected_base = os.path.dirname(
        os.path.dirname(os.path.abspath(gtfs_engine.__file__))
    )
    assert os.path.normcase(os.path.abspath(gtfs_engine.BASE_DIR)) == os.path.normcase(
        expected_base
    )
    expected_gtfs_dir = os.path.join(expected_base, "data", "gtfs_raw")
    assert os.path.normcase(os.path.abspath(gtfs_engine.GTFS_DIR)) == os.path.normcase(
        expected_gtfs_dir
    )


def test_static_gtfs_generation_and_zip_isolated(tmp_path):
    raw_dir = tmp_path / "gtfs_raw"
    zip_path = tmp_path / "gtfs_feed.zip"

    engine = GTFSEngine(output_dir=str(raw_dir))
    engine.generate_static_gtfs()

    generated_files = {p.name for p in raw_dir.iterdir() if p.is_file()}
    assert EXPECTED_GTFS_FILES.issubset(generated_files)

    out_zip = engine.create_gtfs_zip(str(zip_path))
    assert os.path.exists(out_zip)
    with zipfile.ZipFile(out_zip, "r") as zf:
        archived_names = set(zf.namelist())
    assert EXPECTED_GTFS_FILES.issubset(archived_names)


def test_live_gtfs_rt_feed_normal_vs_heavy_monsoon(tmp_path):
    engine = GTFSEngine(output_dir=str(tmp_path / "gtfs_raw"))

    normal_feed = engine.generate_live_gtfs_rt_feed("normal")
    monsoon_feed = engine.generate_live_gtfs_rt_feed("heavy_monsoon")

    assert normal_feed["header"]["gtfs_realtime_version"] == "2.0"
    assert monsoon_feed["header"]["gtfs_realtime_version"] == "2.0"
    assert len(normal_feed["entity"]) > 0
    assert len(monsoon_feed["entity"]) == len(normal_feed["entity"])

    avg_normal_delay = sum(
        e["trip_update"]["delay_minutes"] for e in normal_feed["entity"]
    ) / len(normal_feed["entity"])
    avg_monsoon_delay = sum(
        e["trip_update"]["delay_minutes"] for e in monsoon_feed["entity"]
    ) / len(monsoon_feed["entity"])
    assert avg_monsoon_delay > avg_normal_delay


def test_gtfs_rt_protobuf_round_trip_and_empty_decode(tmp_path):
    engine = GTFSEngine(output_dir=str(tmp_path / "gtfs_raw"))

    assert engine.decode_gtfs_rt_protobuf(b"") == {"entity": []}

    if gtfs_engine.HAS_GTFS_RT_PB:
        feed = engine.generate_live_gtfs_rt_feed("heavy_monsoon")
        pb_bytes = engine.encode_gtfs_rt_protobuf(feed)
        assert isinstance(pb_bytes, bytes)
        assert len(pb_bytes) > 0

        decoded = engine.decode_gtfs_rt_protobuf(pb_bytes)
        assert len(decoded["entity"]) == len(feed["entity"])

        for orig, dec in zip(feed["entity"], decoded["entity"]):
            assert dec["id"] == orig["id"]
            assert dec["trip_id"] == orig["trip_update"]["trip"]["trip_id"]
            assert dec["delay_sec"] == int(
                float(orig["trip_update"]["delay_minutes"]) * 60
            )
            assert dec["lat"] == round(float(orig["vehicle"]["position"]["latitude"]), 5)
            assert dec["lon"] == round(float(orig["vehicle"]["position"]["longitude"]), 5)


def test_offline_weather_and_external_feed_fallbacks(tmp_path, monkeypatch):
    engine = GTFSEngine(output_dir=str(tmp_path / "gtfs_raw"))

    # Autouse fixture raises ConnectionError on requests.get -> must fall back cleanly
    weather = fetch_live_uttara_kannada_weather()
    assert weather["label"] == "Clear"
    assert weather["source"] == "Fallback"

    fallback_feed = engine.fetch_external_gtfs_rt_pb("https://example.invalid/feed.pb")
    assert fallback_feed["header"]["gtfs_realtime_version"] == "2.0"
    assert len(fallback_feed["entity"]) > 0

    # Verify Open-Meteo parsing when requests.get returns mocked JSON
    gtfs_engine._WEATHER_CACHE["ts"] = 0.0
    monkeypatch.setattr(
        requests,
        "get",
        lambda *args, **kwargs: SimpleNamespace(
            status_code=200,
            json=lambda: {"current": {"rain": 12.5, "weather_code": 65}},
        ),
    )
    monsoon_weather = fetch_live_uttara_kannada_weather()
    assert monsoon_weather["label"] == "Heavy Monsoon"
    assert monsoon_weather["rain_mm"] == 12.5
    assert monsoon_weather["source"] == "Open-Meteo Live API"

    # Verify external .pb feed decoding when requests.get returns protobuf bytes
    if gtfs_engine.HAS_GTFS_RT_PB:
        sample_feed = engine.generate_live_gtfs_rt_feed("normal")
        sample_pb = engine.encode_gtfs_rt_protobuf(sample_feed)
        monkeypatch.setattr(
            requests,
            "get",
            lambda *args, **kwargs: SimpleNamespace(
                status_code=200, content=sample_pb
            ),
        )
        decoded_ext = engine.fetch_external_gtfs_rt_pb("https://example.invalid/live.pb")
        assert len(decoded_ext["entity"]) == len(sample_feed["entity"])
        assert decoded_ext["entity"][0]["id"] == sample_feed["entity"][0]["id"]
