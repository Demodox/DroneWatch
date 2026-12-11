
import pandas as pd
import streamlit as st


def render_alerts(alerts, update_alert_status):
    st.subheader("Security alert history")

    if not alerts:
        st.info("No alerts have been stored yet.")
        return

    alert_df = pd.DataFrame([
        {
            "ID": x.id,
            "Severity": x.severity.upper(),
            "Type": x.alert_type.replace("_", " "),
            "Track": x.track_id,
            "Video time (s)": round(x.timestamp_seconds, 1),
            "Explanation": x.explanation,
            "Status": x.status,
        }
        for x in alerts
    ])

    st.dataframe(
        alert_df,
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("#### Update alert status")

    selected_id = st.selectbox(
        "Select alert",
        [x.id for x in alerts],
    )

    new_status = st.selectbox(
        "New status",
        ["open", "reviewing", "resolved"],
    )

    if st.button("Save status"):
        update_alert_status(selected_id, new_status)
        st.success("Alert status updated.")
        st.rerun()
