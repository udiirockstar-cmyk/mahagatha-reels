import wave
import subprocess
from google import genai
from google.genai import types

MODEL = "gemini-2.5-flash-preview-tts"
VOICE = "Charon"
STYLE = "धीमी, गहरी, भावुक कहानी सुनाने वाली आवाज़ में, ठहराव के साथ बोलो"

client = genai.Client(http_options=types.HttpOptions(api_version="v1beta"))

def speak(text, out_path):
    response = client.models.generate_content(
        model=MODEL,
        contents=f"{STYLE}: {text}",
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=VOICE)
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
    return out_path
