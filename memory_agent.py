
import json, os
from datetime import datetime, timedelta
from collections import Counter

DATA_PATH = "data/user_memory.json"
os.makedirs("data", exist_ok=True)

def load_memory():
    if os.path.exists(DATA_PATH):
        try:
            with open(DATA_PATH,"r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_memory(mem):
    with open(DATA_PATH,"w") as f:
        json.dump(mem, f, indent=2)

def compute_trends(mem):
   
    cutoff = datetime.now() - timedelta(days=7)
    recent = [
        m for m in mem 
        if datetime.strptime(m["timestamp"], "%Y-%m-%d %H:%M:%S") >= cutoff
    ]

    if not recent:
        return {"weekly_avg_stress": None, "top_emotion": None}

    
    avg = int(
        sum((item.get("stress_score") or 0) for item in recent)
        / max(1, len(recent))
    )

    top = Counter(
        item.get("emotion", "neutral") for item in recent
    ).most_common(1)[0][0]

    return {
        "weekly_avg_stress": avg,
        "top_emotion": top,
        "entries": len(recent)
    }

def update_memory(state):
    mem = load_memory()
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "text": state.get("text",""),
        "emotion": state.get("emotion","neutral"),
        "emotion_confidence": state.get("emotion_confidence", None),
        "stress_score": state.get("stress_score", None),
        "stress_level": state.get("stress_level", None),
        "action": state.get("action", None),
        "reply": state.get("reply", None)
    }

    mem.append(entry)
    save_memory(mem)

    trends = compute_trends(mem)

    state["trends"] = trends
    print(f"[Memory] logged: {entry['emotion']} / stress {entry['stress_score']}")
    return state
