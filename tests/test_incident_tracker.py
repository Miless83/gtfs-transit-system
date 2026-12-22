"""Automated tests for src/incident_tracker.py."""

import os
import pytest

import src.incident_tracker as incident_tracker


@pytest.fixture
def isolated_tracker(tmp_path, monkeypatch):
    """Isolate all incident_tracker file paths inside tmp_path with pre-created subdirs."""
    incidents_dir = tmp_path / "incidents"
    uploads_dir = tmp_path / "uploads"
    incidents_dir.mkdir(parents=True, exist_ok=True)
    uploads_dir.mkdir(parents=True, exist_ok=True)

    incidents_file = incidents_dir / "incident_reports.json"
    students_file = incidents_dir / "student_checkins.json"

    monkeypatch.setattr(incident_tracker, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(incident_tracker, "INCIDENTS_FILE", str(incidents_file))
    monkeypatch.setattr(incident_tracker, "STUDENTS_FILE", str(students_file))
    monkeypatch.setattr(incident_tracker, "UPLOADS_DIR", str(uploads_dir))

    return {
        "data_dir": tmp_path,
        "incidents_dir": incidents_dir,
        "uploads_dir": uploads_dir,
        "incidents_file": incidents_file,
        "students_file": students_file,
    }


def test_base_dir_and_data_paths_resolve_dynamically():
    expected_base = os.path.dirname(
        os.path.dirname(os.path.abspath(incident_tracker.__file__))
    )
    expected_data = os.path.join(expected_base, "data")

    assert os.path.normcase(os.path.abspath(incident_tracker.BASE_DIR)) == os.path.normcase(
        expected_base
    )
    assert os.path.normcase(os.path.abspath(incident_tracker.DATA_DIR)) == os.path.normcase(
        expected_data
    )
    assert os.path.normcase(
        os.path.abspath(incident_tracker.INCIDENTS_FILE)
    ) == os.path.normcase(
        os.path.join(expected_data, "incidents", "incident_reports.json")
    )
    assert os.path.normcase(
        os.path.abspath(incident_tracker.STUDENTS_FILE)
    ) == os.path.normcase(
        os.path.join(expected_data, "incidents", "student_checkins.json")
    )
    assert os.path.normcase(
        os.path.abspath(incident_tracker.UPLOADS_DIR)
    ) == os.path.normcase(os.path.join(expected_data, "uploads"))


def test_seed_creation_and_malformed_json_recovery(isolated_tracker):
    incidents = incident_tracker.load_incidents()
    students = incident_tracker.load_students()

    assert isolated_tracker["incidents_file"].exists()
    assert isolated_tracker["students_file"].exists()
    assert len(incidents) == len(incident_tracker.SEED_INCIDENTS)
    assert len(students) == len(incident_tracker.SEED_STUDENTS)

    # Corrupt JSON files and confirm graceful recovery to seeds
    isolated_tracker["incidents_file"].write_text("{bad json", encoding="utf-8")
    isolated_tracker["students_file"].write_text("not-json-at-all", encoding="utf-8")

    assert incident_tracker.load_incidents() == incident_tracker.SEED_INCIDENTS
    assert incident_tracker.load_students() == incident_tracker.SEED_STUDENTS


def test_add_incident_persists_photo_and_marks_student_stuck(isolated_tracker):
    image_bytes = b"\xff\xd8\xff\xe0fake-jpeg-payload"
    report = incident_tracker.add_incident(
        student_name="Meera Pai",
        student_id="4VP23CS099",
        student_phone="+91 90000 11111",
        department="CSE (4th Sem)",
        route_code="Kumta_Gokarna",
        route_name="Gokarna -> Kumta",
        bus_number="KA-47-F-1204",
        nearest_stop="Gokarna Checkpost",
        incident_type="Road Blockage",
        severity="High (>30 min delay)",
        estimated_delay_added=35,
        description="Tree fall blocking single lane near checkpost.",
        latitude=14.5360,
        longitude=74.3315,
        uploaded_image_bytes=image_bytes,
        image_ext=".jpg",
    )

    assert report["id"].startswith("INC-")
    assert report["photo_filename"] == f"{report['id']}.jpg"

    saved_photo = isolated_tracker["uploads_dir"] / report["photo_filename"]
    assert saved_photo.exists()
    assert saved_photo.read_bytes() == image_bytes

    stored_incidents = incident_tracker.load_incidents()
    assert stored_incidents[0]["id"] == report["id"]

    students = incident_tracker.load_students()
    meera = next(s for s in students if s["student_id"] == "4VP23CS099")
    assert meera["commute_state"] == "STUCK"
    assert meera["delay_mins"] == 35
    assert meera["punctuality_tag"] == "CRITICAL_DELAY"


def test_update_student_commute_stats_and_filtering(isolated_tracker):
    updated = incident_tracker.update_student_commute(
        student_id="4VP22CS014",
        student_name="Aditya Hegde",
        department="CSE (6th Sem)",
        commute_state="REACHED",
        status_label="Safely Reached College",
        origin="Gokarna Main Bus Stand",
        destination="College Campus / Kumta",
        bus_number="KA-47-F-1204",
        current_location="College Campus / Kumta",
        latitude=14.4312,
        longitude=74.4215,
        delay_mins=3,
        timestamp="09:05:00 AM",
    )
    assert updated["punctuality_tag"] == "ON_TIME"
    assert updated["reached_time"] == "09:05:00 AM"

    stats = incident_tracker.get_commute_stats()
    assert stats["total"] == len(incident_tracker.SEED_STUDENTS)
    assert stats["reached"] == 2
    assert stats["stuck"] == 1
    assert stats["ontime_count"] + stats["delayed_count"] == stats["total"]

    assert len(incident_tracker.filter_students("")) == stats["total"]
    cse_matches = incident_tracker.filter_students("4VP22CS014")
    assert len(cse_matches) == 1
    assert cse_matches[0]["student_name"] == "Aditya Hegde"


def test_get_active_incident_delay_corridor_matching_and_resolved_filtering(
    isolated_tracker,
):
    # Seed data has active 25-min (Kumta_Gokarna) & 35-min (Kumta_Honnavar) incidents
    assert incident_tracker.get_active_incident_delay("STP_GOK_01", "STP_KUM_01") == 35

    # No active incidents matching Yana -> Siddapura corridor in seed data
    assert incident_tracker.get_active_incident_delay("STP_YAN_01", "STP_SID_01") == 0

    # Resolved / Closed / Cleared incidents must be ignored
    incident_tracker.save_incidents(
        [
            {
                "id": "INC-RES-1",
                "route_code": "Kumta_Gokarna",
                "route_name": "Gokarna -> Kumta",
                "bus_number": "KA-47-F-1204",
                "nearest_stop": "Aghanashini Cross",
                "estimated_delay_added": 40,
                "status": "Resolved by Depot",
            },
            {
                "id": "INC-CLS-2",
                "route_code": "Kumta_Gokarna",
                "route_name": "Gokarna -> Kumta",
                "bus_number": "KA-47-F-1204",
                "nearest_stop": "Madangeri",
                "estimated_delay_added": 20,
                "status": "Closed",
            },
            {
                "id": "INC-CLR-3",
                "route_code": "Kumta_Gokarna",
                "route_name": "Gokarna -> Kumta",
                "bus_number": "KA-47-F-1204",
                "nearest_stop": "Gokarna Checkpost",
                "estimated_delay_added": 15,
                "status": "Cleared",
            },
        ]
    )
    assert incident_tracker.get_active_incident_delay("STP_GOK_01", "STP_KUM_01") == 0
