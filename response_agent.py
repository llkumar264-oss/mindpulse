
import google.generativeai as genai
import os


GEMINI_API_KEY = "AIzaSyAm6kg0wIHJBV2h-xaLXNr77b_xt1MEFy8"

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.0-flash")   

def generate_response(state):
    user_text = state.get("text", "")

    if not user_text:
        state["reply"] = "I’m here with you."
        return state

    try:
        prompt = f"""
You are MindPulse, a short, warm, human-like emotional support companion.

- Reply in **3 to 4 short sentences max**.
- Keep tone empathetic, conversational, never robotic.
- Do not repeat the user’s text.
- Adapt tone to emotion: {state.get("emotion")}
- Stress score: {state.get("stress_score")}

User: "{user_text}"
MindPulse:
"""

        response = model.generate_content(prompt)

        state["reply"] = response.text.strip()

        return state

    except Exception as e:
        print("[Response Agent] Gemini Error:", e)
        state["reply"] = "I'm here with you — tell me more."
        return state
