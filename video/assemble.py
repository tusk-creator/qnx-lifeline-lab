#!/usr/bin/env python3
"""Assemble demo-video.mp4 from live-captured dashboard frames, real boot
log frames, and title/problem/numbers/closing cards + English voiceover.

Segment timing is fitted to the voiceover (133.485 s, measured with
ffprobe). Frame holds: the two red DEAD frames are held ~2.9 s each so
the kill is readable (they are real frames from the live session, only
held longer — the capture itself caught ~1.4 s of red state because the
watchdog restarts fast). All other dashboard frames play ~0.6-1.0 s.
"""
import os
import subprocess

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(ENTRY, "video")
CARDS = os.path.join(VIDEO, "cards")
FRAMES = os.path.join(VIDEO, "frames")

# (image path, hold seconds) — sums to ~134 s, cut to audio length.
SEG = []
SEG.append((os.path.join(CARDS, "card-title.png"), 9.5))
SEG.append((os.path.join(CARDS, "card-problem.png"), 19.0))
for i in range(8):  # boot log scroll, real lines from boot-final.log
    SEG.append((os.path.join(CARDS, "boot-%02d.png" % i), 3.05))
for i in range(0, 17):  # beating, both green
    SEG.append((os.path.join(FRAMES, "frame-%04d.png" % i), 0.71))
for i in (17, 18):  # server DEAD (red) — held so the kill reads on screen
    SEG.append((os.path.join(FRAMES, "frame-%04d.png" % i), 2.85))
for i in range(19, 41):  # recovery: reconnect 1127 ms appears, beats climb
    SEG.append((os.path.join(FRAMES, "frame-%04d.png" % i), 0.95))
SEG.append((os.path.join(CARDS, "card-numbers.png"), 21.0))
for i in range(41, 65):  # recovered, beating after recovery
    SEG.append((os.path.join(FRAMES, "frame-%04d.png" % i), 0.55))
SEG.append((os.path.join(CARDS, "card-closing.png"), 10.0))

total = sum(d for _, d in SEG)
print("planned video length: %.1f s (voiceover 133.5 s)" % total)

concat = os.path.join(VIDEO, "concat.txt")
with open(concat, "w") as f:
    for path, dur in SEG:
        f.write("file '%s'\nduration %.3f\n" % (path, dur))
    # concat demuxer needs the last file repeated without duration
    f.write("file '%s'\n" % SEG[-1][0])

out = os.path.join(ENTRY, "demo-video.mp4")
cmd = [
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", concat,
    "-i", os.path.join(VIDEO, "voiceover-en.mp3"),
    "-vf", ("scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#0b0e14,"
            "format=yuv420p"),
    "-r", "30",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
    "-c:a", "aac", "-b:a", "128k",
    "-movflags", "+faststart",
    "-shortest",
    out,
]
print(" ".join(cmd))
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout[-2000:])
print(r.stderr[-3000:])
print("exit", r.returncode)
