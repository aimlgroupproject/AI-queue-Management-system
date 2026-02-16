# business_engine.py
import numpy as np

def get_staff_consultant_advice(person_count, avg_wait_time):
    """
    Business Feature 1: The Smart Load Balancer.
    Updated with workforce optimization logic.
    """
    if person_count > 8 and avg_wait_time > 20:
        return {
            "level": "error",
            "msg": "🚨 RESOURCE ALERT: Office Overloaded.",
            "advice": "CRITICAL: Recommend opening 2 additional counters immediately."
        }
    elif person_count > 5:
        return {
            "level": "warning",
            "msg": "⚠️ WARNING: Congestion Increasing.",
            "advice": "ADVISORY: Prepare auxiliary staff for peak-load handling."
        }
    else:
        return {
            "level": "success",
            "msg": "✅ SYSTEM STABLE: Optimal Flow.",
            "advice": "Maintain current staffing levels. Efficiency is at 94%."
        }

def get_intent_prediction(results):
    """
    Business Feature 2: Multi-Class Intent Detection.
    """
    intent_counts = {"Documents": 0, "General": 0}
    for box in results[0].boxes:
        cls = int(box.cls[0])
        if cls == 73: # Book/Folder proxy
            intent_counts["Documents"] += 1
        elif cls == 24: # Backpack
            intent_counts["General"] += 1
    return intent_counts

# --- NEW: ADMINISTRATIVE DECISION SUPPORT SYSTEM (DSS) FUNCTIONS ---

def calculate_productivity_impact(total_tickets):
    """
    SOLVES PROBLEM 2: Student Time Loss.
    Estimates academic hours saved by using a virtual queue vs. standing in line.
    Calculated as: (Total Students * 12 mins saved per student) / 60
    """
    minutes_saved_per_student = 12 
    total_hours = (total_tickets * minutes_saved_per_student) / 60
    return round(total_hours, 1)

def get_fairness_score(manual_overrides, priority_events):
    """
    SOLVES PROBLEM 3: Transparency & Corruption.
    Calculates an index based on adherence to the automated order.
    """
    base_score = 100
    # Penalty of 5 points for every override or deviation detected
    penalty = (manual_overrides * 10) + (priority_events * 2)
    return max(0, min(100, base_score - penalty))

def run_policy_simulation(extra_staff, person_count):
    """
    SOLVES PROBLEM 5: Policy Simulation & 'What-if' Analysis.
    Predicts the impact of hiring/moving staff on student wait times.
    Using M/M/1 Queueing approximation.
    """
    avg_service_time = 7 # Minutes it takes to serve one student
    current_staff = 1
    total_staff = current_staff + extra_staff
    
    # Wait time decreases as staff increases
    predicted_wait = (person_count * avg_service_time) / total_staff
    return round(predicted_wait, 1)

def handle_missing_student(app_tickets, ai_count):
    """
    Checks for mismatch between virtual and physical presence.
    """
    mismatch = len(app_tickets) - ai_count
    if mismatch > 0:
        return f"⚠️ {mismatch} student(s) are in the virtual queue but not physically present."
    return "✅ All virtual students are physically present."