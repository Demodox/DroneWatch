
from uuid import uuid4

from groq import RateLimitError

from config.settings import (
    FRAME_DIR,
    FRAME_INTERVAL_SECONDS,
    MAX_FRAME_WIDTH,
)

from video.processor import extract_frames
from detection.groq_client import GroqVisionAnalyzer
from detection.yolo_tracker import YOLOByteTrackDetector

from tracking.tracker import ContextTracker
from tracking.zone_manager import ZoneManager

from reasoning.security_engine import evaluate_track
from reasoning.recommendation import build_explanation
from database.repository import save_analysis

from telemetry.simulator import DroneTelemetrySimulator


# Run Groq on the first frame and then every 8th frame.
GROQ_ANALYSIS_INTERVAL = 8


def analyze_video(
    video_path: str,
    original_filename: str,
    progress_callback=None,
    frame_interval: int = FRAME_INTERVAL_SECONDS,
    video_start_hour: int = 23,
):

    frames, duration = extract_frames(
        video_path,
        FRAME_DIR,
        frame_interval,
        MAX_FRAME_WIDTH,
    )

    if not frames:
        raise ValueError("No frames were extracted from the video.")

    # Groq is optional: its failure must not stop video processing.
    analyzer = None
    groq_available = True
    groq_status = "available"
    groq_warning = None

    try:
        analyzer = GroqVisionAnalyzer()
    except Exception:
        groq_available = False
        groq_status = "unavailable"
        groq_warning = "Groq could not be initialized."

    detector = YOLOByteTrackDetector()
    zone_manager = ZoneManager()
    telemetry_simulator = DroneTelemetrySimulator()

    run_prefix = uuid4().hex[:8]
    tracker = ContextTracker(run_prefix=run_prefix)

    frame_results = []
    emitted_alerts = set()

    total = len(frames)

    last_scene_description = (
        "AI scene analysis is unavailable for this frame."
    )

    for index, frame in enumerate(frames, start=1):

        # 1. Get simulated drone telemetry.
        telemetry = telemetry_simulator.get_reading(
            frame.timestamp_seconds
        )

        # 2. Detect and track objects.
        objects = detector.detect(frame.image_path)

        # 3. Assign configured zones.
        for obj in objects:
            obj.zone = zone_manager.get_zone(obj.bbox)

        # 4. Run Groq selectively.
        scheduled_for_analysis = (
            (index - 1) % GROQ_ANALYSIS_INTERVAL == 0
        )

        scene_analysis_performed = False

        if scheduled_for_analysis and groq_available:

            try:
                last_scene_description = analyzer.analyze(
                    frame.image_path,
                    frame.timestamp_seconds,
                )
                scene_analysis_performed = True

            except RateLimitError:
                # Stop making Groq requests for this video run.
                groq_available = False
                groq_status = "rate_limited"
                groq_warning = (
                    "Groq token quota exhausted. "
                    "AI scene descriptions were disabled for "
                    "the remaining frames."
                )

                last_scene_description = (
                    "AI scene analysis unavailable: "
                    "Groq rate limit reached."
                )

        # Do not reuse an old description after Groq fails.
        scene_description = last_scene_description

        # 5. Update object histories.
        tracks = tracker.update(
            frame.timestamp_seconds,
            objects,
        )

        # 6. Evaluate security rules.
        alerts_for_frame = []

        for obj, track in zip(objects, tracks):

            rule_alerts = evaluate_track(
                track,
                frame.timestamp_seconds,
                video_start_hour,
            )

            for rule_alert in rule_alerts:

                alert_key = (
                    track.track_id,
                    rule_alert["alert_type"],
                )

                if alert_key in emitted_alerts:
                    continue

                emitted_alerts.add(alert_key)

                alert = {
                    **rule_alert,
                    "track_id": track.track_id,
                    "timestamp_seconds": frame.timestamp_seconds,
                    "explanation": build_explanation(
                        rule_alert["reason"],
                        scene_description,
                    ),
                }

                alerts_for_frame.append(alert)

        # 7. Store every frame.
        frame_results.append({
            "frame_number": frame.frame_number,
            "timestamp_seconds": frame.timestamp_seconds,
            "image_path": frame.image_path,
            "scene_description": scene_description,
            "scene_analysis_performed": scene_analysis_performed,
            "objects": list(zip(objects, tracks)),
            "alerts": alerts_for_frame,
            "telemetry": telemetry.to_dict(),
        })

        if progress_callback:
            progress_callback(
                index / total,
                f"Analyzed frame {index} of {total}",
            )

    # 8. Persist the complete analysis.
    run_id = save_analysis(
        original_filename,
        duration,
        frame_results,
        tracker,
    )

    return {
        "run_id": run_id,
        "duration": duration,
        "frames": frame_results,
        "tracks": list(tracker.tracks.values()),
        "alerts": [
            alert
            for item in frame_results
            for alert in item["alerts"]
        ],
        "groq_status": groq_status,
        "groq_warning": groq_warning,
    }
