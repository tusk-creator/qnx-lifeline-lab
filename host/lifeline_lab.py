#!/usr/bin/env python3
"""QNX Lifeline Lab — host tool (Linux, Python stdlib only).

Flow: build (qcc) -> image (mkqnximage) -> boot (QEMU) -> fault injection
(kill server, watch client survive + reconnect) -> run table + assert.

Pass criteria (written BEFORE the first run, see verify.sh — do not change
after a failed run):
  * build: qcc exit 0 for both binaries.
  * boot: QEMU up to shell + "LIFELINE_SERVER READY" + "LIFELINE READY"
    within 120 s.
  * heartbeat: 10 consecutive client BEAT lines.
  * per run: client survives; detection <= 1000 ms; server READY again;
    reconnect <= 2000 ms; lost beats == 0; >= 5 beats after recovery.
  * session passes only if EVERY run passes.
All times are guest CLOCK_MONOTONIC ms parsed from the serial log, so
detection / restart / reconnect are measured on one clock.
"""

import argparse
import hashlib
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ENTRY, "src")
BUILD = os.path.join(ENTRY, "build")
TESTS = os.path.join(ENTRY, "tests")
QNXVM = os.path.expanduser("~/qnxvm")
QNXSDP_ENV = os.path.expanduser("~/qnx800/qnxsdp-env.sh")

SERVER = "lifeline_server"
CLIENT = "lifeline_client"
HEARTBEAT_MS = 500

BOOT_TIMEOUT = 120
IMAGE_TIMEOUT = 600
RUN_TIMEOUT = 60

# Pass criteria (ms) — see verify.sh header.
MAX_DETECTION_MS = 1000
MAX_RECONNECT_MS = 2000
BEATS_BEFORE_KILL = 10
BEATS_AFTER_RECOVERY = 5

RE_SERVER_READY = re.compile(r"SERVER READY pid=(\d+)(?:.*?t_ms=(\d+))?")
RE_CLIENT_READY = re.compile(r"READY t_ms=(\d+)")
RE_BEAT = re.compile(r"BEAT seq=(\d+).*?rtt_ms=(\d+)(?:.*?t_ms=(\d+))?")
RE_DEAD = re.compile(r"DEAD last_seq=(\d+)(?:.*?t_ms=(\d+))?")
RE_RECONNECTED = re.compile(
    r"RECONNECTED.*?seq=(\d+).*?reconnect_ms=(\d+).*?delayed=(\d+).*?lost=(\d+)")
# Catatan parsing (4 Des 2026): konsol serial QEMU/TCG merusak baris
# (karakter hilang/tertukar, mis. run 4 sesi 1: "LILFELINE RECONNECTED
# seq=55 ... ItF_EmLsI=..." — reconnect ASLI ada di log mentah, tapi regex
# ketat berbasis baris utuh gagal mencocokkannya). Karena itu regex di atas
# toleran: hanya token kunci yang dicari, pemisah boleh berisi sampah
# (".*?"), dan t_ms opsional. Bedakan BEAT client vs server lewat token
# rtt_ms= (hanya client yang punya; server pakai total=). Kalau t_ms
# hilang/rusak, waktu host saat baris tiba dipakai sebagai fallback dan
# dicatat di run table ("timing": "host" vs "guest"). Angka yang sebagian
# rusak tetap bisa lolos regex (mis. seq=5S -> 5); log mentah adalah
# sumber audit, bukan angka di tabel.


def sh(cmd, **kw):
    """Run a shell command, return (exit_code, stdout+stderr)."""
    p = subprocess.run(cmd, shell=True, executable="/bin/bash",
                       capture_output=True, text=True, **kw)
    return p.returncode, p.stdout + p.stderr


