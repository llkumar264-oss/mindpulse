def decide_action(state):
    
    stress = state.get("stress_level", "Low")
    emotion = state.get("emotion", "neutral")

    if stress == "High":
        action = "Suggest breathing exercises or talking to a counselor."
    elif stress == "Medium":
        action = "Recommend short walk, journaling, or a 2-minute calm break."
    else:
        action = "Encourage positive activities — you seem relaxed!"

    
    state["action"] = action
    print(f"[Action Agent] Suggested action: {action}")
    return state


if __name__ == "__main__":
    test_state = {"stress_level": "High", "emotion": "fear"}
    print(decide_action(test_state))
