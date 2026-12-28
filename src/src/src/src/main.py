import json, os, sys, subprocess
from tts import speak
from video import build
from post import post_reel

story = sys.argv[1]

data = json.load(open(f"stories/{story}.json", encoding="utf-8"))
os.makedirs("output/audio", exist_ok=True)

for i, s in enumerate(data["scenes"]):
    speak(s["text"], f"output/audio/{i:02d}.mp3")

out = f"output/{story}.mp4"
build(data["scenes"], "output/audio", out)
print("Video ready:", out)

repo = os.environ.get("GITHUB_REPOSITORY")
if repo:
    # release बनाओ, अगर पहले से है तो बस आगे बढ़ जाओ
    subprocess.run(["gh", "release", "create", "videos", "--notes", "Reels"])
    subprocess.run(["gh", "release", "upload", "videos", out, "--clobber"], check=True)
    video_url = f"https://github.com/{repo}/releases/download/videos/{story}.mp4"
    print(post_reel(video_url, data["caption"]))
else:
    print("GITHUB_REPOSITORY नहीं मिला, पोस्ट नहीं किया।")
