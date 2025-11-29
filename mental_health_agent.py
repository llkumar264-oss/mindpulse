
import re
from statistics import mean

NEG_WORDS = ["tired","depressed","anxious","panic","hopeless","suicidal","overwhelmed","stressed","bad","not feeling"]
MED_WORDS = ["worried","nervous","confused","stressed","pressure","deadline"]

def word_score(text):
    txt = text.lower()
    score = 0
    for w in NEG_WORDS:
        if w in txt:
            score += 15
    for w in MED_WORDS:
        if w in txt:
            score += 7

    if re.search(r"\bvery\b|\breally\b|\bextremely\b", txt):
        score += 10
    return min(score, 100)

def assess_stress(state):
    text = state.get("text","").lower()
    emotion = state.get("emotion","neutral")
    
    base = word_score(text)
    
    emotion_map = {"fear": 20, "sadness":25, "anger":15, "joy": -5, "neutral": 0, "surprise":5}
    base += emotion_map.get(emotion, 0)
   
    stress_score = max(0, min(100, base))
    
    if stress_score >= 70:
        label = "High"
    elif stress_score >= 35:
        label = "Medium"
    else:
        label = "Low"
    state["stress_score"] = int(stress_score)
    state["stress_level"] = label
    
    mhs = max(0, min(10, round(10 - (stress_score/10), 1)))
    state["mental_health_score"] = mhs

    return state
