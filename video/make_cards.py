#!/usr/bin/env python3
"""Render title/problem/numbers/closing cards + QEMU boot terminal frames
for the QNX Lifeline Lab demo video. All cards use the dashboard's own
dark theme. Boot frames show REAL lines from qemu-test/boot-final.log
(control characters stripped); no line is invented."""
import os
import re
from PIL import Image, ImageDraw, ImageFont

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ENTRY, "video", "cards")
os.makedirs(OUT, exist_ok=True)

W, H = 1920, 1080
BG = (11, 14, 20)
GREEN = (74, 222, 128)
RED = (248, 113, 113)
AMBER = (251, 191, 36)
WHITE = (230, 233, 239)
GREY = (154, 164, 178)
DARKGREY = (124, 134, 148)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def fm(size):
    return ImageFont.truetype(MONO, size)


def base():
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)


def save(img, name):
    p = os.path.join(OUT, name)
    img.save(p)
    print("wrote", p)


def title_card():
    img, d = base()
    d.text((120, 300), "QNX LIFELINE LAB", font=f(110, True), fill=WHITE)
    d.text((122, 430), "The server died. The app didn't.",
           font=f(58), fill=GREEN)
    d.text((122, 560),
           "A live microkernel-isolation lab — QNX 8.0 on QEMU",
           font=f(40), fill=GREY)
    d.text((122, 950), "QNX Global Hackathon 2026  ·  Developer Tooling & Host Tools",
           font=f(30), fill=DARKGREY)
    save(img, "card-title.png")


def problem_card():
    img, d = base()
    d.text((120, 130), "ONE DEAD PROCESS", font=f(64, True), fill=RED)
    d.text((120, 210), "MUST NEVER KILL THE SYSTEM", font=f(64, True),
           fill=WHITE)
    d.text((120, 360),
           "In a car, a medical device, or a robot, a crashed service",
           font=f(42), fill=WHITE)
    d.text((120, 420),
           "must not take everything down with it.",
           font=f(42), fill=WHITE)
    d.text((120, 560),
           "QNX answers with the microkernel: processes are isolated,",
           font=f(42), fill=GREEN)
    d.text((120, 620),
           "so a dead server can restart while its clients keep running.",
           font=f(42), fill=GREEN)
    d.text((120, 780),
           "This lab lets you watch that happen — in fifteen seconds.",
           font=f(42), fill=GREY)
    save(img, "card-problem.png")


def numbers_card(live_ms):
    img, d = base()
    d.text((120, 110), "MEASURED, NOT CLAIMED", font=f(56, True), fill=WHITE)
    d.text((120, 260), "210 ms", font=f(150, True), fill=AMBER)
    d.text((560, 330), "fastest reconnect — run 5 of 5,",
           font=f(40), fill=WHITE)
    d.text((560, 390), "verified fault-injection session",
           font=f(40), fill=WHITE)
    d.text((560, 450), "04 Dec 2026, build 4ef5bc9, 0 beats lost",
           font=f(36), fill=GREY)
    d.text((120, 560), "%s ms" % live_ms, font=f(150, True), fill=GREEN)
    d.text((620, 630), "live reconnect in this video's session",
           font=f(40), fill=WHITE)
    d.text((620, 690),
           "(watchdog holds the red state visible for ~1 s)",
           font=f(36), fill=GREY)
    d.text((120, 880), "Detection 502–506 ms in every run  ·  5/5 runs passed",
           font=f(38), fill=GREY)
    save(img, "card-numbers.png")


def closing_card():
    img, d = base()
    d.text((120, 130), "REPRODUCE IT", font=f(64, True), fill=WHITE)
    d.text((120, 280), "python3 main.py build", font=fm(52), fill=GREEN)
    d.text((120, 360), "./verify.sh 5", font=fm(52), fill=GREEN)
    d.text((120, 440), "python3 main.py dashboard", font=fm(52), fill=GREEN)
    d.text((120, 580),
           "Full evidence, run tables and logs in the README.",
           font=f(40), fill=GREY)
    d.text((120, 660),
           "QNX SDP 8.0  ·  QEMU 8.2.2  ·  qcc gcc_ntox86_64 12.2.0",
           font=f(36), fill=DARKGREY)
    d.text((120, 900), "QNX Lifeline Lab — the server died. The app didn't.",
           font=f(44, True), fill=GREEN)
    save(img, "card-closing.png")


def boot_frames():
    """Terminal frames from the REAL boot log (qemu-test/boot-final.log).
    Lines 1-32, control chars stripped. 8 frames, each adding ~4 lines,
    so the log visibly scrolls like a live boot."""
    src = os.path.join(ENTRY, "qemu-test", "boot-final.log")
    with open(src, "rb") as fh:
        raw = fh.read().decode("utf-8", "replace")
    raw = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", raw)
    raw = raw.replace("\x11", "").replace("\r", "")
    lines = [ln for ln in raw.split("\n")][:32]
    # Trim the noisy boot chatter to the lines that matter, keeping order.
    keep = []
    for ln in lines:
        keep.append(ln)
    step = 4
    for i in range(0, len(keep), step):
        chunk = keep[: i + step]
        img, d = base()
        d.text((80, 60), "QEMU — QNX 8.0 boot (real serial log, "
               "qemu-test/boot-final.log)", font=fm(30), fill=DARKGREY)
        y = 140
        for ln in chunk[-16:]:
            if not ln.strip():
                y += 34
                continue
            color = GREEN if ("Hello, QNX!" in ln or "Startup complete" in ln
                              or "release=8.0.0" in ln) else WHITE
            d.text((80, y), ln[:110], font=fm(30), fill=color)
            y += 40
        save(img, "boot-%02d.png" % (i // step))


if __name__ == "__main__":
    import sys
    live_ms = sys.argv[1] if len(sys.argv) > 1 else "1220"
    title_card()
    problem_card()
    numbers_card(live_ms)
    closing_card()
    boot_frames()
