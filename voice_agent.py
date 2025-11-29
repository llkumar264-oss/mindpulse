#########################################################
#      MindPulse Human-Like Emotion Voice Agent
#      FULL WORKING FILE — FIXED LISTENING + EMOTIONS
#########################################################

import asyncio
import edge_tts
import subprocess
import speech_recognition as sr
from pydub import AudioSegment
import os
import time
import tempfile
import shutil

from main import run_mindpulse   # your LLM brain


#########################################################
# CONFIG
#########################################################

TTS_VOICE = "en-US-JennyNeural"
MAX_REPLY_WORDS = 22
FFPLAY_CMD = "ffplay"

# Emotion → Microsoft TTS speaking style
EMOTION_STYLE = {
    "joy": "cheerful",
    "sadness": "empathetic",
    "anger": "calm",
    "fear": "gentle",
    "surprise": "excited",
    "neutral": "default"
}

#########################################################
# MICROPHONE SETUP (FIXED)
#########################################################

recognizer = sr.Recognizer()
mic = sr.Microphone()

bg = {"heard": False, "text": None}
listener = None

recognizer.energy_threshold = 120
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.2


#########################################################
# CALLBACK — When user speaks
#########################################################

def callback(recognizer_obj, audio):
    """Fires when speech is detected."""
    try:
        text = recognizer_obj.recognize_google(audio)
        bg["text"] = text
        bg["heard"] = True
        print(f"📥 Heard (callback): {text}")
    except:
        pass


#########################################################
# BACKGROUND LISTENER START/STOP
#########################################################

def start_background():
    global listener

    # Stop old listener if running
    if listener is not None:
        try:
            listener(wait_for_stop=False)
        except:
            pass
        listener = None

    print("🎧 Starting background listener...")

    try:
        listener = recognizer.listen_in_background(
            mic, callback, phrase_time_limit=None
        )
    except Exception as e:
        print("❌ Listener start error:", e)


def stop_background():
    global listener
    if listener:
        try:
            listener(wait_for_stop=False)
        except:
            pass
        listener = None


#########################################################
# TEXT CLEANING + SHORTENING
#########################################################

def enforce_short_reply(text):
    words = text.split()
    if len(words) > MAX_REPLY_WORDS:
        text = " ".join(words[:MAX_REPLY_WORDS]) + "."
    return text


#########################################################
# SAD → MOTIVATIONAL BOOST
#########################################################

def emotional_adjustment(text, emotion):
    if emotion == "sadness":
        return (
            text +
            " But remember, you're stronger than you think. I'm right here with you."
        )
    return text


#########################################################
# SSML BUILDER WITH EMOTION
#########################################################

def escape_for_ssml(text):
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
    )


def build_emotional_ssml(text, emotion):
    style = EMOTION_STYLE.get(emotion, "default")

    ssml = f"""
    <speak xmlns:mstts="https://www.w3.org/2001/mstts">
        <voice name="{TTS_VOICE}">
            <mstts:express-as style="{style}">
                {escape_for_ssml(text)}
            </mstts:express-as>
        </voice>
    </speak>
    """
    return ssml


#########################################################
# TTS GENERATION + PLAYBACK
#########################################################

async def generate_tts(ssml, mp3_path):
    communicator = edge_tts.Communicate(ssml, TTS_VOICE)
    await communicator.save(mp3_path)


def convert_mp3_to_wav(mp3, wav):
    audio = AudioSegment.from_file(mp3)
    audio = audio.set_frame_rate(44100).set_sample_width(2).set_channels(1)
    audio.export(wav, format="wav")


def play_interruptable(wav):
    cmd = [FFPLAY_CMD, "-nodisp", "-autoexit", "-loglevel", "panic", wav]
    return subprocess.Popen(cmd)


#########################################################
# TTS SPEAK HANDLER (WITH INTERRUPTION)
#########################################################

def speak_reply(reply, emotion):
    reply = emotional_adjustment(reply, emotion)
    reply = enforce_short_reply(reply)

    ssml = build_emotional_ssml(reply, emotion)

    tmpdir = tempfile.mkdtemp(prefix="mpulse_")
    mp3 = os.path.join(tmpdir, "out.mp3")
    wav = os.path.join(tmpdir, "out.wav")

    try:
        asyncio.run(generate_tts(ssml, mp3))
        convert_mp3_to_wav(mp3, wav)
    except Exception as e:
        print("TTS ERROR:", e)
        return False

    proc = play_interruptable(wav)

    # interruption detection
    interrupted = False
    while proc.poll() is None:
        if bg["heard"]:
            try: proc.kill()
            except: pass
            interrupted = True
            break
        time.sleep(0.02)

    shutil.rmtree(tmpdir, ignore_errors=True)
    return interrupted


#########################################################
# MAIN AGENT LOOP
#########################################################

def start_voice_agent():
    print("\n🎧 Human-Like Voice Agent Running — say anything.\n")

    # 🔥 FIXED MIC INITIALIZATION
    with mic as source:
        print("Calibrating microphone (ambient noise)...")
        recognizer.adjust_for_ambient_noise(source, duration=1)

    print("Mic calibrated. Starting listener…")
    start_background()
    time.sleep(0.5)   # required for thread startup

    try:
        while True:
            # Wait until callback hears voice
            while not bg["heard"]:
                time.sleep(0.05)

            text = bg["text"]
            bg["heard"] = False
            bg["text"] = None

            if not text:
                continue

            # Exit command
            if text.lower().strip() == "exit":
                print("🛑 Stopping agent…")
                break

            print(f"\n🗣 YOU: {text}")

            # LLM brain
            state = run_mindpulse(text)
            if isinstance(state, str):
                state = {"reply": state, "emotion": "neutral"}

            reply = state["reply"]
            emotion = state.get("emotion", "neutral")

            print(f"🤖 ({emotion}) → {reply}")

            interrupted = speak_reply(reply, emotion)

            if interrupted:
                time.sleep(0.05)
                continue

    finally:
        stop_background()


#########################################################

if __name__ == "__main__":
    start_voice_agent()