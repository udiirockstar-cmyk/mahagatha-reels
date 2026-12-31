import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.LANCZOS
from moviepy.editor import (ImageClip, AudioFileClip, CompositeVideoClip,
                            concatenate_videoclips)

W, H = 1080, 1920
COLORS = [(40, 30, 80), (80, 30, 40), (20, 70, 70), (70, 50, 20), (30, 50, 90)]

def find_font():
    for p in ["/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf",
              "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"]:
        if os.path.exists(p):
            return p
    return None

def get_font(size):
    fp = find_font()
    return ImageFont.truetype(fp, size) if fp else ImageFont.load_default()

def make_image(path, idx):
    Image.new("RGB", (W, H), COLORS[idx % len(COLORS)]).save(path)
    return path

def load_full(image_path):
    img = Image.open(image_path).convert("RGB")
    return np.array(ImageOps.fit(img, (W, H), Image.LANCZOS))

def caption_image(text):
    font = get_font(70)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines, line = [], ""
    for w in text.split():
        test = (line + " " + w).strip()
        if line and d.textlength(test, font=font) > W - 200:
            lines.append(line)
            line = w
        else:
            line = test
    lines.append(line)
    img = Image.new("RGBA", (W, len(lines) * 110 + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 0, W - 40, img.height), radius=30, fill=(0, 0, 0, 150))
    y = 20
    for l in lines:
        x = (W - d.textlength(l, font=font)) // 2
        d.text((x, y), l, font=font, fill=(255, 230, 90),
               stroke_width=3, stroke_fill=(0, 0, 0))
        y += 110
    return np.array(img)

def captions(text, speech_dur, size=5):
    words = text.split()
    chunks = [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
    total = sum(len(c) for c in chunks) or 1
    clips, start = [], 0.0
    for c in chunks:
        dur = speech_dur * len(c) / total
        clips.append(ImageClip(caption_image(c)).set_start(start)
                     .set_duration(dur).set_position(("center", 1300)))
        start += dur
    return clips

def scene_clip(image_path, audio_path, text, idx):
    audio = AudioFileClip(audio_path)
    dur = audio.duration + 0.4

    def scale(t):
        p = t / dur
        return 1.05 + 0.10 * (p if idx % 2 == 0 else 1 - p)

    def position(t):
        s = scale(t)
        x = (W - W * s) / 2 + 14 * np.sin(2 * np.pi * t / 4)
        y = (H - H * s) / 2 + 18 * np.sin(2 * np.pi * t / 3)
        return (x, y)

    base = ImageClip(load_full(image_path)).set_duration(dur)
    moving = base.resize(scale).set_position(position)
    layers = [moving] + captions(text, audio.duration)
    clip = CompositeVideoClip(layers, size=(W, H)).set_duration(dur)
    return clip.set_audio(audio)

def build(scenes, audio_dir, out_path):
    clips = []
    for i, s in enumerate(scenes):
        a = os.path.join(audio_dir, f"{i:02d}.mp3")
        image = s.get("image") or make_image(
            os.path.join(audio_dir, f"{i:02d}.png"), i)
        clips.append(scene_clip(image, a, s["text"], i))
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_path, fps=30, codec="libx264",
                          audio_codec="aac", preset="medium")
    return out_path
