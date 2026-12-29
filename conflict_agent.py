"""
Timetable Conflict Detection & Resolution Agent
-----------------------------------------------
Detects overlapping sessions across Faculty, Room, and Student Batch,
flags Room Capacity violations, and suggests conflict-free alternative slots.
"""

from datetime import datetime
import pandas as pd

DAYS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
CANDIDATE_SLOTS = [
    ("09:00", "10:00"),
    ("10:00", "11:00"),
    ("11:00", "12:00"),
    ("12:00", "13:00"),
    ("14:00", "15:00"),
    ("15:00", "16:00"),
    ("16:00", "17:00"),
]


def _to_minutes(t_str: str) -> int:
    """Convert HH:MM string to minutes since midnight."""
    dt = datetime.strptime(str(t_str).strip(), "%H:%M")
    return dt.hour * 60 + dt.minute


def _overlaps(s1: int, e1: int, s2: int, e2: int) -> bool:
    """Return True if two time intervals [s1, e1) and [s2, e2) overlap."""
    return max(s1, s2) < min(e1, e2)


def detect_conflicts(df: pd.DataFrame) -> pd.DataFrame:
    """
    Scan a timetable DataFrame and return a DataFrame of detected conflicts
    (Room Clash, Faculty Clash, Batch Clash, and Capacity Overflow).
    """
    records = df.to_dict(orient="records")
    conflicts = []

    # 1. Check capacity violations
    for r in records:
        if "students" in r and "room_capacity" in r:
            if int(r["students"]) > int(r["room_capacity"]):
                conflicts.append({
                    "type": "Room Capacity Overflow",
                    "severity": "Medium",
                    "day": r["day"],
                    "time_window": f"{r['start_time']}–{r['end_time']}",
                    "sessions": r["session_id"],
                    "resource": r["room"],
                    "details": f"{r['course']} has {r['students']} students in {r['room']} (cap: {r['room_capacity']}).",
                })

    # 2. Pairwise overlap checks on the same day
    n = len(records)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = records[i], records[j]
            if a["day"] != b["day"]:
                continue

            sa, ea = _to_minutes(a["start_time"]), _to_minutes(a["end_time"])
            sb, eb = _to_minutes(b["start_time"]), _to_minutes(b["end_time"])
            if not _overlaps(sa, ea, sb, eb):
                continue

            window = f"{max(a['start_time'], b['start_time'])}–{min(a['end_time'], b['end_time'])}"
            pair_ids = f"{a['session_id']} ↔ {b['session_id']}"

            if a["faculty"] == b["faculty"]:
                conflicts.append({
                    "type": "Faculty Double-Booking",
                    "severity": "High",
                    "day": a["day"],
                    "time_window": window,
                    "sessions": pair_ids,
                    "resource": a["faculty"],
                    "details": f"{a['faculty']} is assigned to both {a['course']} and {b['course']}.",
                })

            if a["room"] == b["room"]:
                conflicts.append({
                    "type": "Room Clash",
                    "severity": "High",
                    "day": a["day"],
                    "time_window": window,
                    "sessions": pair_ids,
                    "resource": a["room"],
                    "details": f"{a['room']} is booked for both {a['course']} and {b['course']}.",
                })

            if a["batch"] == b["batch"]:
                conflicts.append({
                    "type": "Student Batch Clash",
                    "severity": "High",
                    "day": a["day"],
                    "time_window": window,
                    "sessions": pair_ids,
                    "resource": a["batch"],
                    "details": f"Batch {a['batch']} has overlapping classes: {a['course']} and {b['course']}.",
                })

    if not conflicts:
        return pd.DataFrame(columns=["type", "severity", "day", "time_window", "sessions", "resource", "details"])
    return pd.DataFrame(conflicts)


def suggest_reschedule(df: pd.DataFrame, session_id: str) -> list[dict]:
    """
    Find up to 5 conflict-free (Day, Start, End) suggestions for the given session_id
    without changing its faculty, room, or student batch.
    """
    target_rows = df[df["session_id"] == session_id]
    if target_rows.empty:
        return []
    target = target_rows.iloc[0]
    others = df[df["session_id"] != session_id].to_dict(orient="records")

    suggestions = []
    for day in DAYS_ORDER[:5]:
        for start_t, end_t in CANDIDATE_SLOTS:
            st_m, en_m = _to_minutes(start_t), _to_minutes(end_t)
            has_clash = False
            for o in others:
                if o["day"] != day:
                    continue
                if _overlaps(st_m, en_m, _to_minutes(o["start_time"]), _to_minutes(o["end_time"])):
                    if (
                        o["faculty"] == target["faculty"]
                        or o["room"] == target["room"]
                        or o["batch"] == target["batch"]
                    ):
                        has_clash = True
                        break
            if not has_clash:
                suggestions.append({
                    "day": day,
                    "start_time": start_t,
                    "end_time": end_t,
                    "room": target["room"],
                })
                if len(suggestions) >= 5:
                    return suggestions
    return suggestions
