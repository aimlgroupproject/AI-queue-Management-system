# accessibility_engine.py

def detect_disability_needs(results):
    """
    Detects wheelchairs (YOLO ID 63).
    Returns count and a boolean alert.
    """
    wheelchair_count = 0
    for box in results[0].boxes:
        if int(box.cls[0]) == 63: 
            wheelchair_count += 1
            
    has_need = wheelchair_count > 0
    return wheelchair_count, has_need

def get_accessibility_alert(has_need):
    if has_need:
        return "🆘 PRIORITY: Disability assistance detected. Clear Counter 1."
    return "✅ No physical assistance needs detected."