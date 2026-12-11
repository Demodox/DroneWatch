
import streamlit as st


def render_overview(runs, alerts, frames, tracks):
    st.subheader("Security overview")

    a, b, c, d = st.columns(4)

    a.metric("Video runs", len(runs))
    b.metric("Frames indexed", len(frames))
    c.metric("Tracked objects", len(tracks))
    d.metric("Total alerts", len(alerts))

    if runs:
        st.markdown("#### Recent video analyses")

        for run in runs[:5]:
            with st.container(border=True):
                st.write(f"**{run.filename}**")
                st.caption(
                    f"Run ID: {run.id} | "
                    f"Duration: {run.duration_seconds:.1f} seconds"
                )
