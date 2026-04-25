from TTS.api import TTS
from playsound3 import playsound
import os
import torch
import soundfile as sf

device = "cuda" if torch.cuda.is_available() else "cpu"


language = 'ru'
model_id = 'v5_5_ru'
sample_rate = 48000
speaker = 'eugene' #eugene похож на джарвиса, baya прикольно звучит

model, example_text = torch.hub.load(repo_or_dir='snakers4/silero-models',
                                     model='silero_tts',
                                     language=language,
                                     speaker=model_id)
model.to(device)  # gpu or cpu

cache = dict()

if not os.path.exists("./cacheSound"):
    os.makedirs("cacheSound")

if len(os.listdir("./cacheSound/")) != 0:
    cache["Извините, я не понял ваш запрос"] = "./cacheSound/miss_under.wav"

if len(cache.items()) == 0:
    audio = model.apply_tts(text="Извините, я не понял ваш запрос",
                                speaker=speaker,
                                sample_rate=sample_rate)
    sf.write("./cacheSound/miss_under.wav", audio, sample_rate)
    cache["Извините, я не понял ваш запрос"] = "./cacheSound/miss_under.wav"


def speak(text):
    if text in cache:
        playsound(cache[text], block=False)
        return
    audio = model.apply_tts(text=text,
                            speaker=speaker,
                            sample_rate=sample_rate)
    sf.write("resp.wav", audio, sample_rate)
    playsound("./resp.wav", block=False)
    return