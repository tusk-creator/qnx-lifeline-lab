#!/usr/bin/env python3
"""QNX Lifeline Lab — live dashboard (host, Python stdlib only).

Serves a one-page dashboard that shows, live against a real QEMU guest:

  * SERVER panel — green while the resource-manager server is up,
    RED the moment it is killed.
  * CLIENT panel — stays green and keeps beating through the kill
    (the client survives: that is the whole point of the lab).
  * LAST RECONNECT — big number, from the live kill/recovery loop.
  * DIAGNOSIS — after each kill, the recovery is classified against
    the measured envelope from the verified sessions (healthy / slow
    / unhealthy), so the dashboard interprets the numbers instead of
    only reporting them.
  * CHAMPION — the verified champion run (run 5, 210 ms, build 4ef5bc9,
    session 04 Dec 2026 10:49 WIB, 5/5 runs passed). The champion number
    is a recorded result, never a live claim; the live number next to
    it is measured in this session.

One click on KILL SERVER kills the server inside the guest; a watchdog
in the host restarts it ~1 s after the client reports the death (the
same host action the verified fault-injection runs did by hand), and
the client reconnects by itself. Everything the page shows is parsed
from the real QEMU serial stream — there is no mock data path.

Usage:
  python3 main.py dashboard [--port 8765] [--rebuild]

  --rebuild rebuilds the QEMU image first (mkqnximage). Default: boot
  the image that is already in ~/qnxvm/output (the one the verified
  5/5 session used).

Endpoints:
  GET  /            dashboard page (inline CSS/JS, no external assets).
                    The CURRENT live state is baked into the HTML
                    server-side (see render_page), so a saved copy of
                    the page still shows the true state at capture
                    time. The JS then keeps a live browser fresh by
                    polling /api/state every 500 ms.
  GET  /api/state   JSON state, polled by the page every 500 ms
  POST /api/kill    kill the server inside the guest
  POST /api/restart restart the server inside the guest
  POST /api/shutdown stop QEMU and the dashboard server

Screenshots: the sandboxed Chromium in this VM has no network (not
even loopback), so Playwright cannot open http://127.0.0.1 directly.
The test therefore saves the live-rendered page (curl /) at each
moment and screenshots the saved file via file:// — same HTML the
browser shows live, same state, captured from the real QEMU session.
"""

import json
import os
import re
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import lifeline_lab
from lifeline_lab import (ENTRY, QNXVM, RE_BEAT, RE_CLIENT_READY,
                          RE_DEAD, RE_RECONNECTED, RE_SERVER_READY)

# Verified champion (tests/run-table.md, session 04 Dec 2026 10:49 WIB,
# build id 4ef5bc9 — all 5 runs passed). Shown as a recorded result,
# clearly labelled; the live number next to it is measured here.
CHAMPION = {
    "run": 5,
    "reconnect_ms": 210,
    "build": "4ef5bc9",
    "session": "04 Dec 2026 10:49 WIB",
    "passed": "5/5 runs",
    "detection_ms": "502-506",
    "reconnect_range_ms": "210-318",
}

RE_RESMLINE = re.compile(r"beats=(\d+).*?uptime=(\d+)s.*?pid=(\d+)")
RE_SERVER_BEAT = re.compile(r"SERVER BEAT.*?total=(\d+)")

RESMGR_POLL_S = 10
WATCHDOG_RESTART_DELAY_S = 1.0


def _now():
    return datetime.now().strftime("%H:%M:%S")


