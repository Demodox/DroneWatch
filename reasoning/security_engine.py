from datetime import datetime, timezone
from config.settings import SECURITY_CONFIG


def _is_night(timestamp_seconds: float, video_start_hour: int = 23) -> bool:
    hour = (video_start_hour + int(timestamp_seconds // 3600)) % 24
    return hour >= SECURITY_CONFIG["night_start_hour"] or hour < SECURITY_CONFIG["night_end_hour"]


def evaluate_track(track, timestamp_seconds: float, video_start_hour: int = 23) -> list[dict]:
    """Generate explainable rule-based alerts; never labels a person a confirmed intruder."""
    alerts = []
    zone = (track.current_zone or "unknown").lower()
    elapsed = max(0.0, track.last_seen - track.first_seen)
    is_person = track.object_type == "person"
    is_vehicle = track.object_type == "vehicle"

    if zone in SECURITY_CONFIG["restricted_zones"]:
        alerts.append({
            "alert_type": "restricted_zone_activity",
            "severity": "high",
            "reason": f"A {track.object_type} was observed in the configured restricted zone '{zone}'.",
            "recommendation": "Review the supporting frame and verify whether this activity is authorized.",
        })
    elif is_person and zone == "main_gate" and elapsed >= SECURITY_CONFIG["loitering_seconds"] and _is_night(timestamp_seconds, video_start_hour):
        alerts.append({
            "alert_type": "night_loitering",
            "severity": "medium",
            "reason": f"A person was repeatedly observed near the main gate for about {int(elapsed)} seconds during configured night hours.",
            "recommendation": "Review the timeline and check access records or contact on-site security.",
        })
    elif is_vehicle and zone == "main_gate" and _is_night(timestamp_seconds, video_start_hour):
        alerts.append({
            "alert_type": "night_vehicle_presence",
            "severity": "low",
            "reason": "A vehicle was observed near the main gate during configured night hours.",
            "recommendation": "Check whether the vehicle matches an expected delivery or visitor.",
        })
    return alerts
