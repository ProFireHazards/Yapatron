import sounddevice as sd
import numpy as np
import queue

# === CONFIG ===
block_size = 14800
sample_rate = 44600
pitch_shift = 1.1   # Slightly deeper voice
mod_freq = 390       # Frequency for ring modulation (Hz)

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(indata.copy())

def ring_modulate(audio, freq, sample_rate):
    t = np.arange(len(audio)) / sample_rate
    modulator = np.sin(2 * np.pi * freq * t)
    return audio * modulator

def audio_loop():
    with sd.InputStream(channels=1, samplerate=sample_rate,
                        blocksize=block_size, callback=callback):
        with sd.OutputStream(channels=1, samplerate=int(sample_rate * pitch_shift),
                             blocksize=int(block_size * pitch_shift)) as out_stream:
            print("Voice Changer Active")
            while True:
                indata = q.get()
                mono = indata[:, 0]

                # === Ring Modulation ===
                modulated = ring_modulate(mono, mod_freq, sample_rate)

                # === Pitch Shift (via crude resample) ===
                resampled = np.interp(
                    np.linspace(0, len(modulated), int(len(modulated) / pitch_shift)),
                    np.arange(len(modulated)),
                    modulated
                )

                resampled = resampled.reshape(-1, 1)
                out_stream.write(resampled.astype(np.float32))
try:
    try:
        audio_loop()
    except KeyboardInterrupt:
        print("\n you stopped it on foe nem")
except Exception as e:
    print(f"I blame Jason for the following error: {e}")
    pass

