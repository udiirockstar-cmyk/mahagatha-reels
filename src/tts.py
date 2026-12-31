import edge_tts

VOICE = "hi-IN-MadhurNeural"  # महिला: hi-IN-SwaraNeural

def speak(text, out_path):
    edge_tts.Communicate(text, VOICE).save_sync(out_path)
    return out_path
