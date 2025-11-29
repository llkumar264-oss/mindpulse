import re

CRISIS_KEYWORDS = [
    "suicid", "kill myself", "i want to die", "end my life",
    "harm myself", "cant go on", "don't want to live"
]

def check_risk(state):
    text = state.get("text","").lower()
    for kw in CRISIS_KEYWORDS:
        if kw in text:
            state["is_crisis"] = True
            state["reply"] = (
                "I'm really sorry you’re feeling this way. "
                "I’m not able to provide the help you need right now. "
                "Please contact emergency services or a mental health professional immediately. "
                "If you’re in India, you can call 9152987821 (example helpline) — "
                "if not, please reach your local emergency line."
            )
            
            state["action"] = "CRISIS_CONTACT"
            print("[Risk Agent] Crisis detected. Escalating.")
            return state
    state["is_crisis"] = False
    return state
