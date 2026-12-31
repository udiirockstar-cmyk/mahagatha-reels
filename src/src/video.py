import os
from PIL import Image, ImageDraw, ImageFont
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

def make_image(text, path, idx):
    img = Image.new("RGB", (W, H), COLORS[idx % len(COLORS)])
    d = ImageDraw.Draw(img)
    fp = find_font()
    font = ImageFont.truetype(fp, 64) if fp else ImageFont.load_default()
    lines, line = [], ""
    for w in text.split():
        if d.textlength(line + " " + w, font=font) > W - 160:
            lines.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    lines.append(line)
    y = (H - len(lines) * 100) // 2
    for l in lines:
        x = (W - d.textlength(l, font=font)) // 2
        d.text((x, y), l, font=font, fill=(255, 255, 255))
        y += 100
    img.save(path)
    return path

def scene_clip(image_path, audio_path):
    audio = AudioFileClip(audio_path)
    dur = audio.duration + 0.4
    img = ImageClip(image_path).set_duration(dur)
    zoom = img.resize(lambda t: 1 + 0.05 * t / dur).set_position("center")
    clip = CompositeVideoClip([zoom], size=(W, H)).set_duration(dur)
    return clip.set_audio(audio)

def build(scenes, audio_dir, out_path):
    clips = []
    for i, s in enumerate(scenes):
        a = os.path.join(audio_dir, f"{i:02d}.mp3")
        image = s.get("image") or make_image(
            s["text"], os.path.join(audio_dir, f"{i:02d}.png"), i)
        clips.append(scene_clip(image, a))
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_path, fps=30, codec="libx264",
                          audio_codec="aac", preset="medium")
    return out_path
