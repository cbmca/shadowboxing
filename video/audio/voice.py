"""Narrate script.md in expressive Chatterbox over a music bed (run from video/: audio/cb_venv/bin/python audio/voice.py).
Writes ../shadowboxing_v2_voiced.mp4."""
import difflib, hashlib, math, re, subprocess, sys
from pathlib import Path
import librosa, torch
import soundfile as sf
from chatterbox.tts import ChatterboxTTS
from transformers import pipeline

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent
VOICE, GAP, MAX_SLOW = "chatterbox_expressive", 0.25, 1.25
PAUSE = {"Jane Street is a quantitative trading firm.": 0.8}  # extra breath before a line, in seconds
SAY = {"Four: Shut the Box, 2025.": "Four. Shut the Box, 2025."}  # spoken form, where the written one was misread
CLIPS = ["hook_box", "intro", "clues", "wall", "page1", "page2", "page3", "page4", "slide", "answer"]  # H, S0..S8
OVERLAP = 0.5  # transition length in assemble.py

def run(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True).stdout
def ffmpeg(*a):
    run("ffmpeg", "-y", "-loglevel", "error", *a)
def seconds(p):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)))

cues, section = [], None
for row in (VIDEO / "script.md").read_text().splitlines():
    if row.startswith("## "):
        m = re.match(r"## (H|S\d)\.", row)
        section = None if not m else 0 if m[1] == "H" else int(m[1][1]) + 1
    m = re.match(r"\| (?:(\d+):)?([\d.]+) \| (.+?) \|", row)
    if m and section is not None:
        cues.append((section, 60 * int(m[1] or 0) + float(m[2]), m[3].strip()))

tts = ChatterboxTTS.from_pretrained(device="mps")
asr = pipeline("automatic-speech-recognition", model="openai/whisper-base.en")
work = HERE / "lines" / VOICE
work.mkdir(parents=True, exist_ok=True)

def words(x):
    return re.sub(r"[^a-z0-9 ]", "", x.lower().replace("-", " ")).split()

def speak(text):
    """Best of up to 4 takes, judged by transcribing each one back. Cached by text."""
    path = work / (hashlib.sha1(text.encode()).hexdigest()[:12] + ".wav")
    heard = path.with_suffix(".txt")
    if not path.exists():
        best = None
        for seed in (7, 11, 23, 41):
            torch.manual_seed(seed)
            wav = tts.generate(text, audio_prompt_path=str(HERE / "michael_reference.wav"), exaggeration=0.75, cfg_weight=0.3).cpu().squeeze(0).numpy()
            said = asr(librosa.resample(wav, orig_sr=tts.sr, target_sr=16000), return_timestamps=True)["text"].strip()
            score = difflib.SequenceMatcher(None, words(text), words(said)).ratio()
            rank = (round(score, 2), -len(wav))
            if best is None or rank > best[0]:
                best = (rank, wav, said)
            if score >= 0.95 and len(wav) / tts.sr < 1.2 + 0.55 * len(words(text)):
                break
        wav, _ = librosa.effects.trim(best[1], top_db=40)
        sf.write(path, wav, tts.sr)
        heard.write_text(f"{best[0][0]}\t{best[2]}")
    score, said = heard.read_text().split("\t", 1)
    return path, float(score), said

lines, doubtful = [], []
for n, (section, want, text) in enumerate(cues):
    clip, score, said = speak(SAY.get(text, text))
    if score < 0.85:
        doubtful.append((n + 1, score, text, said))
    lines.append((section, want, text, clip, seconds(clip)))

