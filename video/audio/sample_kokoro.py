"""A/B samples: current Kokoro lines vs tuned Kokoro, plus a reference clip for Chatterbox."""
import numpy as np, soundfile as sf
from pathlib import Path
from kokoro_onnx import Kokoro

k = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
OUT = Path("../voice_test")
def say(text, speed): return k.create(text, voice="am_michael", speed=speed, lang="en-us")
def quiet(sr, s): return np.zeros(int(sr * s), dtype=np.float32)

# one list of (text, speed, pause after) per line; splitting a line lets each part have its own pace
TUNED = [
    [("A trading firm... published a puzzle.", 0.88, 0)],
    [("With... no rules?", 0.82, 0)],
    [("For fun!", 0.8, 0)],
    [("Let's take", 0.95, 0), ("a closer look.", 0.84, 0)],
    [("Good-bye...", 0.8, 0.25), ("leaderboard!", 0.92, 0)],
]
current, tuned = [], []
for n in (0, 1, 2, 5, 64):
    a, sr = sf.read(f"lines/am_michael/{n:02d}.wav", dtype="float32")
    current += [a, quiet(sr, 0.8)]
for line in TUNED:
    for text, speed, pause in line:
        a, sr = say(text, speed)
        tuned += [a, quiet(sr, pause)]
    tuned.append(quiet(sr, 0.8))
sf.write(OUT / "A_current.wav", np.concatenate(current), sr)
sf.write(OUT / "B_kokoro_tuned.wav", np.concatenate(tuned), sr)
a, sr = say("Some puzzles come with rules. Others give you a picture and a few strange words, and leave the rest to you.", 0.92)
sf.write(OUT / "michael_reference.wav", a, sr)
