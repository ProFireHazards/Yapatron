import time
import array
import audiobusio
import audiopwmio
import board
import math

mic = audiobusio.PDMIn(
    board.MICROPHONE_CLOCK,
    board.MICROPHONE_DATA,
    sample_rate=16000,
    bit_depth=16
)

speaker = audiopwmio.PWMAudioOut(board.SPEAKER)
speaker.play(None)  # init audio

# Simple buffer
samples = array.array("H", [0] * 128)

def bitcrush(sample, bits=4):
    mask = ~((1 << (16 - bits)) - 1)
    return sample & mask

print("It's ONNN BRO")

while True:
    mic.record(samples, len(samples))
    for i in range(len(samples)):
        crushed = bitcrush(samples[i])
        samples[i] = crushed
    speaker.play(samples, loop=False)