# Stretch each stretch of animation between two cues until its line fits: slow it a little, then hold the last frame.
(VIDEO / "retimed").mkdir(exist_ok=True)
new_local = []
for i, name in enumerate(CLIPS):
    mine = [l for l in lines if l[0] == i]
    length = seconds(VIDEO / f"{name}.mp4")
    after = next((l[1] for l in lines if l[0] == i + 1), None)
    edges = [0.0] + [min(l[1], length) for l in mine] + [length]
    parts, at = [], 0.0
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        need = 0.0
        if k:  # this segment carries line k
            need = mine[k - 1][4] + GAP + (PAUSE.get(mine[k][2], 0) if k < len(mine) else 0)
            if k == len(mine):
                need += OVERLAP - after if after is not None else 0.25
            new_local.append(at)
        if b - a < 0.02:
            assert need <= 0.02, (name, k)
            continue
        want = max(b - a, need)
        slow = min(want / (b - a), MAX_SLOW)
        hold = max(0.0, want - (b - a) * slow)
        frames = math.ceil(((b - a) * slow + hold) * 30 - 1e-6)
        parts.append((a, b, slow, frames))
        at += frames / 30
    graph = [f"[0:v]split={len(parts)}" + "".join(f"[s{j}]" for j in range(len(parts)))]
    for j, (a, b, slow, frames) in enumerate(parts):
        graph.append(f"[s{j}]trim=start={a}:end={b},setpts=(PTS-STARTPTS)*{slow:.5f},fps=30,"
                     f"tpad=stop=-1:stop_mode=clone,trim=end_frame={frames},setpts=PTS-STARTPTS[p{j}]")
    graph.append("".join(f"[p{j}]" for j in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]")
    ffmpeg("-i", str(VIDEO / f"{name}.mp4"), "-filter_complex", ";".join(graph), "-map", "[v]",
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(VIDEO / "retimed" / f"{name}.mp4"))
    print(f"{name:9s} {length:5.1f}s -> {at:5.1f}s", flush=True)
run(sys.executable, str(VIDEO / "assemble.py"))

starts, t = [], 0.0
for name in CLIPS:
    starts.append(t)
    t += seconds(VIDEO / "retimed" / f"{name}.mp4") - OVERLAP
total = seconds(VIDEO / "shadowboxing_v2.mp4")

inputs, filters, end = [], [], 0.0
for n, ((section, _, text, clip, length), local) in enumerate(zip(lines, new_local)):
    want = starts[section] + local
    start = max(want, end + 0.1, 0.3)
    end = start + length
    print(f"{n:02d} at {start:6.1f} late {start - want:4.1f} len {length:4.1f}  {text[:60]}")
    inputs += ["-i", str(clip)]
    filters.append(f"[{n}:a]aresample=48000,adelay={round(start * 1000)}:all=1[a{n}]")
print(f"last line ends {end:.1f} of {total:.1f}")
for d in doubtful:
    print("CHECK line %d (%.2f): %r heard as %r" % d)
assert end < total, "narration runs past the end of the video"

filters.append("".join(f"[a{n}]" for n in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0,apad=whole_dur={total:.3f}")
narration = HERE / "narration.wav"
ffmpeg(*inputs, "-filter_complex", ";".join(filters), "-ac", "1", "-ar", "48000", str(narration))

# soft Am - F - C - G pad, synthesised here, so there is nothing to license
parts = []
for n, freqs in enumerate([(220, 261.63, 329.63), (174.61, 220, 261.63), (196, 261.63, 329.63), (196, 246.94, 293.66)]):
    tone = "+".join(f"sin(2*PI*{f}*t)+0.3*sin(4*PI*{f}*t)" for f in freqs)
    parts.append(f"aevalsrc='0.08*({tone})*min(1,t/1.2)*min(1,(4-t)/1.2)':s=48000:d=4[c{n}]")
loop = HERE / "loop.wav"
ffmpeg("-filter_complex", ";".join(parts) + ";[c0][c1][c2][c3]concat=n=4:v=0:a=1,lowpass=f=1200,aecho=0.8:0.7:120:0.3", str(loop))

mix = ("[1:a]aformat=channel_layouts=stereo,asplit=2[vo][key];"
       f"[2:a]aformat=channel_layouts=stereo,volume=0.6,atrim=0:{total:.3f},afade=t=in:d=0.8,afade=t=out:st={total - 2:.3f}:d=2[bed];"
       "[bed][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=500[duck];"
       "[vo][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
out = VIDEO / "shadowboxing_v2_voiced.mp4"
ffmpeg("-i", str(VIDEO / "shadowboxing_v2.mp4"), "-i", str(narration), "-stream_loop", "-1", "-i", str(loop),
       "-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", str(out))
loop.unlink()
print(out.name, f"{seconds(out):.1f}s")
