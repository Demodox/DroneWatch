import json

from sqlalchemy import select

from database.database import SessionLocal
from database.models import (
    VideoRun,
    FrameRecord,
    TrackRecord,
    DetectionRecord,
    AlertRecord,
    FrameTelemetry,
)

def save_analysis(filename, duration, frame_results, tracker):
    """Persist one completed run in a single transaction."""
    with SessionLocal() as db:
        run = VideoRun(filename=filename, duration_seconds=duration)
        db.add(run)
        db.flush()
        for item in frame_results:
            frame = FrameRecord(run_id=run.id, frame_number=item["frame_number"],
                timestamp_seconds=item["timestamp_seconds"], image_path=item["image_path"],
                scene_description=item["scene_description"])
            db.add(frame)
            db.flush()
            # Save synchronized drone telemetry for this frame.
            telemetry = item.get("telemetry")

            if telemetry:
                db.add(
                    FrameTelemetry(
                        frame_id=frame.id,
                        timestamp_seconds=telemetry["timestamp_seconds"],
                        latitude=telemetry["latitude"],
                        longitude=telemetry["longitude"],
                        altitude_m=telemetry["altitude_m"],
                        speed_mps=telemetry["speed_mps"],
                        heading_deg=telemetry["heading_deg"],
                    )
                )
            for obj, track in item["objects"]:
                db.add(DetectionRecord(frame_id=frame.id, track_id=track.track_id,
                    object_type=obj.object_type, activity=obj.activity, zone=obj.zone,
                    description=obj.description))
        for track in tracker.tracks.values():
            db.add(TrackRecord(run_id=run.id, track_id=track.track_id,
                object_type=track.object_type, first_seen=track.first_seen,
                last_seen=track.last_seen, current_zone=track.current_zone,
                observation_count=track.observation_count,
                history_json=json.dumps({"activities": track.activities, "zones": track.zones})))
        for alert in [a for item in frame_results for a in item.get("alerts", [])]:
            db.add(AlertRecord(run_id=run.id, track_id=alert["track_id"],
                timestamp_seconds=alert["timestamp_seconds"], alert_type=alert["alert_type"],
                severity=alert["severity"], explanation=alert["explanation"],
                recommendation=alert["recommendation"]))
        db.commit()
        return run.id


def get_dashboard_data():
    with SessionLocal() as db:
        runs = db.scalars(select(VideoRun).order_by(VideoRun.created_at.desc())).all()
        alerts = db.scalars(select(AlertRecord).order_by(AlertRecord.timestamp_seconds.desc())).all()
        frames = db.scalars(select(FrameRecord).order_by(FrameRecord.timestamp_seconds)).all()
        tracks = db.scalars(select(TrackRecord).order_by(TrackRecord.first_seen)).all()
        return runs, alerts, frames, tracks


def update_alert_status(alert_id: int, status: str):
    with SessionLocal() as db:
        alert = db.get(AlertRecord, alert_id)
        if alert:
            alert.status = status
            db.commit()



def get_telemetry_data(run_id=None):
    with SessionLocal() as db:
        query = (
            select(
                FrameTelemetry,
                FrameRecord.run_id,
                FrameRecord.frame_number,
            )
            .join(
                FrameRecord,
                FrameTelemetry.frame_id == FrameRecord.id,
            )
            .order_by(FrameTelemetry.timestamp_seconds)
        )

        if run_id is not None:
            query = query.where(FrameRecord.run_id == run_id)

        rows = db.execute(query).all()

        return [
            {
                "run_id": run_id_value,
                "frame_number": frame_number,
                "timestamp_seconds": telemetry.timestamp_seconds,
                "latitude": telemetry.latitude,
                "longitude": telemetry.longitude,
                "altitude_m": telemetry.altitude_m,
                "speed_mps": telemetry.speed_mps,
                "heading_deg": telemetry.heading_deg,
            }
            for telemetry, run_id_value, frame_number in rows
        ]
