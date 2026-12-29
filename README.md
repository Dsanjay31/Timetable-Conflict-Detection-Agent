# Timetable Conflict Detection Agent

An open-source, interactive scheduling audit tool built with **Python**, **Streamlit**, **pandas**, and **Plotly**. It works out of the box with a pre-seeded sample timetable and requires no paid APIs or external databases.

## Features
- **Automated Conflict Detection:** Scans timetables for **Faculty Double-Booking**, **Room Clashes**, **Student Batch Clashes**, and **Room Capacity Overflows**.
- **Interactive Visual Schedule:** Day-by-day Plotly Gantt timeline showing room utilisation and overlapping blocks.
- **Smart Reschedule Agent:** Recommends up to 5 conflict-free alternative time slots for any selected session.
- **Custom CSV Support:** Upload your own timetable CSV or export the audit report as a downloadable CSV.

## Tech Stack
- **UI:** Streamlit
- **Data Processing:** pandas
- **Visualisation:** Plotly
- **Algorithm:** Interval overlap & constraint-checking agent (`conflict_agent.py`)

## Project Structure
```text
timetable_conflict_agent/
├── app.py                   # Main Streamlit web application
├── conflict_agent.py        # Overlap detection & reschedule suggestion engine
├── requirements.txt         # Python dependencies
├── README.md                # Project documentation
└── data/
    └── sample_timetable.csv # Pre-seeded schedule with intentional conflicts
```

## Setup & Run Locally
1. **Extract** the `.zip` archive and enter the project folder:
   ```bash
   cd timetable_conflict_agent
   ```
2. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS / Linux:
   source venv/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Launch the app:**
   ```bash
   streamlit run app.py
   ```
The app will open automatically in your browser at `http://localhost:8501`.
