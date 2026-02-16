# intent_engine.py

def detect_document_intent(results):
    """
    Detects Folders/Books (YOLO ID 73) and Backpacks (YOLO ID 24).
    """
    stats = {"folders": 0, "backpacks": 0}
    for box in results[0].boxes:
        cls = int(box.cls[0])
        if cls == 73: stats["folders"] += 1
        elif cls == 24: stats["backpacks"] += 1
            
    return stats

def get_process_recommendation(stats):
    if stats["folders"] > 3:
        return "📁 HIGH PAPERWORK LOAD: Recommend opening Finance Window."
    return "🟢 Standard processing load."