class DashboardState:
    """Live state, fed by the serial-line monitor thread."""

    def __init__(self):
        self.lock = threading.Lock()
        self.phase = "booting"          # booting | live
        self.server_state = "BOOTING"   # BOOTING | UP | DOWN | RESTARTING
        self.server_pid = None
        self.server_beats = 0
        self.client_state = "BOOTING"   # BOOTING | ALIVE | RECONNECTING
        self.client_beats = 0
        self.last_seq = 0
        self.last_rtt_ms = None
        self.last_beat_at = None        # host monotonic seconds
        self.resmgr = None              # last "beats=.. uptime=..s pid=.."
        self.last_kill = None           # dict or None
        self.diagnosis = None           # verdict after each recovery
        self.kill_count = 0
        self.reconnect_history = []     # live reconnect ms values
        self.rtt_history = []           # last 40 client rtt values
        self.events = []                # newest last, keep 30
        # Internals for the monitor (not exported verbatim).
        self._last_beat_tms = None
        self._dead_tms = None
        self._kill_pending = False

    def event(self, text):
        with self.lock:
            self.events.append("%s  %s" % (_now(), text))
            self.events = self.events[-30:]

    def snapshot(self):
        with self.lock:
            last_beat_age = (round(time.monotonic() - self.last_beat_at, 1)
                             if self.last_beat_at else None)
            return {
                "phase": self.phase,
                "server": {"state": self.server_state,
                           "pid": self.server_pid,
                           "beats": self.server_beats},
                "client": {"state": self.client_state,
                           "beats": self.client_beats,
                           "last_seq": self.last_seq,
                           "last_rtt_ms": self.last_rtt_ms,
                           "last_beat_age_s": last_beat_age},
                "resmgr": self.resmgr,
                "last_kill": self.last_kill,
                "diagnosis": self.diagnosis,
                "kill_count": self.kill_count,
                "reconnect_history": list(self.reconnect_history),
                "rtt_history": list(self.rtt_history[-40:]),
                "events": list(self.events[-12:]),
                "champion": CHAMPION,
            }


