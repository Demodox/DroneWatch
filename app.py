import tempfile
from pathlib import Path
import pandas as pd
import streamlit as st
from config.settings import APP_TITLE, FRAME_INTERVAL_SECONDS, SECURITY_CONFIG
from database.database import init_db
from database.repository import get_dashboard_data, update_alert_status
from services.pipeline import analyze_video

from dashboard.overview import render_overview
from dashboard.alerts import render_alerts
from dashboard.frame_explorer import render_frame_explorer

from database.repository import get_telemetry_data
from dashboard.telemetry import render_telemetry
from detection.qa_client import VideoQuestionAnswerer

st.set_page_config(page_title=APP_TITLE, page_icon="🚁", layout="wide")
init_db()

st.title("🚁 DroneWatch")
st.caption("Context-aware drone video security analysis")

with st.sidebar:
    st.header("Analysis settings")
    frame_interval = st.slider("Frame sampling interval (seconds)", 1, 10, FRAME_INTERVAL_SECONDS)
    start_hour = st.slider("Video start hour (24-hour clock)", 0, 23, 23)
    st.caption("Night-time rules use this start hour plus the video timestamps.")
    st.divider()
    st.markdown("**Configured restricted zones**")
    st.write(", ".join(SECURITY_CONFIG["restricted_zones"]))
    st.markdown("**Model**")
    from config.settings import GROQ_MODEL
    st.code(GROQ_MODEL)

tab_analyze, tab_dashboard, tab_design = st.tabs(["Analyze video", "Security dashboard", "How it works"])

with tab_analyze:
    st.subheader("Upload a drone or surveillance video")
    uploaded = st.file_uploader("Choose a video", type=["mp4", "mov", "avi", "mkv"])
    if uploaded:
        st.video(uploaded)
        if st.button("Run security analysis", type="primary", use_container_width=True):
            suffix = Path(uploaded.name).suffix or ".mp4"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
                temp.write(uploaded.getbuffer())
                video_path = temp.name
            progress = st.progress(0, text="Preparing video...")
            try:
                with st.spinner("Analyzing sampled frames with the vision model. This may take a few minutes..."):
                    result = analyze_video(video_path, uploaded.name,
                        progress_callback=lambda value, message: progress.progress(value, text=message),
                        frame_interval=frame_interval, video_start_hour=start_hour)
                st.success(f"Analysis complete. Run ID: {result['run_id']}")
                c1, c2, c3 = st.columns(3)
                c1.metric("Frames analyzed", len(result["frames"]))
                c2.metric("Tracked objects", len(result["tracks"]))
                c3.metric("Alerts generated", len(result["alerts"]))
                if result["alerts"]:
                    st.subheader("Alerts from this video")
                    for alert in result["alerts"]:
                        with st.container(border=True):
                            st.markdown(f"**{alert['severity'].upper()} · {alert['alert_type'].replace('_', ' ').title()}**")
                            st.write(alert["explanation"])
                            st.info(alert["recommendation"])
                else:
                    st.info("No configured security rule was triggered. This does not prove the area is risk-free.")
                st.subheader("Frame-by-frame observations")
                for item in result["frames"]:
                    with st.expander(f"Frame {item['frame_number']} · {item['timestamp_seconds']:.1f}s"):
                        left, right = st.columns([1, 2])
                        left.image(item["image_path"], use_container_width=True)
                        right.write(item["scene_description"])
                        if item["objects"]:
                            st.dataframe(pd.DataFrame([{
                                "Track": track.track_id, "Type": obj.object_type,
                                "Activity": obj.activity, "Zone": obj.zone,
                                "Description": obj.description,
                            } for obj, track in item["objects"]]), use_container_width=True, hide_index=True)
                        else:
                            st.caption("No objects detected in this frame.")
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")
            finally:
                Path(video_path).unlink(missing_ok=True)


