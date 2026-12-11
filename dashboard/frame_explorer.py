
import pandas as pd
import streamlit as st


def render_frame_explorer(frames, tracks, telemetry_data):
    # ---------------------------------
    # Object tracking history
    # ---------------------------------
    st.subheader("Object tracking history")

    if tracks:
        track_df = pd.DataFrame([
            {
                "Track": x.track_id,
                "Type": x.object_type,
                "First seen (s)": x.first_seen,
                "Last seen (s)": x.last_seen,
                "Zone": x.current_zone,
                "Observations": x.observation_count,
            }
            for x in tracks
        ])

        st.dataframe(
            track_df,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No tracked objects available.")

    # ---------------------------------
    # Frame explorer
    # ---------------------------------
    st.divider()
    st.subheader("Frame explorer")

    if not frames:
        st.info("No indexed frames available.")
        return

    query = st.text_input(
        "Search scene descriptions",
        placeholder="e.g. person, vehicle, gate",
        key="frame_search",
    )

    filtered = [
        frame for frame in frames
        if query.lower() in (frame.scene_description or "").lower()
    ]

    st.caption(
        f"Showing {len(filtered)} of {len(frames)} indexed frames"
    )

    if not filtered:
        st.warning("No matching frames found.")
        return

    # Frame selection
    frame_options = {
        index: (
            f"Frame {frame.frame_number} | "
            f"{frame.timestamp_seconds:.1f}s"
        )
        for index, frame in enumerate(filtered)
    }

    selected_index = st.selectbox(
        "Select a frame",
        options=list(frame_options.keys()),
        format_func=lambda value: frame_options[value],
        key="selected_frame",
    )

    selected_frame = filtered[selected_index]

    # ---------------------------------
    # Display selected frame
    # ---------------------------------
    st.markdown("#### Visual evidence")

    left, right = st.columns([1, 1])

    with left:
        st.image(
            selected_frame.image_path,
            use_container_width=True,
        )

    with right:
        st.markdown("**Scene description**")
        st.write(selected_frame.scene_description)

        st.markdown("**Frame information**")
        st.write(f"Frame: {selected_frame.frame_number}")
        st.write(f"Timestamp: {selected_frame.timestamp_seconds:.2f}s")
        st.write(f"Run ID: {selected_frame.run_id}")

    # ---------------------------------
    # Match telemetry with selected frame
    # ---------------------------------
    st.divider()
    st.subheader("Synchronized drone telemetry")

    matching_telemetry = next(
        (
            item for item in telemetry_data
            if item["run_id"] == selected_frame.run_id
            and item["frame_number"] == selected_frame.frame_number
        ),
        None,
    )

    if matching_telemetry is None:
        st.info("No telemetry available for this frame.")
        return

    a, b, c, d = st.columns(4)

    a.metric("Altitude", f"{matching_telemetry['altitude_m']:.1f} m")
    b.metric("Speed", f"{matching_telemetry['speed_mps']:.1f} m/s")
    c.metric("Heading", f"{matching_telemetry['heading_deg']:.0f}°")
    d.metric("Timestamp", f"{matching_telemetry['timestamp_seconds']:.1f}s")

    st.markdown("**Drone GPS position**")

    st.write(
        f"Latitude: {matching_telemetry['latitude']:.6f} | "
        f"Longitude: {matching_telemetry['longitude']:.6f}"
    )

    location_df = pd.DataFrame([{
        "latitude": matching_telemetry["latitude"],
        "longitude": matching_telemetry["longitude"],
    }])

    st.map(
        location_df,
        latitude="latitude",
        longitude="longitude",
    )
