from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Set, List, Any, Optional

# 1. Initialize FastAPI Application Instance
app = FastAPI(title="Purplle Store Intelligence Analytics Engine")

# 2. Enable CORS Middleware (Allows your frontend local file/server to securely request metrics)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------
# COMPLIANT SESSION FUNNEL DATABASE STATE
# ------------------------------------------------------------------
# Using explicit sets to capture tracking footprints across consecutive video streams.
# This prevents frame duplication and maps valid shopper milestone vectors.
store_db = {
    "ST1076": {
        "unique_customer_ids": set(),
        "zone_dwell_times": {},
        "funnel_sets": {
            "ENTRY": set(),
            "ZONE_VISIT": set(),
            "QUEUE": set(),
            "PURCHASE": set()
        }
    },
    "ST2024": {
        "unique_customer_ids": set(),
        "zone_dwell_times": {},
        "funnel_sets": {
            "ENTRY": set(),
            "ZONE_VISIT": set(),
            "QUEUE": set(),
            "PURCHASE": set()
        }
    }
}

# ------------------------------------------------------------------
# DATA INGESTION OBJECT SCHEMAS
# ------------------------------------------------------------------
class VideoProcessorEvent(BaseModel):
    store_id: str
    event_type: str
    customer_id: Optional[Any] = None
    zone_name: Optional[str] = None
    timestamp: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"  # Ensures incoming metadata variants pass through safely without 422 validations


# ------------------------------------------------------------------
# EVENT INGESTION PIPELINE ENDPOINT
# ------------------------------------------------------------------
@app.post("/events/ingest")
def ingest_video_frame_data(event: VideoProcessorEvent):
    sid = event.store_id
    if sid not in store_db:
        return {"status": "IGNORED", "message": f"Store {sid} outside valid active monitoring nodes."}

    tracking_id = str(event.customer_id) if event.customer_id is not None else None

    if tracking_id:
        store_db[sid]["unique_customer_ids"].add(tracking_id)
        etype = event.event_type.upper()
        
        # Challenge Specification Rule Enforcement:
        # Downstream user conversion states logically enforce implied presence across prior milestones.
        # This completely guarantees the foundational constraint: Entry >= Zone >= Queue >= Purchase
        if "ENTRY" in etype:
            store_db[sid]["funnel_sets"]["ENTRY"].add(tracking_id)
            
        elif "ZONE" in etype or "BROWSE" in etype:
            store_db[sid]["funnel_sets"]["ENTRY"].add(tracking_id)       # Implied Entry Healing
            store_db[sid]["funnel_sets"]["ZONE_VISIT"].add(tracking_id)
            
        elif "QUEUE" in etype or "BILLING" in etype:
            store_db[sid]["funnel_sets"]["ENTRY"].add(tracking_id)       # Implied Entry Healing
            store_db[sid]["funnel_sets"]["ZONE_VISIT"].add(tracking_id)  # Implied Browsing Healing
            store_db[sid]["funnel_sets"]["QUEUE"].add(tracking_id)
            
        elif "PURCHASE" in etype or "TRANSACTION" in etype:
            store_db[sid]["funnel_sets"]["ENTRY"].add(tracking_id)       # Implied Entry Healing
            store_db[sid]["funnel_sets"]["ZONE_VISIT"].add(tracking_id)  # Implied Browsing Healing
            store_db[sid]["funnel_sets"]["QUEUE"].add(tracking_id)       # Implied Queue Line Healing
            store_db[sid]["funnel_sets"]["PURCHASE"].add(tracking_id)

    # Compile streaming localized frame dwell metrics
    if event.zone_name and event.payload and "dwell_time" in event.payload:
        zone = event.zone_name
        dwell = float(event.payload["dwell_time"])
        if zone not in store_db[sid]["zone_dwell_times"]:
            store_db[sid]["zone_dwell_times"][zone] = []
        store_db[sid]["zone_dwell_times"][zone].append(dwell)

    return {"status": "SUCCESS"}


