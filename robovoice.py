import numpy as np
import pyttsx3
import sounddevice as sd
import tempfile
import wave
import os

# === CONFIG ===
sample_rate = 44600
pitch_shift = 0.7
mod_freq = 320

def ring_modulate(audio, freq, sample_rate):
    t = np.arange(len(audio)) / sample_rate
    modulator = np.sin(2 * np.pi * freq * t)
    return audio * modulator

def process_audio(filename):
    with wave.open(filename, 'rb') as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        audio_data = wf.readframes(n_frames)
    
    audio = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
    if n_channels > 1:
        audio = audio.reshape(-1, n_channels)[:, 0]  # Convert to mono

    modulated = ring_modulate(audio, mod_freq, sample_rate)

    # Pitch shift by crude resampling
    resampled = np.interp(
        np.linspace(0, len(modulated), int(len(modulated) / pitch_shift)),
        np.arange(len(modulated)),
        modulated
    )
    
    resampled = resampled / np.max(np.abs(resampled))  # Normalize to prevent clipping
    return resampled.astype(np.float32)

def speak_and_process(text):
    engine = pyttsx3.init()
    tmp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    tmp_filename = tmp_wav.name
    tmp_wav.close()

    engine.save_to_file(text, tmp_filename)
    engine.runAndWait()

    audio = process_audio(tmp_filename)
    sd.play(audio, int(sample_rate * pitch_shift))
    sd.wait()

    os.remove(tmp_filename)

try:
    while True:
        user_input = input("Enter text to speak ('q' to quit): ")
        if user_input.lower() == 'q':
            break
        speak_and_process(user_input)

except KeyboardInterrupt:
    print("\n Doneskis on foe nem grave.")
