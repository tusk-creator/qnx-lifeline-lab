#!/usr/bin/env python3
"""Dashboard live test — QNX Lifeline Lab (Playwright, real QEMU).

Pass criteria (written BEFORE the first run — do not change after a
failed run):
  1. Dashboard serves HTTP 200 and /api/state answers.
  2. Within 150 s of boot: server ALIVE + client ALIVE — BEATING,
     both against the real QEMU guest.
  3. After KILL SERVER: server turns DEAD (red) while the client
     STAYS green — proven twice: live /api/state AND the rendered
     page saved at that moment (screenshot).
  4. Within 30 s of the kill: a live reconnect number appears and is
     <= 2000 ms, with lost == 0.
  5. After recovery: client beats keep coming (>= 5 more beats) and
     the server is ALIVE again.
  6. No mock anywhere: every number comes from the QEMU serial stream.

Screenshot method: the sandboxed Chromium in this VM has no network
(not even loopback), so Playwright cannot open http://127.0.0.1. The
dashboard therefore bakes the current live state into the HTML it
serves (see dashboard.render_page); the test saves that HTML at each
moment (curl /) and screenshots the saved file via file://. Same HTML
the browser shows live, same state, captured from the real session.

Run with the real-install venv python (has playwright):
  ~/workspace/emmi/agents/self-improve/venv/bin/python tests/dashboard_test.py [--port 8765]

Outputs: tests/dashboard-before-kill.{html,png},
tests/dashboard-kill-red.{html,png}, tests/dashboard-recovered.{html,png},
tests/dashboard-test.log.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(ENTRY, "tests")
CHROMIUM = "/opt/hatch/bin/hatch-chromium-sandbox"

LOG_LINES = []


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    LOG_LINES.append(line)


def api(port, path="/api/state", method="GET"):
    req = urllib.request.Request(
        "http://127.0.0.1:%d%s" % (port, path),
        data=b"" if method == "POST" else None, method=method)
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode()


def state(port):
    return json.loads(api(port))


def wait_for(fn, timeout, desc, poll=0.5):
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        try:
            last = fn()
        except Exception as e:  # noqa: BLE001 - keep polling
            last = "error: %s" % e
        if last:
            return last
        time.sleep(poll)
    raise AssertionError("TIMEOUT waiting for: %s (last=%r)"
                         % (desc, last))


def save_page(port, name):
    """Save the live-rendered dashboard page at this moment."""
    html = api(port, "/")
    path = os.path.join(TESTS, name + ".html")
    with open(path, "w") as f:
        f.write(html)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    port = args.port
    passed = []
    failed = []

    def check(name, ok, detail=""):
        (passed if ok else failed).append(name)
        log("%s %s %s" % ("PASS" if ok else "FAIL", name, detail))

    dash = subprocess.Popen(
        [sys.executable, "-u", "main.py", "dashboard",
         "--port", str(port)],
        cwd=ENTRY, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True)
    try:
        from playwright.sync_api import sync_playwright

        wait_for(lambda: state(port) is not None, 30,
                 "dashboard HTTP up")
        log("dashboard HTTP up on port %d" % port)
        check("dashboard serves /api/state", True)

        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=CHROMIUM)
            page = browser.new_page(viewport={"width": 1280, "height": 900})

            def screenshot_saved(name):
                html_path = save_page(port, name)
                page.goto("file://" + html_path)
                page.wait_for_timeout(400)
                png = os.path.join(TESTS, name + ".png")
                page.screenshot(path=png)
                log("screenshot: %s (+ %s)" % (os.path.basename(png),
                                               os.path.basename(html_path)))
                return html_path

            log("waiting for boot (up to 150 s)...")
            wait_for(
                lambda: state(port)["server"]["state"] == "UP",
                150, "server ALIVE")
            wait_for(
                lambda: state(port)["client"]["state"] == "ALIVE",
                30, "client ALIVE")
            st = state(port)
            check("server ALIVE + client BEATING (live QEMU)",
                  st["server"]["state"] == "UP"
                  and st["client"]["state"] == "ALIVE",
                  "server pid=%s client beats=%s resmgr=%s"
                  % (st["server"]["pid"], st["client"]["beats"],
                     st["resmgr"]))
            html_before = screenshot_saved("dashboard-before-kill")
            with open(html_before) as f:
                before_html = f.read()
            check("before-kill page shows ALIVE panels",
                  ">ALIVE<" in before_html
                  and "ALIVE — BEATING" in before_html)

            beats_before = st["client"]["beats"]
            api(port, "/api/kill", method="POST")
            log("POST /api/kill")

            # Server state flips to DOWN synchronously in kill_server(),
            # so the page saved right now shows the kill moment.
            st = state(port)
            check("server DOWN right after kill (live state)",
                  st["server"]["state"] == "DOWN",
                  "kill #%d" % st["kill_count"])
            html_kill = screenshot_saved("dashboard-kill-red")
            with open(html_kill) as f:
                kill_html = f.read()
            check("kill-red page: server panel RED (DEAD)",
                  'class="panel down"' in kill_html
                  and ">DEAD<" in kill_html)
            check("kill-red page: client panel STAYS GREEN",
                  'class="panel up" id="client-panel"' in kill_html
                  and (("ALIVE — RECONNECTING" in kill_html)
                       or ("ALIVE — BEATING" in kill_html)),
                  "client still ALIVE while server is DEAD")
            check("kill-red page: reconnect shows in-progress, not a "
                  "stale number",
                  "in progress" in kill_html)

            def reconnected():
                s = state(port)
                lk = s["last_kill"]
                return lk if lk and lk.get("reconnect_ms") is not None \
                    else None
            lk = wait_for(reconnected, 30, "live reconnect number")
            check("live reconnect <= 2000 ms",
                  lk["reconnect_ms"] <= 2000,
                  "kill #%d reconnect=%d ms detection=%s ms"
                  % (lk["kill_no"], lk["reconnect_ms"],
                     lk.get("detection_ms")))
            check("0 beats lost on live kill", lk.get("lost") == 0,
                  "lost=%s delayed=%s" % (lk.get("lost"), lk.get("delayed")))

            wait_for(
                lambda: state(port)["client"]["beats"] >= beats_before + 5,
                30, ">= 5 beats after recovery")
            st = state(port)
            check("server ALIVE again after recovery",
                  st["server"]["state"] == "UP",
                  "pid=%s" % st["server"]["pid"])
            check("client beats keep coming after recovery",
                  st["client"]["beats"] >= beats_before + 5,
                  "beats=%d (was %d)" % (st["client"]["beats"],
                                          beats_before))
            html_rec = screenshot_saved("dashboard-recovered")
            with open(html_rec) as f:
                rec_html = f.read()
            check("recovered page shows live reconnect ms",
                  (">%d<" % lk["reconnect_ms"]) in rec_html
                  and "Kill #1 (this session)" in rec_html)
            browser.close()
    finally:
        try:
            api(port, "/api/shutdown", method="POST")
        except Exception:
            pass
        try:
            dash.wait(timeout=30)
        except subprocess.TimeoutExpired:
            dash.kill()
        log("dashboard process exit code: %s" % dash.poll())

    with open(os.path.join(TESTS, "dashboard-test.log"), "w") as f:
        f.write("\n".join(LOG_LINES) + "\n")
        f.write("RESULT: %d passed, %d failed: %s\n"
                % (len(passed), len(failed), failed))
    if failed:
        print("RESULT: FAIL (%d failed: %s)" % (len(failed), failed))
        return 1
    print("RESULT: ALL %d CHECKS PASSED" % len(passed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
