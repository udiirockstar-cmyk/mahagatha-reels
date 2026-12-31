import os
import wave
import subprocess
import requests
import edge_tts
from google import genai
from google.genai import types

ELEVEN_VOICE_ID = "tA6LGZpsqStKtSaGiXND"
ELEVEN_MODEL = "eleven_multilingual_v2"

GEMINI_MODEL = "gemini-2.5-flash-preview-tts"
GEMINI_VOICE = "Charon"
STYLE = "धीमी, गहरी, भावुक कहानी सुनाने वाली आवाज़ में, ठहराव के साथ बोलो"
BACKUP_VOICE = "hi-IN-MadhurNeural"


def _eleven(text, out_path):
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVEN_VOICE_ID}",
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
        json={
            "text": text,
            "model_id": ELEVEN_MODEL,
            "voice_settings": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.6},
        },
        timeout=120,
    )
    r.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(r.content)


def _gemini(text, out_path):
    gemini_client = genai.Client(http_options=types.HttpOptions(api_version="v1beta"))
    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=f"{STYLE}: {text}",
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=GEMINI_VOICE)
                )
            ),
        ),
    )
    pcm = response.candidates[0].content.parts[0].inline_data.data
    wav_path = str(out_path) + ".tmp.wav"
    with wave.open(wav_path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(pcm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, str(out_path)], check=True)


def _backup(text, out_path):
    edge_tts.Communicate(text, BACKUP_VOICE, rate="-10%", pitch="-5Hz").save_sync(str(out_path))


def speak(text, out_path):
    for name, fn in (("ElevenLabs", _eleven), ("Gemini", _gemini), ("edge-tts", _backup)):
        try:
            fn(text, out_path)
            print("आवाज़ बनी:", name)
            return out_path
        except Exception as e:
            print(name, "नहीं चला:", e)
    raise RuntimeError("तीनों आवाज़ें नहीं बनीं")
