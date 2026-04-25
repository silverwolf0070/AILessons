import whisper
import wave
import pyaudio
import numpy as np
import re

model = whisper.load_model("base", device="cuda")

CHUNK = 1024        # размер буфера
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
RECORD_SECONDS = 5
OUTPUT_FILE = "output.wav"



# print(sr.Microphone.list_microphone_names() )
def Recogn():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

    frame = []
    print("Запись...")
    for i in range(0, int(RATE/CHUNK*RECORD_SECONDS)):
        data = stream.read(CHUNK)
        frame.append(data)

    stream.stop_stream()
    stream.close()
    p.terminate()

    audio_np = np.frombuffer(b''.join(frame), dtype=np.int16)
    audio_np = audio_np.astype(np.float32) / 32768.0


    result = model.transcribe(audio_np, language="ru")
    text = result["text"].lower()
    text = re.sub(r"[^а-яa-z0-9 ]", "", text)

    return text