class Dashboard:
    def __init__(self, port=8765):
        self.port = port
        self.state = DashboardState()
        self.sess = None
        self.httpd = None
        self._stop = threading.Event()
        self._monitor_idx = 0
        self._send_lock = threading.Lock()
        self._resmgr_thread = None

    # ------------------------------------------------------------ QEMU
    def start_qemu(self, raw_log):
        self.sess = lifeline_lab.QemuSession(raw_log)
        self.sess.start()
        threading.Thread(target=self._monitor, daemon=True).start()
        self._resmgr_thread = threading.Thread(target=self._resmgr_loop,
                                               daemon=True)
        self._resmgr_thread.start()

    def _send(self, cmd):
        with self._send_lock:
            self.sess.send(cmd)

    def _monitor(self):
        """Consume new serial lines and update state (tolerant regexes,
        same ones the verified fault-injection runs use)."""
        while not self._stop.is_set():
            with self.sess.lock:
                lines = list(self.sess.lines)
            while self._monitor_idx < len(lines):
                _, text = lines[self._monitor_idx]
                self._monitor_idx += 1
                self._handle_line(text)
            time.sleep(0.1)

    def _handle_line(self, text):
        st = self.state
        m = RE_SERVER_READY.search(text)
        if m:
            with st.lock:
                was_restart = st._kill_pending
                st.server_state = "UP"
                st.server_pid = int(m.group(1))
                st.phase = "live"
                if st._kill_pending:
                    st._kill_pending = False
                    # Drop the pre-kill /dev/lifeline readout: it names
                    # the dead server's pid. A fresh read is requested
                    # below instead of showing stale data.
                    st.resmgr = None
            st.event("Server READY again (pid=%s)" % m.group(1))
            if was_restart:
                threading.Thread(target=self._resmgr_refresh_after_restart,
                                 daemon=True).start()
            return
        if RE_CLIENT_READY.search(text):
            with st.lock:
                st.client_state = "ALIVE"
                st.phase = "live"
            st.event("Client READY")
            return
        m = RE_SERVER_BEAT.search(text)
        if m:
            with st.lock:
                st.server_beats = int(m.group(1))
            return
        m = RE_BEAT.search(text)
        if m:
            with st.lock:
                st.client_beats += 1
                st.last_seq = int(m.group(1))
                st.last_rtt_ms = int(m.group(2))
                st.last_beat_at = time.monotonic()
                st.rtt_history.append(int(m.group(2)))
                st.rtt_history = st.rtt_history[-40:]
                if m.group(3):
                    st._last_beat_tms = int(m.group(3))
                if st.client_state in ("RECONNECTING",):
                    st.client_state = "ALIVE"
            return
        m = RE_DEAD.search(text)
        if m:
            with st.lock:
                st.client_state = "RECONNECTING"
                st._dead_tms = (int(m.group(2)) if m.group(2) else None)
                if st._dead_tms is not None and st._last_beat_tms is not None:
                    detection = st._dead_tms - st._last_beat_tms
                    timing = "guest"
                else:
                    detection = None
                    timing = "?"
                if st.last_kill is not None:
                    st.last_kill["detection_ms"] = detection
                    st.last_kill["detection_timing"] = timing
            st.event("Client detected server death (last_seq=%s)"
                     % m.group(1))
            return
        m = RE_RECONNECTED.search(text)
        if m:
            with st.lock:
                st.client_state = "ALIVE"
                rec = int(m.group(2))
                st.reconnect_history.append(rec)
                if st.last_kill is not None:
                    st.last_kill["reconnect_ms"] = rec
                    st.last_kill["delayed"] = int(m.group(3))
                    st.last_kill["lost"] = int(m.group(4))
                # Diagnosis: classify the recovery against the measured
                # envelope from the verified sessions (tests/run-table.md
                # + dashboard-test.log) — detection 502-545 ms, live
                # reconnect 1128-1872 ms incl. the ~1 s watchdog hold
                # (usual live range ~1.1-1.3 s; 1872 ms seen once under
                # host load), champion 210-318 ms hand-driven.
                # Thresholds come from recorded runs, not from a guess.
                lost = int(m.group(4))
                det = (st.last_kill or {}).get("detection_ms")
                if lost > 0:
                    st.diagnosis = ("UNHEALTHY — %d beat(s) lost during "
                                    "recovery; investigate the client "
                                    "re-send path." % lost)
                elif det is not None and det > 1000:
                    st.diagnosis = ("SLOW DETECTION — %d ms to notice the "
                                    "death (expected ~500 ms); the guest "
                                    "was likely starved under TCG load."
                                    % det)
                elif rec > 2000:
                    st.diagnosis = ("SLOW RECOVERY — %d ms exceeds the "
                                    "2000 ms criterion; investigate before "
                                    "trusting this run." % rec)
                elif 1000 <= rec <= 1400:
                    st.diagnosis = ("HEALTHY — inside the usual live "
                                    "envelope (detection ~500 ms, reconnect "
                                    "~1.1–1.3 s incl. the ~1 s watchdog "
                                    "hold, 0 beats lost).")
                elif rec <= 2000:
                    st.diagnosis = ("RECOVERED, SLOWER THAN USUAL — %d ms, "
                                    "above the usual live envelope "
                                    "(~1.1–1.3 s) but inside the 2000 ms "
                                    "criterion; likely host load under TCG."
                                    % rec)
                else:
                    st.diagnosis = ("RECOVERED — %d ms, outside the usual "
                                    "live envelope; check the watchdog hold "
                                    "and host load." % rec)
            st.event("Client reconnected in %d ms (delayed=%s lost=%s)"
                     % (rec, m.group(3), m.group(4)))
            return
        m = RE_RESMLINE.search(text)
        if m:
            with st.lock:
                st.resmgr = ("beats=%s uptime=%ss pid=%s"
                             % (m.group(1), m.group(2), m.group(3)))
            return

    def _resmgr_loop(self):
        """Poll /dev/lifeline every 10 s while the server is up — proof
        the resource manager answers, not just the heartbeat channel."""
        while not self._stop.is_set():
            time.sleep(RESMGR_POLL_S)
            with self.state.lock:
                up = self.state.server_state == "UP"
            if up and self.sess and self.sess.proc.poll() is None:
                self._send("cat /dev/lifeline")

    def _resmgr_refresh_after_restart(self):
        """After a restart, ask the NEW server for its readout right
        away instead of waiting for the next 10 s poll."""
        time.sleep(2)
        with self.state.lock:
            up = self.state.server_state == "UP"
        if up and self.sess and self.sess.proc.poll() is None:
            self._send("cat /dev/lifeline")

    # ------------------------------------------------------------ actions
    def kill_server(self):
        with self.state.lock:
            pid = self.state.server_pid
            up = self.state.server_state == "UP"
        if not up or not pid:
            return False, "server is not up"
        with self.state.lock:
            self.state.kill_count += 1
            self.state.server_state = "DOWN"
            self.state._kill_pending = True
            self.state.last_kill = {
                "kill_no": self.state.kill_count,
                "detection_ms": None,
                "restart_ms": None,
                "reconnect_ms": None,
                "delayed": None,
                "lost": None,
                "beats_after": None,
            }
        self.state.event("KILL SERVER (pid=%s) — kill #%d"
                         % (pid, self.state.kill_count))
        self._send("kill %s" % pid)
        threading.Thread(target=self._watchdog, daemon=True).start()
        return True, "killed pid %s" % pid

    def _watchdog(self):
        """Restart the server ~1 s after the client reports the death —
        the same host action the verified fault-injection runs did by
        hand. The client reconnects by itself; the host only restarts
        the dead server (like a watchdog would)."""
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            with self.state.lock:
                detected = self.state.client_state == "RECONNECTING"
            if detected:
                break
            time.sleep(0.1)
        time.sleep(WATCHDOG_RESTART_DELAY_S)
        with self.state.lock:
            down = self.state.server_state == "DOWN"
        if down:
            self.state.event("Watchdog: restarting server")
            with self.state.lock:
                self.state.server_state = "RESTARTING"
            self._send("lifeline_server &")

    def restart_server(self):
        with self.state.lock:
            down = self.state.server_state in ("DOWN", "RESTARTING")
        if not down:
            return False, "server is up already"
        self.state.event("Manual restart requested")
        with self.state.lock:
            self.state.server_state = "RESTARTING"
        self._send("lifeline_server &")
        return True, "restart sent"

    def stop(self):
        self._stop.set()
        if self.sess:
            self.sess.stop()
        if self.httpd:
            threading.Thread(target=self.httpd.shutdown, daemon=True).start()


