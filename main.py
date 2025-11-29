# main.py
from langgraph.graph import StateGraph, END
from emotion_agent import detect_emotion
from mental_health_agent import assess_stress
from planning_agent import plan_for
from action_agent import decide_action
from risk_agent import check_risk
from response_agent import generate_response
from memory_agent import update_memory
import traceback

class State(dict):
    text: str
    emotion: str
    stress_score: int
    stress_level: str
    plan: str
    reply: str
    is_crisis: bool
    mode: str  


graph = StateGraph(State)

graph.add_node("emotion", detect_emotion)
graph.add_node("stress", assess_stress)
graph.add_node("plan", plan_for)
graph.add_node("action", decide_action)
graph.add_node("risk", check_risk)
graph.add_node("reply", generate_response)
graph.add_node("memory", update_memory)


graph.add_edge("emotion", "stress")
graph.add_edge("stress", "plan")
graph.add_edge("plan", "action")
graph.add_edge("action", "risk")
graph.add_edge("risk", "reply")
graph.add_edge("reply", "memory")
graph.add_edge("memory", END)


graph.set_entry_point("emotion")

workflow = graph.compile()


def safe_invoke(user_text: str):
    state = {"text": user_text}
    # Try normal call
    try:
        return workflow.invoke(state)
    except Exception:
        pass
    # Try nested style
    try:
        return workflow.invoke({"state": state})
    except Exception:
        pass
    return None


def wants_motivation(text: str) -> bool:
    if not text:
        return False
    t = text.lower()
    triggers = ["motivat", "cheer me", "encourage me", "i need motivation", "motivate me", "mindpulse motivate"]
    return any(word in t for word in triggers)



def run_mindpulse(text: str):
    
    mode = "motivational" if wants_motivation(text) else "default"

    result = safe_invoke(text)
    if result and isinstance(result, dict):
       
        result["mode"] = mode
        return result

    
    state = {"text": text, "mode": mode}
    try:
        state = detect_emotion(state)
        state = assess_stress(state)
        state = plan_for(state)
        state = decide_action(state)
        state = check_risk(state)

        if not state.get("is_crisis", False):
            state = generate_response(state)
        state = update_memory(state)

        state["mode"] = mode
        return state  

    except Exception:
        traceback.print_exc()
        return {"reply": "I'm here for you.", "emotion": "neutral", "stress_score": 0, "mode": mode}



if __name__ == "__main__":
    print("🧠 MindPulse (LangGraph Runner)\n")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        user = input("You: ").strip()
        if user.lower() in ["exit", "quit"]:
            break

        try:
            result = run_mindpulse(user)
        except Exception:
            traceback.print_exc()
            result = {"reply": "I'm here for you."}

        print(f"\nMindPulse 🤖: {result.get('reply')}")
        print(f"🧠 Emotion: {result.get('emotion')} | ⚡ Stress: {result.get('stress_score')} | mode: {result.get('mode')}\n")
