# Architectural Design Document: Store Intelligence Platform 🏗️

## 1. High-Level Architecture Overview
The Purplle Store Intelligence Analytics Platform decomposes the real-world operational challenges of physical retail into a decoupled, three-tier ecosystem:
* **The Ingestion & Processing Layer (`app/video_processor.py`):** Simulates cross-camera video pipelines, parsing simulated frames, establishing object tracks, and delivering structural telemetry over HTTP network layers.
* **The High-Performance API Store Layer (`app/main.py`):** A lightweight FastAPI framework serving state management arrays, statistical analytical nodes, and threshold configuration processors.
* **The Asynchronous Interface Layer (`index.html`):** A front-end visual canvas executing automated JavaScript background polls to map live pipeline shifts, drop-offs, and operational infrastructure metrics.

## 2. Sequence-Healing Logic & Flow Integrity
A primary engineering obstacle in multi-camera setups is occlusion, tracking fracture, or incomplete step captures. For instance, a shopper might enter a checkout line where their target identifier undergoes a quick ID-swap or missing frame read. 

To maintain strict data integrity without rendering deceptive metrics, a downstream validation node was introduced at the backend ingestion point. When an isolated milestone signals a mature checkout state (e.g., `PURCHASE`), the ingestion layer backwards-evaluates missing sequence history, forcing automatic self-healing insertions into prior chronological milestone sets (`ENTRY`, `ZONE_VISIT`, `QUEUE`). This engineering pattern guarantees compliance with the architectural gate constraint:
$$\text{Entry} \ge \text{Zone Browsing} \ge \text{Billing Queue} \ge \text{Final Purchases}$$

## 3. AI-Assisted Decisions
In alignment with the challenge guidelines, several key implementation patterns were modeled and refined utilizing Large Language Models:
* **Unique Funnel Set Constraints:** AI models guided the selection of data-isolated memory `set()` groupings rather than increment counters to natively handle multi-frame deduplication filters.
* **Proactive Operational Anomaly Logic:** AI was used to build out the structural logic for evaluating the current delta between queue entry limits and finalized transactions to output clear, actionable steps for managers on the frontend UI.