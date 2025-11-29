
def plan_for(state):
    score = state.get("stress_score", 0)
    plans = {
        "1": "Take 60 seconds of deep breathing. Inhale 4s, hold 4s, exhale 6s.",
        "5": (
            "5-minute reset:\n1) Sit up straight 2) 60s breathing 3) 2-minute grounding (name 5 things you see) "
            "4) Stretch for 1 minute."
        ),
        "10": (
            "10-minute reset: 2 min breathing, 5 min journaling about one positive thing, 3 min walk/stretch."
        )
    }
   
    if score >= 70:
        choice = plans["5"]
    elif score >= 40:
        choice = plans["5"]
    else:
        choice = plans["1"]
    state["plan"] = choice
    return state
