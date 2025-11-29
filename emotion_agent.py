
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import re


tokenizer = AutoTokenizer.from_pretrained("j-hartmann/emotion-english-distilroberta-base")
model = AutoModelForSequenceClassification.from_pretrained("j-hartmann/emotion-english-distilroberta-base")
labels = ['anger', 'disgust', 'fear', 'joy', 'neutral', 'sadness', 'surprise']

NEGATIVE_KEYWORDS = {"sad", "depressed", "anxious", "anxiety", "suicid", "hopeless", "tired", "bad", "not feeling"}
POSITIVE_KEYWORDS = {"happy", "good", "great", "joy", "excited", "relieved"}

def keyword_emotion(text):
    txt = text.lower()
    neg = any(k in txt for k in NEGATIVE_KEYWORDS)
    pos = any(k in txt for k in POSITIVE_KEYWORDS)
    if neg and not pos:
        return "sadness"
    if pos and not neg:
        return "joy"
    return None

def modifier_score(text):
    
    score = 0
    if re.search(r"\bnot\b|\bno\b|\bnever\b", text, re.I):
        score -= 1
    if re.search(r"\breally\b|\bvery\b|\bextremely\b|\bso\b", text, re.I):
        score += 1
    return score

def detect_emotion(state):
    text = state.get("text", "") if isinstance(state, dict) else str(state)
    text = (text or "").strip()
    
    if not text:
        state["emotion"] = "neutral"
        return state

   
    inputs = tokenizer(text, return_tensors="pt")
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        model_emotion = labels[torch.argmax(probs)]

    
    kw_emotion = keyword_emotion(text)

    
    mod = modifier_score(text)

   
    final = model_emotion
    if kw_emotion is not None:
        final = kw_emotion
    else:
        
        if mod < 0 and final == "joy":
            final = "neutral"
        if mod > 0 and final == "sadness":
            final = "sadness"  
    state["emotion"] = final
    state["emotion_confidence"] = float(probs.max().item())
    return state