with tab_dashboard:
    runs, alerts, frames, tracks = get_dashboard_data()

    # Select a video analysis
    run_labels = {
        run.id: f"Run {run.id} - {run.filename}"
        for run in runs
    }

    selected_run_id = st.selectbox(
        "Select video analysis",
        options=[None] + list(run_labels.keys()),
        format_func=lambda value: (
            "All runs" if value is None else run_labels[value]
        ),
    )

    # Filter records for the selected run
    if selected_run_id is not None:
        runs = [x for x in runs if x.id == selected_run_id]
        alerts = [x for x in alerts if x.run_id == selected_run_id]
        frames = [x for x in frames if x.run_id == selected_run_id]
        tracks = [x for x in tracks if x.run_id == selected_run_id]

    # Display filtered dashboard
    render_overview(runs, alerts, frames, tracks)

    st.divider()

    render_alerts(alerts, update_alert_status)

    st.divider()

    telemetry_data = get_telemetry_data(selected_run_id)

    st.divider()

    render_telemetry(telemetry_data)
    render_frame_explorer(
        frames,
        tracks,
        telemetry_data,
    )


    st.divider()

    st.subheader("Ask questions about this video")

    if selected_run_id is None:
        st.info("Select an individual video analysis above to ask questions.")
    else:
        question = st.text_input(
            "Your question",
            placeholder="e.g. Summarize the activities observed in this video.",
            key="video_question",
        )

        if st.button("Ask question", type="primary"):
            if not question.strip():
                st.warning("Please enter a question.")
            else:
                try:
                    # Build context from the selected video's records.
                    context_parts = []

                    context_parts.append("SCENE OBSERVATIONS:")

                    previous_description = None

                    for frame in frames:
                        description = (
                            frame.scene_description or "No description available."
                        )

                        # Avoid repeating carried-forward descriptions.
                        if description != previous_description:
                            context_parts.append(
                                f"At {frame.timestamp_seconds:.1f}s: {description}"
                            )
                            previous_description = description

                    context_parts.append("\nTRACKED OBJECTS:")

                    for track in tracks:
                        duration = max(
                            0, track.last_seen - track.first_seen
                        )

                        context_parts.append(
                            f"Track {track.track_id}: "
                            f"type={track.object_type}, "
                            f"first_seen={track.first_seen:.1f}s, "
                            f"last_seen={track.last_seen:.1f}s, "
                            f"duration={duration:.1f}s, "
                            f"observations={track.observation_count}, "
                            f"zone={track.current_zone}."
                        )

                    context_parts.append("\nSECURITY ALERTS:")

                    if alerts:
                        for alert in alerts:
                            context_parts.append(
                                f"At {alert.timestamp_seconds:.1f}s: "
                                f"{alert.severity} severity, "
                                f"{alert.alert_type}. "
                                f"{alert.explanation} "
                                f"Recommendation: {alert.recommendation}"
                            )
                    else:
                        context_parts.append("No alerts were generated.")

                    context = "\n".join(context_parts)

                    with st.spinner("Analyzing video context..."):
                        answerer = VideoQuestionAnswerer()
                        answer = answerer.answer(question, context)

                    st.markdown("**Answer**")
                    st.write(answer)

                except Exception as exc:
                    st.error(f"Could not answer the question: {exc}")



with tab_design:
    st.subheader("Processing pipeline")
    st.markdown("""
    1. **Video ingestion:** OpenCV extracts timestamped frames at a configurable interval.
    2. **Visual understanding:** Groq-hosted Qwen vision model returns structured observations.
    3. **Validation:** Pydantic validates model output before it enters the application.
    4. **Context tracking:** A lightweight association layer maintains track history across sampled frames.
    5. **Security reasoning:** Deterministic Python rules evaluate configured zones, time, and observed duration.
    6. **Evidence and persistence:** SQLite stores every sampled frame, including frames with no detected objects, plus detections, tracks, and alerts.
    7. **Dashboard:** Operators review alerts, evidence, object history, and searchable frame descriptions.

    **Important limitation:** The prototype's visual-model-based bounding boxes and lightweight association are approximate. They are not equivalent to a dedicated detector plus ByteTrack. An alert means a configured rule was triggered; it is not a definitive claim that a person is an intruder. Validate access permissions and video evidence before taking action.
    """)
