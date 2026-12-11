from types import SimpleNamespace
from reasoning.security_engine import evaluate_track

def test_restricted_zone_generates_high_alert():
    track = SimpleNamespace(object_type="person", current_zone="restricted_backyard",
                            first_seen=0, last_seen=2)
    alerts = evaluate_track(track, 2, video_start_hour=23)
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "high"

def test_unknown_zone_does_not_label_person_intruder():
    track = SimpleNamespace(object_type="person", current_zone="unknown",
                            first_seen=0, last_seen=200)
    assert evaluate_track(track, 200, video_start_hour=12) == []


def test_nighttime_loitering_generates_medium_alert():
    track = SimpleNamespace(
        object_type="person",
        current_zone="main_gate",
        first_seen=0,
        last_seen=130,
    )

    alerts = evaluate_track(track, 130, video_start_hour=23)

    assert len(alerts) == 1
    assert alerts[0]["alert_type"] == "night_loitering"
    assert alerts[0]["severity"] == "medium"


def test_daytime_loitering_does_not_generate_night_alert():
    track = SimpleNamespace(
        object_type="person",
        current_zone="main_gate",
        first_seen=0,
        last_seen=180,
    )

    alerts = evaluate_track(track, 180, video_start_hour=12)

    assert alerts == []


def test_nighttime_vehicle_presence_generates_low_alert():
    track = SimpleNamespace(
        object_type="vehicle",
        current_zone="main_gate",
        first_seen=0,
        last_seen=10,
    )

    alerts = evaluate_track(track, 10, video_start_hour=23)

    assert len(alerts) == 1
    assert alerts[0]["alert_type"] == "night_vehicle_presence"
    assert alerts[0]["severity"] == "low"
