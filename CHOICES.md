# Engineering Choices Document: Evaluation Log 📝

This document provides explicit rationale for the technical paths, baseline assumptions, and core dependencies selected during the construction of the retail analytics architecture.

## 1. Object Detection & Multi-Object Tracking (MOT) Layout
* **Selected Pattern:** YOLOv8 (You Only Look Once) paired with ByteTrack.
* **Rationale:** Traditional tracking architectures heavily decay accuracy under dense spatial clutter or edge bottlenecks (e.g., tight billing counter crowds). YOLOv8 delivers unmatched bounding box latency metrics at high frame rates. Complementing this with ByteTrack ensures that targets are tracked effectively even through short-term frame occlusions by utilizing low-confidence detection box matching arrays, minimizing false ID-generation cycles.

## 2. Event Payload Schema Design
* **Selected Pattern:** Compact JSON Messaging Structure featuring explicit fields for `store_id`, `event_type`, `customer_id`, `zone_name`, and metadata payloads.
* **Rationale:** Keeping the payload size minimal ensures that the computer vision node can fire high-speed network telemetry without choking local system I/O resources.

## 3. Data Storage Engine
* **Selected Pattern:** Python Native In-Memory Distributed Collections (`set()` structures under global memory schemas).
* **Rationale:** For a high-frequency real-time simulation environment, setting up an external disk-bound relational database layer introduces unneeded thread-blocking latencies. Python `set()` objects run mathematical intersections and additions at an average computational complexity of $O(1)$. This choice provides instant metric response times to frontend dashboard requests while naturally filtering out repetitive frame tracking pings automatically.