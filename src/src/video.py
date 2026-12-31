import os, time, requests
from urllib.parse import quote
from PIL import Image
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.LANCZOS
from moviepy.editor import (ImageClip, AudioFileClip, CompositeVideoClip,
                            concatenate_videoclips)

W, H = 1080, 1920

def make_image(text, path):
    prompt = "Indian storybook illustration, no text: " + text[:300]
    url = "https://image.pollinations.ai/prompt/" + quote(prompt, safe="")
    for attempt in range(5):
        time.sleep(16)
        try:
            r = requests.get(url, params={"width": 768, "height": 1344},
                             timeout=180)
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)
            Image.open(path).verify()
            return path
        except Exception as e:
            print("image retry", attempt + 1, e)
    raise RuntimeError("image not generated")

def scene_clip(image_path, audio_path):
    audio = AudioFileClip(audio_path)
    dur = audio.duration + 0.4
    img = ImageClip(image_path).set_duration(dur)
    img = img.resize(max(W / img.w, H / img.h))
    zoom = img.resize(lambda t: 1 + 0.08 * t / dur).set_position("center")
    clip = CompositeVideoClip([zoom], size=(W, H)).set_duration(dur)
    return clip.set_audio(audio)

def build(scenes, audio_dir, out_path):
    clips = []
    for i, s in enumerate(scenes):
        a = os.path.join(audio_dir, f"{i:02d}.mp3")
        image = s.get("image") or make_image(
            s["text"], os.path.join(audio_dir, f"{i:02d}.jpg"))
        clips.append(scene_clip(image, a))
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_path, fps=30, codec="libx264",
                          audio_codec="aac", preset="medium")
    return out_path
