import sys, json, os
from tts import speak
from video import build

story = sys.argv[1]
with open(f"stories/{story}.json", encoding="utf-8") as f:
    data = json.load(f)

os.makedirs("output/audio", exist_ok=True)
for i, s in enumerate(data["scenes"]):
    speak(s["text"], f"output/audio/{i:02d}.mp3")

out = f"output/{story}.mp4"
build(data["scenes"], "output/audio", out)
print("done", out)
