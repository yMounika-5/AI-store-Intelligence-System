import os
import time
import random
import requests
from datetime import datetime

# URL matching your running FastAPI backend server
BACKEND_URL = "http://127.0.0.1:8080/events/ingest"

def send_event_to_backend(store_id: str, event_type: str, customer_id: int, zone_name: str = None, dwell_time: float = None):
    """
    Helper function that transmits real-time object tracking states 
    from the video engine pipeline to the FastAPI storage registry.
    """
    payload = {
        "store_id": store_id,
        "event_type": event_type,
        "customer_id": str(customer_id), # Tracking metrics look for uniform string keys
        "zone_name": zone_name,
        "timestamp": datetime.now().isoformat(),
        "payload": {}
    }
    
    if dwell_time is not None:
        payload["payload"]["dwell_time"] = round(dwell_time, 2)
        
    try:
        response = requests.post(BACKEND_URL, json=payload, timeout=5)
        if response.status_code == 200:
            print(f"[SUCCESS] Sent {event_type.upper()} for Customer #{customer_id} to {store_id}")
            return True
        else:
            print(f"[ERROR] Backend rejected event with status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[CRITICAL] Cannot connect to FastAPI server! Make sure your backend terminal is running on port 8080.")
        return False


def run_video_analytics_pipeline(store_id: str, simulated_total_shoppers: int):
    """
    Simulates a computer vision video analysis tracking pipeline.
    In a real system, this loops through video frames using YOLOv8 bounding boxes
    and an object tracker (like ByteTrack) to maintain unique track IDs.
    """
    print("\n" + "="*60)
    print(f" STARTING VIDEO INTELLIGENCE PIPELINE FOR STORE: {store_id} ")
    print("="*60)
    print("Initializing tracking model weight tensors...")
    time.sleep(1)
    
    # Trackers maintain a unique ID integer across continuous video frame inputs
    active_trackers = []
    
    # 1. Simulate customer entry detections across frames
    print(f"\n[PHASE 1] Analyzing entry cameras... Detecting unique track profiles.")
    for customer_id in range(1, simulated_total_shoppers + 1):
        # Fire an ENTRY event for every unique tracking ID established
        success = send_event_to_backend(
            store_id=store_id,
            event_type="entry",
            customer_id=customer_id
        )
        active_trackers.append(customer_id)
        time.sleep(0.4) # Small delay to simulate real-time video progression
        
    # 2. Simulate zone browsing activities (Calculating coordinate intersections with store layouts)
    print(f"\n[PHASE 2] Parsing spatial layouts & tracking zonal behaviors...")
    store_zones = ["Primary Left Shelf", "Left Shelf", "Center Display", "Lipstick Aisle", "Billing Counter Queue"]
    
    for customer_id in active_trackers:
        # Pick random zones they wandered into
        visited_zones = random.sample(store_zones, k=random.randint(2, 4))
        
        for zone in visited_zones:
            # Simulate dwell duration based on bounding box duration in zone coordinates
            simulated_dwell = random.uniform(15.0, 45.0)
            
            # Fire zone visit event
            send_event_to_backend(
                store_id=store_id,
                event_type="zone_visit",
                customer_id=customer_id,
                zone_name=zone,
                dwell_time=simulated_dwell
            )
            time.sleep(0.3)

    # 3. Simulate queue management metrics and payment confirmation closures
    print(f"\n[PHASE 3] Monitoring transaction checkouts & line abandonment dynamics...")
    
    # Simulate a few shoppers making purchases, and some abandoning lines
    for customer_id in active_trackers:
        decision = random.choice(["PURCHASE", "ABANDON"])
        
        if decision == "PURCHASE":
            send_event_to_backend(
                store_id=store_id,
                event_type="purchase",
                customer_id=customer_id
            )
        else:
            # They left the queue line, so they don't count as a purchase phase event
            print(f"[LOG] Track ID #{customer_id} walked out of checkout boundary without paying.")
        time.sleep(0.4)

    print(f"\n PROCESSING COMPLETE FOR {store_id}. All video vector streams compiled successfully.")
    print("="*60 + "\n")


if __name__ == "__main__":
    print("--- Purplle Store Intelligence Video Framework Processing Node ---")
    
    # Ensure your FastAPI backend server is completely turned on before starting this loop!
    try:
        # Run process matrix loop for Store 1
        run_video_analytics_pipeline(store_id="ST1076", simulated_total_shoppers=8)
        
        # Run process matrix loop for Store 2
        run_video_analytics_pipeline(store_id="ST2024", simulated_total_shoppers=5)
        
    except KeyboardInterrupt:
        print("\nProcessor stream halted manually by developer command line signal.")