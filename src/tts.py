import base64
import subprocess
from google import genai

MODEL = "gemini-2.5-flash-preview-tts"
VOICE = "Charon"
STYLE = "धीमी, गहरी, भावुक कहानी सुनाने वाली आवाज़, ठहराव के साथ"

client = genai.Client()  # GEMINI_API_KEY अपने आप पढ़ता है

def speak(text, out_path):
    interaction = client.interactions.create(
        model=MODEL,
        input=[{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": text,
                "annotations": [{"type": "speech_metadata", "style": STYLE}],
            }],
        }],
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": VOICE}]},
    )
    audio = base64.b64decode(interaction.output_audio.data)
    wav_path = str(out_path) + ".tmp.wav"
    with open(wav_path, "wb") as f:
        f.write(audio)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, str(out_path)], check=True)
    return out_path
