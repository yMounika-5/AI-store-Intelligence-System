import json
import sqlite3
import os

DB_PATH = os.path.join("database", "store_intelligence.db")
JSONL_PATH = os.path.join("data", "sample_events.jsonl")

def init_db():
    # Automatically build the database subfolder if missing
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Unified tracking layout
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_telemetry (
            unique_id TEXT PRIMARY KEY,
            event_type TEXT,
            derived_track_id TEXT,
            camera_id TEXT,
            is_staff INTEGER,
            zone_name TEXT
        );
    """)
    conn.commit()
    return conn

def run_ingestion():
    if not os.path.exists(JSONL_PATH):
        print(f"❌ Aborting: Missing target telemetry stream file at {JSONL_PATH}")
        return

    conn = init_db()
    cursor = conn.cursor()
    records_written = 0

    print("⏳ Parsing target telemetry and running anti-pollution staff filters...")

    with open(JSONL_PATH, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                event_type = event.get("event_type")
                camera_id = event.get("camera_id")
                
                # Extract identifiers based on schema event styles
                if event_type in ["entry", "exit"]:
                    raw_id = event.get("id_token")
                    is_staff = 1 if event.get("is_staff") is True else 0
                    zone_name = "Entry Gate"
                elif "zone" in event_type or "queue" in event_type:
                    raw_id = str(event.get("track_id"))
                    is_staff = 0 # Default assumption for localized zone streams
                    zone_name = event.get("zone_name", "Browsing Area")
                else:
                    continue

                if not raw_id:
                    continue

                # Form a distinct entry key
                unique_key = f"{event_type}_{raw_id}_{idx}"

                cursor.execute("""
                    INSERT OR REPLACE INTO system_telemetry (unique_id, event_type, derived_track_id, camera_id, is_staff, zone_name)
                    VALUES (?, ?, ?, ?, ?, ?);
                """, (unique_key, event_type, raw_id, camera_id, is_staff, zone_name))
                records_written += 1

            except Exception as e:
                print(f"⚠️ Skipping row index {idx} due to read error: {e}")
                continue

    conn.commit()
    conn.close()
    print(f"🎉 Success! Filtered and loaded {records_written} database rows.")

if __name__ == "__main__":
    run_ingestion()