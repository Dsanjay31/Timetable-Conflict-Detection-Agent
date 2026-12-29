"""
Timetable Conflict Detection Agent (Streamlit Web Application)
--------------------------------------------------------------
Summary:
An interactive, open-source scheduling assistant built with Streamlit, pandas,
and Plotly. Automatically scans uploaded or sample timetables for faculty
double-bookings, room clashes, student batch overlaps, and capacity overflows,
visualises schedules via an interactive Gantt chart, and suggests conflict-free
rescheduling slots.
"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px

from conflict_agent import detect_conflicts, suggest_reschedule, DAYS_ORDER

st.set_page_config(
    page_title="Timetable Conflict Detection Agent",
    page_icon="📅",
    layout="wide",
)

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "data", "sample_timetable.csv")

# --- Sidebar: Data Source ---
with st.sidebar:
    st.header("📂 Timetable Source")
    uploaded = st.file_uploader("Upload Custom Timetable CSV", type=["csv"])
    st.caption(
        "Required columns: `session_id`, `day`, `start_time`, `end_time`, "
        "`course`, `faculty`, `room`, `batch` (optional: `students`, `room_capacity`)."
    )
    if uploaded is not None:
        df = pd.read_csv(uploaded)
        st.success("Loaded uploaded CSV.")
    else:
        df = pd.read_csv(SAMPLE_PATH)
        st.info("Using pre-seeded `sample_timetable.csv`.")

# Run conflict detection agent
conflicts_df = detect_conflicts(df)

# --- Header ---
st.title("📅 Timetable Conflict Detection Agent")
st.caption("Automatically detect scheduling clashes, inspect room/faculty overlaps, and get conflict-free slot suggestions.")

# KPI Metrics
total_sessions = len(df)
total_conflicts = len(conflicts_df)
high_sev = int((conflicts_df["severity"] == "High").sum()) if total_conflicts else 0
rooms_used = df["room"].nunique()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sessions", total_sessions)
k2.metric("Total Conflicts", total_conflicts, delta="Needs attention" if total_conflicts else "Clean", delta_color="inverse" if total_conflicts else "normal")
k3.metric("High-Severity Clashes", high_sev)
k4.metric("Rooms Scheduled", rooms_used)

st.divider()

# --- Tabs ---
tab_conflicts, tab_visual, tab_resolve, tab_data = st.tabs([
    "Detected Conflicts",
    "Visual Schedule",
    "Smart Reschedule Agent",
    "Raw Timetable",
])

# === TAB 1: CONFLICTS ===
with tab_conflicts:
    st.subheader("Conflict Audit Report")
    if conflicts_df.empty:
        st.success("No conflicts detected in the current timetable!")
    else:
        c_type = st.multiselect(
            "Filter by Conflict Type",
            options=sorted(conflicts_df["type"].unique()),
            default=sorted(conflicts_df["type"].unique()),
        )
        filtered_c = conflicts_df[conflicts_df["type"].isin(c_type)]
        st.dataframe(filtered_c, use_container_width=True, hide_index=True)

        csv_bytes = filtered_c.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Conflict Report (CSV)",
            data=csv_bytes,
            file_name="conflict_report.csv",
            mime="text/csv",
        )

# === TAB 2: VISUAL SCHEDULE ===
with tab_visual:
    st.subheader("Interactive Schedule Timeline")
    day_pick = st.selectbox("Select Day", [d for d in DAYS_ORDER if d in df["day"].unique()])
    day_df = df[df["day"] == day_pick].copy()
    if day_df.empty:
        st.info("No classes scheduled on this day.")
    else:
        # Create dummy date for Plotly timeline
        day_df["Start"] = pd.to_datetime("2026-01-05 " + day_df["start_time"])
        day_df["End"] = pd.to_datetime("2026-01-05 " + day_df["end_time"])
        fig = px.timeline(
            day_df,
            x_start="Start",
            x_end="End",
            y="room",
            color="batch",
            hover_data=["session_id", "course", "faculty", "start_time", "end_time"],
            title=f"Room Occupancy Timeline — {day_pick}",
        )
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)

# === TAB 3: SMART RESCHEDULE ===
with tab_resolve:
    st.subheader("Automated Slot Suggestions")
    chosen_sid = st.selectbox(
        "Select a Session to Reschedule",
        df["session_id"].tolist(),
        format_func=lambda sid: f"{sid} — {df.loc[df['session_id']==sid, 'course'].iloc[0]} ({df.loc[df['session_id']==sid, 'day'].iloc[0]} {df.loc[df['session_id']==sid, 'start_time'].iloc[0]})",
    )
    if st.button("Find Conflict-Free Slots", type="primary"):
        suggestions = suggest_reschedule(df, chosen_sid)
        if not suggestions:
            st.warning("No completely conflict-free standard slots found for this session.")
        else:
            st.success(f"Found {len(suggestions)} conflict-free alternative slot(s):")
            st.dataframe(pd.DataFrame(suggestions), use_container_width=True, hide_index=True)

# === TAB 4: RAW DATA ===
with tab_data:
    st.subheader("Full Timetable Data")
    st.dataframe(df, use_container_width=True, hide_index=True)
