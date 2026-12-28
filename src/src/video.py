import os
from moviepy.editor import (ImageClip, AudioFileClip, CompositeVideoClip,
                            concatenate_videoclips)

W, H = 1080, 1920

def scene_clip(image_path, audio_path):
    audio = AudioFileClip(audio_path)
    dur = audio.duration + 0.4
    img = ImageClip(image_path).set_duration(dur)
    scale = max(W / img.w, H / img.h)
    img = img.resize(scale)
    zoom = img.resize(lambda t: 1 + 0.08 * t / dur).set_position("center")
    clip = CompositeVideoClip([zoom], size=(W, H)).set_duration(dur)
    return clip.set_audio(audio)

def build(scenes, audio_dir, out_path):
    clips = []
    for i, s in enumerate(scenes):
        a = os.path.join(audio_dir, f"{i:02d}.mp3")
        clips.append(scene_clip(s["image"], a))
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_path, fps=30, codec="libx264",
                          audio_codec="aac", preset="medium")
    return out_path
