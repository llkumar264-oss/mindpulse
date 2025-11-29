import speech_recognition as sr

mics = sr.Microphone.list_microphone_names()

print("\nDetected Microphones:\n")
for i, m in enumerate(mics):
    print(f"{i}: {m}")

print("\nTesting each microphone...\n")

for i, m in enumerate(mics):
    try:
        print(f"Testing index {i}: {m}")
        with sr.Microphone(device_index=i) as source:
            print(f" -> SUCCESS: index {i} is working\n")
    except Exception as e:
        print(f" -> FAIL: index {i} cannot open ({e})\n")
