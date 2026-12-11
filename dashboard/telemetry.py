
import pandas as pd
import streamlit as st


def render_telemetry(telemetry_data):
    st.subheader("Drone telemetry")

    if not telemetry_data:
        st.info("No telemetry records available.")
        return

    df = pd.DataFrame(telemetry_data)

    latest = df.iloc[-1]

    a, b, c, d = st.columns(4)

    a.metric("Altitude", f"{latest['altitude_m']:.1f} m")
    b.metric("Speed", f"{latest['speed_mps']:.1f} m/s")
    c.metric("Heading", f"{latest['heading_deg']:.0f}°")
    d.metric("Telemetry records", len(df))

    st.markdown("#### Drone patrol route")

    st.map(
        df[["latitude", "longitude"]],
        latitude="latitude",
        longitude="longitude",
        size=30,
    )

    st.markdown("#### Telemetry history")

    st.dataframe(
        df[
            [
                "timestamp_seconds",
                "frame_number",
                "latitude",
                "longitude",
                "altitude_m",
                "speed_mps",
                "heading_deg",
            ]
        ].rename(columns={
            "timestamp_seconds": "Time (s)",
            "frame_number": "Frame",
            "latitude": "Latitude",
            "longitude": "Longitude",
            "altitude_m": "Altitude (m)",
            "speed_mps": "Speed (m/s)",
            "heading_deg": "Heading (°)",
        }),
        use_container_width=True,
        hide_index=True,
    )
