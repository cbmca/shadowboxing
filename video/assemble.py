"""shadowboxing_v2.mp4: join the section clips with short transitions (run: ../.venv/bin/python assemble.py)."""
import os, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = 0.5
SRC = "retimed/" if os.path.isdir("retimed") else ""  # retimed clips are made by audio/voice.py
# (clip, transition into it). A slide says "next sheet"; a fade is used everywhere else.
CLIPS = [("hook_box", None), ("intro", "fade"), ("clues", "fade"), ("wall", "fade"), ("page1", "fade"), ("page2", "slideleft"),
         ("page3", "slideleft"), ("page4", "slideleft"), ("slide", "fade"), ("answer", "fade")]
def seconds(clip):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC + clip + ".mp4"]))
inputs, chain, last, total = [], [], "0:v", seconds(CLIPS[0][0])
for i, (clip, how) in enumerate(CLIPS):
    inputs += ["-i", SRC + clip + ".mp4"]
    if i:
        chain.append(f"[{last}][{i}:v]xfade=transition={how}:duration={D}:offset={total - D:.3f}[v{i}]")
        last, total = f"v{i}", total + seconds(clip) - D
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]",
                "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "shadowboxing_v2.mp4"], check=True)
print(f"shadowboxing_v2.mp4: {int(total // 60)}:{total % 60:04.1f}")
