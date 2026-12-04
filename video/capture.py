#!/usr/bin/env python3
"""Capture a LIVE QNX Lifeline Lab dashboard session as a frame sequence
for the demo video.

What it does (all real, no mock):
  * starts `python3 main.py dashboard --port 8766` (boots the real QEMU
    image, parses the real serial stream),
  * waits until the live state is UP + BEATING,
  * captures the rendered page every ~0.5 s by saving the live HTML
    (curl /) and screenshotting the saved file via Playwright file://
    — the same method the verified dashboard test uses, because the
    sandboxed Chromium has no loopback network,
  * presses KILL SERVER via POST /api/kill mid-capture, keeps capturing
    through the red DEAD state, the watchdog restart and the recovery,
  * records the per-frame API state so the video narration can quote
    the REAL reconnect ms of THIS session (not the champion).

Output: video/frames/frame-NNNN.png + video/capture-log.json
( per-frame {t, file, server, client, beats, reconnect_ms, ...} ).
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAMES = os.path.join(ENTRY, "video", "frames")
PORT = 8766
BASE = "http://127.0.0.1:%d" % PORT
CHROMIUM = "/opt/hatch/bin/hatch-chromium-sandbox"
VENV_PY = "/home/hatch/workspace/emmi/agents/self-improve/venv/bin/python"


def http(path, method="GET", timeout=10):
    req = urllib.request.Request(BASE + path, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def state():
    return json.loads(http("/api/state"))


def main():
    os.makedirs(FRAMES, exist_ok=True)
    log_path = os.path.join(ENTRY, "video", "capture-dashboard.log")
    logf = open(log_path, "w")
    dash = subprocess.Popen(
        [sys.executable, "main.py", "dashboard", "--port", str(PORT)],
        cwd=ENTRY, stdout=logf, stderr=subprocess.STDOUT)
    print("[capture] dashboard pid=%d, waiting for live state..." % dash.pid,
          flush=True)
    deadline = time.time() + 180
    live = False
    while time.time() < deadline:
        try:
            s = state()
            if s.get("phase") == "live" and s["server"]["state"] == "UP" \
                    and s["client"]["state"] == "ALIVE":
                live = True
                break
        except Exception:
            pass
        time.sleep(2)
    if not live:
        print("[capture] FAIL: dashboard never went live", flush=True)
        dash.terminate()
        return 1
    print("[capture] LIVE. server pid=%s client beats=%s"
          % (s["server"]["pid"], s["client"]["beats"]), flush=True)

    from playwright.sync_api import sync_playwright
    frames = []
    t0 = time.time()

    def snap(tag):
        """Save the live-rendered page and screenshot it. Returns state."""
        html = http("/").decode()
        html_path = os.path.join(FRAMES, "frame.html")
        with open(html_path, "w") as f:
            f.write(html)
        n = len(frames)
        png = os.path.join(FRAMES, "frame-%04d.png" % n)
        page.goto("file://" + html_path)
        page.wait_for_timeout(120)
        page.screenshot(path=png)
        st = state()
        rec = {"t": round(time.time() - t0, 2), "file": png, "tag": tag,
               "server": st["server"]["state"],
               "client": st["client"]["state"],
               "client_beats": st["client"]["beats"],
               "reconnect_ms": (st["last_kill"] or {}).get("reconnect_ms"),
               "detection_ms": (st["last_kill"] or {}).get("detection_ms"),
               "lost": (st["last_kill"] or {}).get("lost")}
        frames.append(rec)
        return st

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        # Phase 1: beating, 12 s @ ~0.5 s
        end = time.time() + 12
        while time.time() < end:
            snap("beating")
            time.sleep(0.4)
        # Phase 2: KILL, then 25 s @ ~0.5 s (red -> restart -> recovered)
        print("[capture] POST /api/kill", flush=True)
        print("[capture] kill ->", http("/api/kill", method="POST"), flush=True)
        end = time.time() + 25
        while time.time() < end:
            snap("kill-recovery")
            time.sleep(0.4)
        # Phase 3: post-recovery beating, 10 s @ ~0.5 s
        end = time.time() + 10
        while time.time() < end:
            snap("recovered")
            time.sleep(0.4)
        browser.close()

    try:
        http("/api/shutdown", method="POST", timeout=5)
    except Exception:
        pass
    dash.wait(timeout=30)
    with open(os.path.join(ENTRY, "video", "capture-log.json"), "w") as f:
        json.dump({"frames": frames,
                   "reconnect_ms": next(
                       (fr["reconnect_ms"] for fr in frames
                        if fr["reconnect_ms"] is not None), None),
                   "detection_ms": next(
                       (fr["detection_ms"] for fr in frames
                        if fr["detection_ms"] is not None), None)},
                  f, indent=2)
    print("[capture] DONE: %d frames, reconnect=%s ms detection=%s ms"
          % (len(frames),
             next((fr["reconnect_ms"] for fr in frames
                   if fr["reconnect_ms"] is not None), None),
             next((fr["detection_ms"] for fr in frames
                   if fr["detection_ms"] is not None), None)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