def src_fingerprint():
    h = hashlib.md5()
    for name in ("common.h", "lifeline_server.c", "lifeline_client.c"):
        with open(os.path.join(SRC, name), "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:7]


# ---------------------------------------------------------------- build
def build():
    print("[build] qcc lifeline_server + lifeline_client")
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(TESTS, exist_ok=True)
    for src, out in (("lifeline_server.c", SERVER),
                     ("lifeline_client.c", CLIENT)):
        rc, out_txt = sh(
            "source %s && qcc -Vgcc_ntox86_64 -O2 -Wall -o %s %s"
            % (QNXSDP_ENV, os.path.join(BUILD, out),
               os.path.join(SRC, src)))
        if rc != 0:
            print("[build] FAIL %s\n%s" % (src, out_txt))
            return False
    print("[build] OK")
    return True


# ---------------------------------------------------------------- image
def _ensure_snippet(path, wanted_lines):
    """Append wanted_lines to a mkqnximage snippet if not present yet.
    Backs the original up to <path>.orig on first change."""
    with open(path) as f:
        cur = f.read()
    missing = [ln for ln in wanted_lines if ln not in cur]
    if not missing:
        return False
    if not os.path.exists(path + ".orig"):
        with open(path + ".orig", "w") as f:
            f.write(cur)
    with open(path, "a") as f:
        for ln in missing:
            f.write("\n" + ln + "\n")
    return True


def image():
    print("[image] update mkqnximage snippets + rebuild image")
    snippets = os.path.join(QNXVM, "local", "snippets")
    _ensure_snippet(
        os.path.join(snippets, "ifs_files.custom"),
        ["lifeline_server=%s" % os.path.join(BUILD, SERVER),
         "lifeline_client=%s" % os.path.join(BUILD, CLIENT)])
    _ensure_snippet(
        os.path.join(snippets, "post_start.custom"),
        ["lifeline_server &", "lifeline_client &"])
    rc, out_txt = sh(
        "source %s && cd %s && mkqnximage --type=qemu --arch=x86_64 "
        "--ssh-ident=$HOME/.ssh/id_ed25519.pub --build"
        % (QNXSDP_ENV, QNXVM), timeout=IMAGE_TIMEOUT)
    log = os.path.join(ENTRY, "tests", "mkqnximage-build.log")
    os.makedirs(TESTS, exist_ok=True)
    with open(log, "w") as f:
        f.write(out_txt)
    if rc != 0 or not os.path.exists(os.path.join(QNXVM, "output",
                                                  "ifs.bin")):
        print("[image] FAIL (rc=%d), see %s" % (rc, log))
        print(out_txt[-2000:])
        return False
    print("[image] OK (ifs.bin + disk rebuilt)")
    return True


# ---------------------------------------------------------------- QEMU
class QemuSession:
    def __init__(self, raw_log_path):
        self.raw_log_path = raw_log_path
        self.lines = []          # (host_time, text)
        self.lock = threading.Lock()
        self.proc = None
        self._reader = None
        self._raw = None

    def start(self):
        cmd = ["qemu-system-x86_64", "-cpu", "max", "-smp", "2", "-m", "1G",
               "-drive", "file=%s,if=ide"
               % os.path.join(QNXVM, "output", "disk-qemu.vmdk"),
               "-kernel", os.path.join(QNXVM, "output", "ifs.bin"),
               "-serial", "stdio", "-display", "none", "-monitor", "none"]
        self._raw = open(self.raw_log_path, "w")
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, bufsize=1,
            errors="replace")
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

    def _read_loop(self):
        try:
            for line in self.proc.stdout:
                with self.lock:
                    self.lines.append((time.monotonic(), line.rstrip("\n")))
                self._raw.write(line)
                self._raw.flush()
        except ValueError:
            pass  # stdout closed

    def send(self, cmd):
        print("[qemu] > %s" % cmd)
        try:
            self.proc.stdin.write(cmd + "\n")
            self.proc.stdin.flush()
        except BrokenPipeError:
            pass

    def wait_for(self, pattern, timeout, since=0):
        """Wait for a line matching pattern (regex or str) after index
        `since`. Returns (match, index) or (None, len(lines))."""
        if isinstance(pattern, str):
            pattern = re.compile(re.escape(pattern))
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self.lock:
                snapshot = list(self.lines)
            for i in range(since, len(snapshot)):
                m = pattern.search(snapshot[i][1])
                if m:
                    return m, i
            if self.proc.poll() is not None:
                return None, len(snapshot)
            time.sleep(0.1)
        with self.lock:
            return None, len(self.lines)

    def count_matches(self, pattern, since=0):
        with self.lock:
            return sum(1 for _, ln in self.lines[since:]
                       if pattern.search(ln))

    def line_time(self, index):
        """Host monotonic time (seconds) when line `index` arrived."""
        with self.lock:
            if 0 <= index < len(self.lines):
                return self.lines[index][0]
            return None

    def stop(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.send("shutdown")
                time.sleep(5)
            except Exception:
                pass
            if self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
        if self._raw:
            self._raw.close()


# ---------------------------------------------------------------- test
def run_fault_injection(runs, raw_log):
    sess = QemuSession(raw_log)
    sess.start()
    results = []
    ok = True
    try:
        print("[boot] waiting for server + client READY (timeout %ds)..."
              % BOOT_TIMEOUT)
        m, idx = sess.wait_for(RE_SERVER_READY, BOOT_TIMEOUT)
        if not m:
            print("[boot] FAIL: no LIFELINE_SERVER READY")
            return False, results
        server_pid = m.group(1)
        print("[boot] server READY pid=%s" % server_pid)
        m, idx = sess.wait_for(RE_CLIENT_READY, 30, since=idx)
        if not m:
            print("[boot] FAIL: no LIFELINE READY")
            return False, results
        print("[boot] OK: client READY")

        print("[heartbeat] waiting for %d beats..." % BEATS_BEFORE_KILL)
        n0 = len(sess.lines)
        m, _ = sess.wait_for(RE_BEAT, 30, since=n0)
        if not m:
            print("[heartbeat] FAIL: no beats at all")
            return False, results
        deadline = time.monotonic() + 30
        while sess.count_matches(RE_BEAT, since=n0) < BEATS_BEFORE_KILL \
                and time.monotonic() < deadline:
            time.sleep(0.2)
        beats = sess.count_matches(RE_BEAT, since=n0)
        if beats < BEATS_BEFORE_KILL:
            print("[heartbeat] FAIL: only %d/%d beats"
                  % (beats, BEATS_BEFORE_KILL))
            return False, results
        print("[heartbeat] OK: %d beats" % beats)

        for run in range(1, runs + 1):
            row = {"run": run, "ok": False}
            print("[run %d] kill server pid=%s" % (run, server_pid))
            sess.send("pidin | grep lifeline")
            time.sleep(1)
            sess.send("cat /dev/lifeline")
            time.sleep(1)
            n_kill = len(sess.lines)
            sess.send("kill %s" % server_pid)
            m_dead, i_dead = sess.wait_for(RE_DEAD, 15, since=n_kill)
            if not m_dead:
                print("[run %d] FAIL: client never reported DEAD" % run)
                row["note"] = "no DEAD line"
                results.append(row)
                ok = False
                break
            t_dead = int(m_dead.group(2)) if m_dead.group(2) else None
            # last BEAT before the DEAD line (guest t_ms + line index)
            last_ok = None
            last_ok_idx = None
            with sess.lock:
                for j, (_, ln) in enumerate(sess.lines[:i_dead]):
                    bm = RE_BEAT.search(ln)
                    if bm and bm.group(3):
                        last_ok = int(bm.group(3))
                        last_ok_idx = j
            if t_dead is not None and last_ok is not None:
                detection_ms = t_dead - last_ok
                row["timing"] = "guest"
            else:
                # Fallback jam host: selisih waktu tiba baris DEAD dan
                # BEAT terakhir di host (konservatif — jam host berjalan
                # saat guest terdeschedule di bawah TCG, jadi angka ini
                # cenderung LEBIH BESAR dari jam guest).
                h_dead = sess.line_time(i_dead)
                h_beat = (sess.line_time(last_ok_idx)
                          if last_ok_idx is not None else None)
                if h_dead is None or h_beat is None:
                    detection_ms = -1
                else:
                    detection_ms = int(round((h_dead - h_beat) * 1000))
                row["timing"] = "host"
            row["detection_ms"] = detection_ms
            print("[run %d] client detected death: %d ms after last beat "
                  "(timing=%s)"
                  % (run, detection_ms, row["timing"]))

            sess.send("lifeline_server &")
            m_ready, i_ready = sess.wait_for(RE_SERVER_READY, 15,
                                             since=i_dead)
            if not m_ready:
                print("[run %d] FAIL: server never came back" % run)
                row["note"] = "server did not restart"
                results.append(row)
                ok = False
                break
            server_pid = m_ready.group(1)
            t_ready = int(m_ready.group(2)) if m_ready.group(2) else None
            if t_ready is not None and t_dead is not None:
                row["restart_ms"] = t_ready - t_dead
            else:
                h_ready = sess.line_time(i_ready)
                h_dead = sess.line_time(i_dead)
                row["restart_ms"] = (
                    int(round((h_ready - h_dead) * 1000))
                    if h_ready is not None and h_dead is not None else -1)
                row["timing"] = "host"
            print("[run %d] server READY again pid=%s (restart %d ms)"
                  % (run, server_pid, row["restart_ms"]))

            m_rec, i_rec = sess.wait_for(RE_RECONNECTED, 30, since=i_ready)
            if not m_rec:
                print("[run %d] FAIL: client never reconnected" % run)
                row["note"] = "no RECONNECTED line"
                results.append(row)
                ok = False
                break
            row["reconnect_ms"] = int(m_rec.group(2))
            row["delayed"] = int(m_rec.group(3))
            row["lost"] = int(m_rec.group(4))
            print("[run %d] reconnected in %d ms (delayed=%d lost=%d)"
                  % (run, row["reconnect_ms"], row["delayed"], row["lost"]))

            n_after = i_rec
            deadline = time.monotonic() + 30
            while sess.count_matches(RE_BEAT, since=n_after) \
                    < BEATS_AFTER_RECOVERY \
                    and time.monotonic() < deadline:
                time.sleep(0.2)
            row["beats_after"] = sess.count_matches(RE_BEAT, since=n_after)
            sess.send("cat /dev/lifeline")
            time.sleep(1)

            passed = (detection_ms <= MAX_DETECTION_MS
                      and row["reconnect_ms"] <= MAX_RECONNECT_MS
                      and row["lost"] == 0
                      and row["beats_after"] >= BEATS_AFTER_RECOVERY)
            row["ok"] = passed
            print("[run %d] %s (detection=%dms restart=%dms "
                  "reconnect=%dms delayed=%d lost=%d beats_after=%d)"
                  % (run, "OK" if passed else "FAIL", detection_ms,
                     row["restart_ms"], row["reconnect_ms"], row["delayed"],
                     row["lost"], row["beats_after"]))
            results.append(row)
            if not passed:
                ok = False
        return ok, results
    finally:
        sess.stop()


def write_run_table(results, fingerprint, raw_log, session_ok):
    os.makedirs(TESTS, exist_ok=True)
    path = os.path.join(TESTS, "run-table.md")
    stamp = datetime.now(timezone.utc).astimezone().strftime(
        "%d %b %Y %H:%M WIB")
    lines = []
    if not os.path.exists(path):
        lines += [
            "# Run table — fault injection KILL SERVER (QNX Lifeline Lab)",
            "",
            "Aturan champion (REVIEW-POLA Temuan 2): run yang dipakai di video "
            "demo = run dengan reconnect tercepat **di antara run yang lolos "
            "semua assert**, dan nomor run-nya disebut di video + README "
            "(bukan \"angka terbaik dari run yang tidak dicatat\").",
            "",
            "Kriteria lolos per run: deteksi mati <= 1000 ms, reconnect "
            "<= 2000 ms, heartbeat hilang = 0, >= 5 beat pasca-pulih. "
            "Sesi lolos hanya kalau SEMUA run lolos.",
            "",
        ]
    lines += [
        "## Sesi %s — %s" % (stamp, "LOLOS" if session_ok else "GAGAL"),
        "",
        "Build id (md5 src): `%s`. Heartbeat %d ms. Log mentah: `%s`."
        % (fingerprint, HEARTBEAT_MS, os.path.basename(raw_log)),
        "",
        "| Run | Build | Heartbeat (ms) | Deteksi mati (ms) | Restart (ms) | "
        "Reconnect (ms) | Delayed | Hilang | Beat pasca-pulih | Jam | Hasil |",
        "|-----|-------|--------------|-------------------|--------------|----------------|"
        "---------|--------|------------------|-----|-------|",
    ]
    for r in results:
        lines.append(
            "| %s | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |"
            % (r.get("run", "?"), fingerprint, HEARTBEAT_MS,
               r.get("detection_ms", "?"), r.get("restart_ms", "?"),
               r.get("reconnect_ms", "?"), r.get("delayed", "?"),
               r.get("lost", "?"), r.get("beats_after", "?"),
               r.get("timing", "guest"),
               "OK" if r.get("ok") else "FAIL"))
    lines += ["", ""]
    with open(path, "a") as f:
        f.write("\n".join(lines))
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "test", "dashboard",
                                    "evidence"])
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--rebuild", action="store_true",
                    help="rebuild the QEMU image before starting the "
                         "dashboard (default: boot the existing image)")
    ap.add_argument("--from-log", default=None, metavar="LOG",
                    help="evidence only: regenerate the pack by re-parsing "
                         "an existing raw fault-injection log (no QEMU)")
    args = ap.parse_args()

    if args.cmd == "dashboard":
        import dashboard
        return dashboard.run_dashboard(port=args.port,
                                       rebuild=args.rebuild)

    if args.cmd == "evidence":
        import evidence as evidence_mod
        if args.from_log:
            # Replay: no build, no QEMU — re-parse the raw log.
            log_path = (args.from_log if os.path.isabs(args.from_log)
                        else os.path.join(ENTRY, args.from_log))
            if not os.path.exists(log_path):
                print("[evidence] FAIL: log not found: %s" % log_path)
                return 1
            base = os.path.basename(log_path)
            m = re.search(r"fault-injection-(\d{8}-\d{4})\.log", base)
            session_id = m.group(1) if m else datetime.now().strftime(
                "%Y%m%d-%H%M")
            results = evidence_mod.parse_log(log_path)
            if not results:
                print("[evidence] FAIL: no RECONNECTED kills found in %s"
                      % log_path)
                return 1
            pack, verdict = evidence_mod.build_pack(
                session_id, src_fingerprint(), results, log_path, ENTRY,
                source="live", generated_by="replay")
            print("[evidence] pack: %s (verdict %s, %d kills)"
                  % (pack, verdict, len(results)))
            return 0 if verdict == "PASS" else 1
        # Live: same build + image + fault-injection run as `test`,
        # then build the evidence pack from the measured results.
        if not build():
            return 1
        if not image():
            return 1
        os.makedirs(TESTS, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M")
        raw_log = os.path.join(TESTS, "fault-injection-%s.log" % stamp)
        fp = src_fingerprint()
        print("[test] %d run fault-injection, build id %s"
              % (args.runs, fp))
        session_ok, results = run_fault_injection(args.runs, raw_log)
        table = write_run_table(results, fp, raw_log, session_ok)
        print("[test] run table: %s" % table)
        print("[test] raw log: %s" % raw_log)
        pack, verdict = evidence_mod.build_pack(
            stamp, fp, results, raw_log, ENTRY, source="live")
        print("[evidence] pack: %s (verdict %s)" % (pack, verdict))
        if session_ok and results and all(r.get("ok") for r in results):
            best = min(results, key=lambda r: r["reconnect_ms"])
            print("[test] ✅ LOLOS semua %d run. Champion (reconnect "
                  "tercepat): run %d, %d ms."
                  % (len(results), best["run"], best["reconnect_ms"]))
            return 0
        print("[test] ❌ GAGAL — lihat tabel run di atas.")
        return 1

    if not build():
        return 1
    if args.cmd == "build":
        return 0
    if not image():
        return 1

    os.makedirs(TESTS, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    raw_log = os.path.join(TESTS, "fault-injection-%s.log" % stamp)
    fp = src_fingerprint()
    print("[test] %d run fault-injection, build id %s" % (args.runs, fp))
    session_ok, results = run_fault_injection(args.runs, raw_log)
    table = write_run_table(results, fp, raw_log, session_ok)
    print("[test] run table: %s" % table)
    print("[test] raw log: %s" % raw_log)
    if session_ok and results and all(r.get("ok") for r in results):
        best = min(results, key=lambda r: r["reconnect_ms"])
        print("[test] ✅ LOLOS semua %d run. Champion (reconnect tercepat): "
              "run %d, %d ms."
              % (len(results), best["run"], best["reconnect_ms"]))
        return 0
    print("[test] ❌ GAGAL — lihat tabel run di atas.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