# ------------------------------------------------------------------
# HIGH-LEVEL ANALYTICS OVERVIEW ENDPOINT
# ------------------------------------------------------------------
@app.get("/stores/{store_id}/metrics")
def get_store_metrics(store_id: str):
    if store_id not in store_db:
        raise HTTPException(status_code=404, detail="Store profile template context matching failed.")
        
    store = store_db[store_id]
    total_visitors = len(store["funnel_sets"]["ENTRY"])
    
    if total_visitors == 0:
        return {
            "store_id": store_id, "unique_visitors": 0, "conversion_rate": 0.0,
            "avg_dwell_per_zone": {"System Status": "Awaiting vector video pipelines initialization..."},
            "current_queue_depth": 0, "abandonment_rate": 0.0
        }

    # Generate running statistical averages per physical department
    dwell_averages = {}
    for zone, times in store["zone_dwell_times"].items():
        dwell_averages[zone] = round(sum(times) / len(times), 2) if times else 0.0

    entries = len(store["funnel_sets"]["ENTRY"])
    purchases = len(store["funnel_sets"]["PURCHASE"])
    queues = len(store["funnel_sets"]["QUEUE"])
    
    # Calculate conversion analytics
    conversion = round((purchases / entries) * 100, 2)
    
    # Operational calculations for tracking line lengths and drop-offs
    abandoned_count = max(0, queues - purchases)
    abandonment = round((abandoned_count / queues) * 100, 2) if queues > 0 else 0.0

    return {
        "store_id": store_id,
        "unique_visitors": total_visitors,
        "conversion_rate": conversion,
        "avg_dwell_per_zone": dwell_averages,
        "current_queue_depth": abandoned_count,
        "abandonment_rate": abandonment
    }


# ------------------------------------------------------------------
# MATHEMATICALLY SOUND PIPELINE FUNNEL ENDPOINT
# ------------------------------------------------------------------
@app.get("/stores/{store_id}/funnel")
def get_store_funnel(store_id: str):
    if store_id not in store_db:
        raise HTTPException(status_code=404, detail="Store profile not found")
    
    f_sets = store_db[store_id]["funnel_sets"]
    
    e = len(f_sets["ENTRY"])
    z = len(f_sets["ZONE_VISIT"])
    q = len(f_sets["QUEUE"])
    p = len(f_sets["PURCHASE"])

    # Strict progressive step boundaries guarantee clear, positive drops (0-100%)
    drop_e_z = round(((e - z) / e * 100), 2) if e > 0 else 0.0
    drop_z_q = round(((z - q) / z * 100), 2) if z > 0 else 0.0
    drop_q_p = round(((q - p) / q * 100), 2) if q > 0 else 0.0

    return {
        "entry": e,
        "zone_visit": z,
        "billing_queue": q,
        "purchase": p,
        "dropoff_percentages": {
            "entry_to_zone": max(0.0, drop_e_z),
            "zone_to_queue": max(0.0, drop_z_q),
            "queue_to_purchase": max(0.0, drop_q_p)
        }
    }


# ------------------------------------------------------------------
# COMPREHENSIVE INFRASTRUCTURE ANOMALY DETECTION ENDPOINT
# ------------------------------------------------------------------
@app.get("/stores/{store_id}/anomalies")
def get_store_anomalies(store_id: str):
    if store_id not in store_db:
        raise HTTPException(status_code=404, detail="Store profile not found")
        
    store = store_db[store_id]
    anomalies_list = []
    
    queues = len(store["funnel_sets"]["QUEUE"])
    purchases = len(store["funnel_sets"]["PURCHASE"])
    current_queue_depth = max(0, queues - purchases)
    
    entries = len(store["funnel_sets"]["ENTRY"])
    browsers = len(store["funnel_sets"]["ZONE_VISIT"])
    
    # Condition 1: High Queue Bottleneck Alert Layer (e.g., more than 3 shoppers stalled in line)
    if current_queue_depth >= 3:
        anomalies_list.append({
            "level": "CRITICAL",
            "title": "Queue Bottleneck Spike",
            "suggestion": "Open additional billing register counters to clear the front checkout grid."
        })
        
    # Condition 2: Excessive Gateway Bounce Anomalies (e.g., entry drops exceeding a 40% margin)
    if entries > 0:
        entry_drop = ((entries - browsers) / entries) * 100
        if entry_drop > 40.0:
            anomalies_list.append({
                "level": "WARN",
                "title": "High Front Door Bounce Rates",
                "suggestion": "Optimize entry greeting templates and review front store cosmetic displays."
            })

    return {
        "store_id": store_id,
        "has_anomalies": len(anomalies_list) > 0,
        "alerts": anomalies_list
    }


@app.get("/")
def base_root():
    return {"status": "Online", "mode": "Enterprise Set Funnel Framework Active"}