# ---------------------------------------------------------------- HTTP
PAGE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>QNX Lifeline Lab — Live</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #0b0e14; color: #e6e9ef;
         font-family: "Segoe UI", system-ui, -apple-system, sans-serif; }
  .wrap { max-width: 1080px; margin: 0 auto; padding: 28px 20px 40px; }
  h1 { font-size: 34px; margin: 0 0 4px; letter-spacing: .5px; }
  h1 span { color: #4ade80; }
  .tagline { font-size: 20px; color: #9aa4b2; margin: 0 0 4px; }
  .tagline b { color: #e6e9ef; }
  .sub { color: #7c8694; font-size: 13px; margin-bottom: 22px; }
  .panels { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .panel { border-radius: 14px; padding: 20px 22px; border: 2px solid #2a3340;
           background: #12161f; min-height: 150px; }
  .panel .label { font-size: 13px; letter-spacing: 2px; color: #9aa4b2;
                  text-transform: uppercase; }
  .panel .state { font-size: 44px; font-weight: 800; line-height: 1.15; }
  .panel .meta { font-size: 15px; color: #c3cad4; margin-top: 6px;
                 line-height: 1.5; }
  .panel.up { border-color: #22c55e; }
  .panel.up .state { color: #4ade80; }
  .panel.down { border-color: #ef4444; background: #1f1113; }
  .panel.down .state { color: #f87171; }
  .panel.booting { border-color: #f59e0b; }
  .panel.booting .state { color: #fbbf24; }
  .bigrow { display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
            margin-top: 16px; }
  .card { border-radius: 14px; padding: 20px 22px; border: 2px solid #2a3340;
          background: #12161f; }
  .card .label { font-size: 13px; letter-spacing: 2px; color: #9aa4b2;
                 text-transform: uppercase; }
  .bignum { font-size: 72px; font-weight: 800; line-height: 1.05;
            color: #4ade80; }
  .bignum small { font-size: 26px; color: #9aa4b2; font-weight: 600; }
  .bignum.none { color: #5b6572; }
  .card .meta { font-size: 14px; color: #c3cad4; margin-top: 6px;
                line-height: 1.55; }
  .card .meta.diag { color: #fbbf24; }
  .card.champion { border-color: #f59e0b; }
  .card.champion .bignum { color: #fbbf24; }
  .controls { margin-top: 16px; display: flex; gap: 12px; }
  button { font-size: 18px; font-weight: 700; padding: 14px 26px;
           border-radius: 10px; border: none; cursor: pointer; }
  #kill-btn { background: #dc2626; color: #fff; }
  #kill-btn:disabled { background: #3a2024; color: #8a6a6e;
                       cursor: not-allowed; }
  #restart-btn { background: #1d4ed8; color: #fff; }
  #restart-btn:disabled { background: #1c2733; color: #667085;
                          cursor: not-allowed; }
  .bars { display: flex; align-items: flex-end; gap: 2px; height: 56px;
          margin-top: 10px; }
  .bars div { flex: 1; background: #22c55e; min-height: 2px;
              border-radius: 2px 2px 0 0; }
  .bars div.slow { background: #f59e0b; }
  .timeline { margin-top: 16px; }
  .timeline ul { list-style: none; margin: 8px 0 0; padding: 0;
                 font-family: ui-monospace, "Cascadia Code", Consolas, monospace;
                 font-size: 13.5px; line-height: 1.75; color: #c3cad4; }
  .foot { margin-top: 18px; color: #7c8694; font-size: 13px; line-height: 1.6; }
  @media (max-width: 700px) {
    .panels, .bigrow { grid-template-columns: 1fr; }
    .bignum { font-size: 56px; }
    h1 { font-size: 26px; }
  }
</style>
</head>
<body>
<div class="wrap">
  <h1>QNX <span>LIFELINE LAB</span></h1>
  <p class="tagline">The server died. <b>The app didn't.</b></p>
  <p class="sub">Live microkernel-isolation lab &mdash; QNX 8.0 / QEMU x86_64
    &middot; resource manager <code>/dev/lifeline</code> + message-passing
    heartbeat (500 ms) &middot; press KILL SERVER and watch the client survive.</p>

  <div class="panels">
    <div class="panel __SERVER_CLS__" id="server-panel">
      <div class="label">Server &mdash; resource manager /dev/lifeline</div>
      <div class="state" id="server-state">__SERVER_STATE__</div>
      <div class="meta" id="server-meta">__SERVER_META__</div>
    </div>
    <div class="panel __CLIENT_CLS__" id="client-panel">
      <div class="label">Client &mdash; heartbeat via message passing</div>
      <div class="state" id="client-state">__CLIENT_STATE__</div>
      <div class="meta" id="client-meta">__CLIENT_META__</div>
    </div>
  </div>

  <div class="bigrow">
    <div class="card">
      <div class="label">Last reconnect &mdash; this session</div>
      <div class="bignum __RECONNECT_CLS__" id="reconnect-num">__RECONNECT_NUM__</div>
      <div class="meta" id="reconnect-meta">__RECONNECT_META__</div>
      <div class="meta diag" id="diagnosis">__DIAGNOSIS__</div>
      <div class="bars" id="rtt-bars">__RTT_BARS__</div>
      <div class="meta" id="rtt-meta">Heartbeat round-trip (ms), last 40 beats.</div>
    </div>
    <div class="card champion">
      <div class="label">Champion &mdash; verified session, not a live claim</div>
      <div class="bignum">210<small> ms</small></div>
      <div class="meta">Run 5 &middot; build 4ef5bc9 &middot; session
        04 Dec 2026 10:49 WIB &middot; 5/5 runs passed &middot;
        detection 502&ndash;506 ms &middot; reconnect 210&ndash;318 ms
        &middot; 0 beats lost. Full table: tests/run-table.md</div>
    </div>
  </div>

  <div class="controls">
    <button id="kill-btn" __KILL_DISABLED__>KILL SERVER</button>
    <button id="restart-btn" __RESTART_DISABLED__>RESTART SERVER</button>
  </div>

  <div class="card timeline">
    <div class="label">Event timeline</div>
    <ul id="events">__EVENTS__</ul>
  </div>

  <p class="foot">QNX Software Development Platform 8.0 (SDP 8.0) &middot;
    QEMU 8.2.2 (TCG, -cpu max -smp 2 -m 1G) &middot; toolchain qcc
    gcc_ntox86_64 12.2.0 &middot; watchdog auto-restarts the server ~1 s
    after the client reports the death (same host action as the verified
    fault-injection runs) &middot; the client reconnects by itself.</p>
</div>
<script>
const $ = id => document.getElementById(id);
async function post(path) {
  try { await fetch(path, {method: 'POST'}); } catch (e) {}
  refresh();
}
$('kill-btn').onclick = () => post('/api/kill');
$('restart-btn').onclick = () => post('/api/restart');
function setPanel(panel, stateEl, cls, word) {
  panel.className = 'panel ' + cls;
  stateEl.textContent = word;
}
async function refresh() {
  let s;
  try {
    const r = await fetch('/api/state');
    s = await r.json();
  } catch (e) { return; }
  const sp = $('server-panel'), cp = $('client-panel');
  if (s.server.state === 'UP') {
    setPanel(sp, $('server-state'), 'up', 'ALIVE');
    $('server-meta').textContent =
      'pid=' + s.server.pid + '  ·  server beats served: ' + s.server.beats +
      (s.resmgr ? '  ·  /dev/lifeline: ' + s.resmgr : '');
    $('kill-btn').disabled = false;
    $('restart-btn').disabled = true;
  } else if (s.server.state === 'DOWN') {
    setPanel(sp, $('server-state'), 'down', 'DEAD');
    $('server-meta').textContent =
      'killed — watchdog restarting…  ·  last pid=' + (s.server.pid || '?');
    $('kill-btn').disabled = true;
    $('restart-btn').disabled = false;
  } else if (s.server.state === 'RESTARTING') {
    setPanel(sp, $('server-state'), 'booting', 'RESTARTING…');
    $('server-meta').textContent = 'watchdog is bringing the server back';
    $('kill-btn').disabled = true;
    $('restart-btn').disabled = true;
  } else {
    setPanel(sp, $('server-state'), 'booting', 'BOOTING…');
    $('server-meta').textContent = 'waiting for QEMU boot';
    $('kill-btn').disabled = true;
    $('restart-btn').disabled = true;
  }
  // Client stays green: it survives the kill. Only the caption changes.
  cp.className = 'panel up';
  if (s.client.state === 'RECONNECTING') {
    $('client-state').textContent = 'ALIVE — RECONNECTING…';
  } else if (s.client.state === 'ALIVE') {
    $('client-state').textContent = 'ALIVE — BEATING';
  } else {
    cp.className = 'panel booting';
    $('client-state').textContent = 'BOOTING…';
  }
  $('client-meta').textContent =
    'beats: ' + s.client.beats + '  ·  last seq=' + s.client.last_seq +
    '  ·  last rtt=' + (s.client.last_rtt_ms === null ? '?' : s.client.last_rtt_ms + ' ms') +
    '  ·  last beat ' + (s.client.last_beat_age_s === null ? '?' : s.client.last_beat_age_s + ' s') + ' ago';
  const lk = s.last_kill;
  const rn = $('reconnect-num');
  $('diagnosis').textContent = s.diagnosis ||
    'No kill yet — diagnosis appears after the first recovery.';
  if (lk && lk.reconnect_ms !== null && lk.reconnect_ms !== undefined) {
    rn.className = 'bignum';
    rn.innerHTML = lk.reconnect_ms + '<small> ms</small>';
    $('reconnect-meta').textContent =
      'Kill #' + lk.kill_no + ' (this session)  ·  detected in ' +
      (lk.detection_ms === null ? '?' : lk.detection_ms + ' ms') +
      '  ·  delayed=' + lk.delayed + '  ·  lost=' + lk.lost +
      '  ·  beats after recovery keep coming.';
  } else if (lk) {
    rn.className = 'bignum none';
    rn.innerHTML = '&mdash;<small> ms</small>';
    $('reconnect-meta').textContent =
      'Kill #' + lk.kill_no + ' in progress — server is down, client is reconnecting…';
  }
  const bars = $('rtt-bars');
  bars.innerHTML = '';
  s.rtt_history.forEach(v => {
    const d = document.createElement('div');
    d.style.height = Math.max(4, Math.min(100, (v + 1) * 8)) + '%';
    if (v > 10) d.className = 'slow';
    d.title = v + ' ms';
    bars.appendChild(d);
  });
  $('events').innerHTML = s.events.slice().reverse().map(e => {
    const li = document.createElement('li');
    li.textContent = e;
    return li.outerHTML;
  }).join('') || '<li>no events yet</li>';
}
refresh();
setInterval(refresh, 500);
</script>
</body>
</html>
"""


def _esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def render_page(state):
    """Render the dashboard HTML with the CURRENT live state baked in.

    The page the browser shows live is exactly this HTML; the JS then
    keeps it fresh by polling /api/state. Rendering server-side too
    means a saved copy of the page (curl / > file.html) still shows
    the true state at capture time — which is how the Playwright
    screenshots are taken, because the sandboxed Chromium in this VM
    has no network (not even loopback) and can only open file:// URLs.
    """
    srv = state["server"]
    cli = state["client"]
    lk = state["last_kill"]
    if srv["state"] == "UP":
        srv_cls, srv_word = "up", "ALIVE"
        srv_meta = ("pid=%s  ·  server beats served: %s"
                    % (srv["pid"], srv["beats"]))
        if state["resmgr"]:
            srv_meta += "  ·  /dev/lifeline: " + state["resmgr"]
        kill_dis, restart_dis = "", "disabled"
    elif srv["state"] == "DOWN":
        srv_cls, srv_word = "down", "DEAD"
        srv_meta = ("killed — watchdog restarting…  ·  last pid=%s"
                    % (srv["pid"] or "?"))
        kill_dis, restart_dis = "disabled", ""
    elif srv["state"] == "RESTARTING":
        srv_cls, srv_word = "booting", "RESTARTING…"
        srv_meta = "watchdog is bringing the server back"
        kill_dis, restart_dis = "disabled", "disabled"
    else:
        srv_cls, srv_word = "booting", "BOOTING…"
        srv_meta = "waiting for QEMU boot"
        kill_dis, restart_dis = "disabled", "disabled"

    if cli["state"] == "RECONNECTING":
        cli_cls, cli_word = "up", "ALIVE — RECONNECTING…"
    elif cli["state"] == "ALIVE":
        cli_cls, cli_word = "up", "ALIVE — BEATING"
    else:
        cli_cls, cli_word = "booting", "BOOTING…"
    cli_meta = ("beats: %s  ·  last seq=%s  ·  last rtt=%s  ·  last beat %s ago"
                % (cli["beats"], cli["last_seq"],
                   "?" if cli["last_rtt_ms"] is None
                   else "%s ms" % cli["last_rtt_ms"],
                   "?" if cli["last_beat_age_s"] is None
                   else "%s s" % cli["last_beat_age_s"]))

    if lk and lk.get("reconnect_ms") is not None:
        rec_cls = ""
        rec_num = "%s<small> ms</small>" % lk["reconnect_ms"]
        rec_meta = ("Kill #%s (this session)  ·  detected in %s  ·  "
                    "delayed=%s  ·  lost=%s  ·  beats after recovery "
                    "keep coming."
                    % (lk["kill_no"],
                       "?" if lk.get("detection_ms") is None
                       else "%s ms" % lk["detection_ms"],
                       lk.get("delayed"), lk.get("lost")))
    elif lk:
        rec_cls = "none"
        rec_num = "&mdash;<small> ms</small>"
        rec_meta = ("Kill #%s in progress — server is down, client is "
                    "reconnecting…" % lk["kill_no"])
    else:
        rec_cls = "none"
        rec_num = "&mdash;<small> ms</small>"
        rec_meta = "No kill yet. Press KILL SERVER."
    diag = state["diagnosis"] or (
        "No kill yet — diagnosis appears after the first recovery.")

    bars = "".join(
        '<div class="%s" style="height:%s%%" title="%s ms"></div>'
        % ("slow" if v > 10 else "",
           max(4, min(100, (v + 1) * 8)), v)
        for v in state["rtt_history"])
    events = "".join("<li>%s</li>" % _esc(e)
                     for e in reversed(state["events"])) \
        or "<li>no events yet</li>"

    html = PAGE_HTML
    for token, value in (
            ("__SERVER_CLS__", srv_cls), ("__SERVER_STATE__", srv_word),
            ("__SERVER_META__", _esc(srv_meta)),
            ("__CLIENT_CLS__", cli_cls), ("__CLIENT_STATE__", cli_word),
            ("__CLIENT_META__", _esc(cli_meta)),
            ("__RECONNECT_CLS__", rec_cls), ("__RECONNECT_NUM__", rec_num),
            ("__RECONNECT_META__", _esc(rec_meta)),
            ("__DIAGNOSIS__", _esc(diag)),
            ("__RTT_BARS__", bars), ("__EVENTS__", events),
            ("__KILL_DISABLED__", kill_dis),
            ("__RESTART_DISABLED__", restart_dis)):
        html = html.replace(token, value)
    return html


def make_handler(dash):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, obj, code=200):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/api/state":
                self._json(dash.state.snapshot())
            elif self.path in ("/", "/index.html"):
                body = render_page(dash.state.snapshot()).encode()
                self.send_response(200)
                self.send_header("Content-Type",
                                 "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path == "/api/kill":
                ok, msg = dash.kill_server()
                self._json({"ok": ok, "msg": msg})
            elif self.path == "/api/restart":
                ok, msg = dash.restart_server()
                self._json({"ok": ok, "msg": msg})
            elif self.path == "/api/shutdown":
                self._json({"ok": True, "msg": "shutting down"})
                threading.Thread(target=dash.stop, daemon=True).start()
            else:
                self.send_error(404)

    return Handler


def run_dashboard(port=8765, rebuild=False):
    dash = Dashboard(port=port)
    if rebuild:
        if not lifeline_lab.build():
            return 1
        if not lifeline_lab.image():
            return 1
    raw_log = os.path.join(ENTRY, "tests",
                           "dashboard-%s.log"
                           % datetime.now().strftime("%Y%m%d-%H%M"))
    os.makedirs(os.path.join(ENTRY, "tests"), exist_ok=True)
    print("[dashboard] booting QEMU (log %s)..." % raw_log)
    dash.start_qemu(raw_log)
    dash.state.event("Dashboard starting — booting QEMU")
    dash.httpd = ThreadingHTTPServer(("127.0.0.1", port),
                                     make_handler(dash))
    print("[dashboard] LIVE at http://127.0.0.1:%d/ (Ctrl-C to stop)"
          % port)
    try:
        dash.httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[dashboard] stopping...")
    finally:
        dash.stop()
    print("[dashboard] stopped. Raw serial log: %s" % raw_log)
    return 0
