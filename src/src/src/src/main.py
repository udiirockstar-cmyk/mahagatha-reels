import json, os, sys
from tts import speak
from video import build
from post import post_reel

story = sys.argv[1]
video_url = os.environ.get("VIDEO_URL")

data = json.load(open(f"stories/{story}.json", encoding="utf-8"))
os.makedirs("output/audio", exist_ok=True)

for i, s in enumerate(data["scenes"]):
    speak(s["text"], f"output/audio/{i:02d}.mp3")

out = f"output/{story}.mp4"
build(data["scenes"], "output/audio", out)
print("Video ready:", out)

if video_url:
    print(post_reel(video_url, data["caption"]))
