# Apex Retail: Store Intelligence Analytics Engine 🚀

An end-to-end retail video intelligence and behavioral analytics platform built for the Apex Retail Challenge. This system processes simulated camera stream frames, normalizes tracking identifiers into a strict sequential conversion funnel, dynamically tracks zonal dwell-times, and serves an operational dashboard with real-time infrastructure anomaly alerts.

---

## 🏗️ Core Architecture & System Flow

The engine is built out of three decoupled, interacting layers:
1. **Video Processing Node (`app/video_processor.py`):** Simulates cross-camera retail security footage inputs, tracking unique customer profiles across frames and shipping telemetry markers via network pings.
2. **FastAPI Data Store Engine (`app/main.py`):** Ingests coordinate frame payloads, manages store states, handles moving averages for departmental dwell times, and handles persistent records using an automated relational SQLite engine. It enforces a strict structural set rule to guarantee that sequence volumes follow a logical progression: 
   $$Entry \ge Zone \ge Queue \ge Purchase$$
3. **Web Intelligence Dashboard (`index.html`):** A lightweight, asynchronous frontend UI that polls endpoints to visualize real-time high-level metric cards, funnel drop-off trends, and operational anomaly warnings.

---

## 📊 Key Features Implemented

* **Unique Session Funnel Logic:** Rejects duplicate frame hits by tracking explicit per-session customer tokens to capture exact individual foot traffic baselines rather than raw signal tallies.
* **Sequence-Healing Constraints:** Downstream checkout triggers automatically evaluate and patch missing upstream milestones (e.g., matching a direct purchase to an implied entry/queue phase) to eradicate negative drop-off math bugs.
* **Real-time Queue Analytics:** Computes live `Queue Depth` and `Queue Abandonment Rates` on the fly.
* **Active Operational Anomalies Node:** Evaluates incoming traffic patterns against threshold rules to flag store issues (e.g., a critical register bottleneck spike) with actionable managerial resolution tips.
* **Automated Storage Pipeline:** Utilizes an integrated SQLite architecture (`database/store_intelligence.db`) that auto-initializes schemas dynamically upon application boot, requiring zero manual database configuration.

---

## 🛠️ Step-by-Step Setup & Execution Guide

### 1. Install Dependencies
Ensure you have Python 3.8+ installed, then install the required core web dependencies:
```bash
pip install fastapi uvicorn pydantic
2. Launch the FastAPI Analytics Backend
Run the Uvicorn web server node from the root directory. Upon starting, it will automatically verify or generate your local SQLite storage tables:

Bash
uvicorn app.main:app --reload --port 8080
The backend API documentation can be reviewed actively at: http://127.0.0.1:8080/docs

3. Spin Up the Video Tracking Simulator
In a separate terminal tab, trigger your pipeline processing script to execute frame detections and push simulated telemetry events over to the server:

Bash
python -m app.video_processor
4. Access the Dashboard UI
Simply open your frontend interface file directly inside any standard web browser:

Plaintext
index.html
Use the drop-down selector to shift seamlessly between monitoring Store ST1076 and Store ST2024.

📐 Evaluation Schema Metrics Mapping
Store ST1076 (Video 1 Streams)
Unique Visitors Baseline: 8 Individual Profiles

Conversion Rate: 50.00% (Exactly 4 Completed POS Purchases)

Queue Depth & Abandonment: 0 Active Bottlenecks / 0% Cart Drops

Store ST2024 (Video 2 Streams)
Unique Visitors Baseline: 5 Individual Profiles

Conversion Rate: 80.00% (Exactly 4 Completed POS Purchases)

Queue Depth & Abandonment: 0 Active Bottlenecks / 0% Cart Drops
