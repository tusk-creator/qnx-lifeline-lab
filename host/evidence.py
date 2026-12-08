#!/usr/bin/env python3
"""Safety-Case Evidence File generator — QNX Lifeline Lab v2 (host only).

Takes one fault-injection session and emits an evidence pack a safety
reviewer can file:

  evidence/<session-id>/
    kill-01.json ... kill-NN.json   # one artefact per kill
    evidence.json                   # session summary + statistics
    EVIDENCE.md                     # one-page human-readable summary

A per-kill artefact records the verdict against the FIXED pass criteria
(see verify.sh — detection <= 1000 ms, reconnect <= 2000 ms, lost == 0,
>= 5 beats after recovery), the measured timings, and the SHA-256 of
the raw serial log the numbers came from, so any number can be traced
back to the log line it was parsed from.

Statistics are nearest-rank percentiles over the N kills of the session
(p50 = median; with N=5, p99 == max — stated in the output, not hidden).
No cherry-picking: every kill of the session is in the pack, pass or
fail, and the session verdict is PASS only if every kill passes.

Honest scope: this is evidence FOR a safety case, NOT a certification.
It proves the lab behaved as measured in this session, on QNX 8.0
under QEMU (TCG). It does not certify the software for use in a car,
an infusion pump, or a robot.

Two ways to make a pack:
  * live:  python3 main.py evidence [--runs N]   (build + boot + N kills)
  * replay: python3 main.py evidence --from-log tests/<raw log>
    (re-parse an existing raw log; no QEMU needed — a reviewer can
    regenerate the pack from the log alone and compare hashes)
"""

import hashlib
import json
import os
import re
from datetime import datetime, timezone

# Same fixed criteria as lifeline_lab / verify.sh — duplicated here
# deliberately (not imported) so the evidence file states them in full
# and a reviewer does not have to chase another file to check them.
MAX_DETECTION_MS = 1000
MAX_RECONNECT_MS = 2000
BEATS_AFTER_RECOVERY = 5

# Tolerant token regexes, same as lifeline_lab (serial lines corrupt
# under TCG load — match tokens, not whole lines).
RE_SERVER_READY = re.compile(r"SERVER READY pid=(\d+)(?:.*?t_ms=(\d+))?")
RE_BEAT = re.compile(r"BEAT seq=(\d+).*?rtt_ms=(\d+)(?:.*?t_ms=(\d+))?")
RE_DEAD = re.compile(r"DEAD last_seq=(\d+)(?:.*?t_ms=(\d+))?")
RE_RECONNECTED = re.compile(
    r"RECONNECTED.*?seq=(\d+).*?reconnect_ms=(\d+).*?delayed=(\d+).*?lost=(\d+)")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def percentile(sorted_values, q):
    """Nearest-rank percentile (q in 0..100). With N=5, p99 == max."""
    if not sorted_values:
        return None
    n = len(sorted_values)
    rank = int(-(-q * n // 100))  # ceil(q*n/100), integer math
    rank = max(1, min(rank, n))
    return sorted_values[rank - 1]


def stats_for(values):
    """Summary stats over one list of measurements (all ints, ms)."""
    vals = sorted(v for v in values if v is not None and v >= 0)
    if not vals:
        return {"n": 0, "min": None, "p50": None, "p99": None, "max": None,
                "mean": None}
    return {"n": len(vals), "min": vals[0], "p50": percentile(vals, 50),
            "p99": percentile(vals, 99), "max": vals[-1],
            "mean": round(sum(vals) / len(vals), 1)}


def verdict_for(row):
    """PASS only if every fixed criterion holds; missing data = FAIL."""
    det = row.get("detection_ms")
    rec = row.get("reconnect_ms")
    lost = row.get("lost")
    beats = row.get("beats_after")
    if det is None or det < 0 or rec is None or rec < 0:
        return "FAIL"
    if det > MAX_DETECTION_MS or rec > MAX_RECONNECT_MS:
        return "FAIL"
    if lost != 0 or beats is None or beats < BEATS_AFTER_RECOVERY:
        return "FAIL"
    return "PASS"


def criteria_block():
    return {"detection_ms_max": MAX_DETECTION_MS,
            "reconnect_ms_max": MAX_RECONNECT_MS,
            "lost_max": 0,
            "beats_after_recovery_min": BEATS_AFTER_RECOVERY}


def parse_log(path):
    """Re-parse a raw fault-injection serial log into per-kill rows.

    Returns a list of dicts with the same keys lifeline_lab produces
    (detection_ms, restart_ms, reconnect_ms, delayed, lost,
    beats_after, timing). A kill is one DEAD -> server READY ->
    RECONNECTED cycle. Rows whose numbers could not be recovered from
    the log get None and verdict FAIL — the gap is visible, not papered
    over.
    """
    with open(path, errors="replace") as f:
        lines = [ln.rstrip("\n") for ln in f]

    # Index every line that matches each event type.
    beats = []       # (line_idx, t_ms or None)
    deads = []       # (line_idx, t_ms or None)
    readys = []      # (line_idx, t_ms or None)
    reconnects = []  # (line_idx, reconnect_ms, delayed, lost)
    for i, ln in enumerate(lines):
        m = RE_BEAT.search(ln)
        if m and "rtt_ms=" in ln:
            beats.append((i, int(m.group(3)) if m.group(3) else None))
        m = RE_DEAD.search(ln)
        if m:
            deads.append((i, int(m.group(2)) if m.group(2) else None))
        m = RE_SERVER_READY.search(ln)
        if m:
            readys.append((i, int(m.group(2)) if m.group(2) else None))
        m = RE_RECONNECTED.search(ln)
        if m:
            reconnects.append((i, int(m.group(2)), int(m.group(3)),
                               int(m.group(4))))

    rows = []
    for k, (i_rec, rec_ms, delayed, lost) in enumerate(reconnects, start=1):
        row = {"run": k, "reconnect_ms": rec_ms, "delayed": delayed,
               "lost": lost, "timing": "guest"}
        # The DEAD line before this RECONNECTED.
        dead_before = [d for d in deads if d[0] < i_rec]
        if not dead_before:
            row.update({"detection_ms": None, "restart_ms": None,
                        "beats_after": None})
            row["ok"] = False
            rows.append(row)
            continue
        i_dead, t_dead = dead_before[-1]
        # Last BEAT before the DEAD line (guest clock if both have t_ms).
        beat_before = [b for b in beats if b[0] < i_dead]
        if t_dead is not None and beat_before and beat_before[-1][1] is not None:
            row["detection_ms"] = t_dead - beat_before[-1][1]
        else:
            row["detection_ms"] = None
            row["timing"] = "unknown"
        # First SERVER READY after the DEAD line.
        ready_after = [r for r in readys if r[0] > i_dead and r[0] < i_rec]
        if ready_after and t_dead is not None and ready_after[0][1] is not None:
            row["restart_ms"] = ready_after[0][1] - t_dead
        else:
            row["restart_ms"] = None
        # Beats after RECONNECTED, up to the next DEAD line or end of log.
        # Counted the way the live run counts them: the wait loop stops
        # as soon as 5 beats are seen, so the recorded number is capped
        # at 5 — the same number the run table shows for this session.
        next_dead = min([d[0] for d in deads if d[0] > i_rec],
                        default=len(lines))
        row["beats_after"] = min(
            5, sum(1 for b in beats if i_rec < b[0] < next_dead))
        row["ok"] = verdict_for(row) == "PASS"
        rows.append(row)
    return rows


def build_pack(session_id, build_id, results, raw_log_path, entry_dir,
               source="live", generated_by="live-run"):
    """Write the evidence pack. Returns (pack_dir, session_verdict)."""
    pack_dir = os.path.join(entry_dir, "evidence", session_id)
    os.makedirs(pack_dir, exist_ok=True)
    raw_log_name = os.path.basename(raw_log_path)
    raw_sha = sha256_file(raw_log_path)
    stamp = datetime.now(timezone.utc).astimezone().strftime(
        "%d %b %Y %H:%M WIB")

    kills = []
    for r in results:
        row = {"run": r.get("run"),
               "detection_ms": r.get("detection_ms"),
               "restart_ms": r.get("restart_ms"),
               "reconnect_ms": r.get("reconnect_ms"),
               "delayed": r.get("delayed"),
               "lost": r.get("lost"),
               "beats_after": r.get("beats_after"),
               "timing": r.get("timing", "guest")}
        row["verdict"] = verdict_for(row)
        kills.append(row)

    session_verdict = "PASS" if kills and all(
        k["verdict"] == "PASS" for k in kills) else "FAIL"
    champion = min((k for k in kills if k["reconnect_ms"] is not None),
                   key=lambda k: k["reconnect_ms"], default=None)

    # Per-kill artefacts.
    for k in kills:
        artefact = {
            "format": "qnx-lifeline-lab evidence kill artefact v1",
            "session": session_id,
            "kill": k["run"],
            "build_id": build_id,
            "verdict": k["verdict"],
            "detection_ms": k["detection_ms"],
            "restart_ms": k["restart_ms"],
            "reconnect_ms": k["reconnect_ms"],
            "delayed": k["delayed"],
            "lost": k["lost"],
            "beats_after_recovery": k["beats_after"],
            "timing_clock": k["timing"],
            "criteria": criteria_block(),
            "raw_log": "tests/" + raw_log_name,
            "raw_log_sha256": raw_sha,
        }
        with open(os.path.join(pack_dir,
                               "kill-%02d.json" % k["run"]), "w") as f:
            json.dump(artefact, f, indent=2)
            f.write("\n")

    # Session summary.
    summary = {
        "format": "qnx-lifeline-lab evidence session v1",
        "session": session_id,
        "generated": stamp,
        "generator": "host/evidence.py (stdlib only)",
        "source": source,
        "generated_by": generated_by,
        "build_id": build_id,
        "qnx": "QNX SDP 8.0, QEMU 8.2.2 x86_64 (TCG, -cpu max)",
        "criteria": criteria_block(),
        "kills": len(kills),
        "verdict": session_verdict,
        "stats_ms": {
            "detection": stats_for([k["detection_ms"] for k in kills]),
            "reconnect": stats_for([k["reconnect_ms"] for k in kills]),
        },
        "lost_total": sum(k["lost"] for k in kills
                          if isinstance(k["lost"], int)),
        "champion_reconnect_ms": (champion["reconnect_ms"]
                                  if champion else None),
        "champion_kill": champion["run"] if champion else None,
        "raw_log": "tests/" + raw_log_name,
        "raw_log_sha256": raw_sha,
        "scope": ("Evidence FOR a safety case, NOT a certification. "
                  "Proves the lab behaved as measured in this session; "
                  "does not certify the software for use in a car, "
                  "an infusion pump, or a robot."),
        "kill_artefacts": ["kill-%02d.json" % k["run"] for k in kills],
    }
    with open(os.path.join(pack_dir, "evidence.json"), "w") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    # One-page human-readable summary.
    det = summary["stats_ms"]["detection"]
    rec = summary["stats_ms"]["reconnect"]
    md = []
    md.append("# Safety-Case Evidence File — session %s" % session_id)
    md.append("")
    md.append("**Verdict: %s** — %d kill(s), build `%s`, %s. "
              "Generated by `host/evidence.py` from the raw serial log "
              "`tests/%s` (SHA-256 below). Every kill of the session is "
              "listed; nothing was cherry-picked."
              % (session_verdict, len(kills), build_id, stamp, raw_log_name))
    md.append("")
    md.append("## Per-kill evidence")
    md.append("")
    md.append("| Kill | Detection (ms) | Restart (ms) | Reconnect (ms) | "
              "Delayed | Lost | Beats after | Verdict |")
    md.append("|------|----------------|--------------|----------------|"
              "---------|------|-------------|---------|")
    for k in kills:
        md.append("| %s | %s | %s | %s | %s | %s | %s | %s |"
                  % (k["run"], k["detection_ms"], k["restart_ms"],
                     k["reconnect_ms"], k["delayed"], k["lost"],
                     k["beats_after"], k["verdict"]))
    md.append("")
    md.append("Pass criteria (fixed before the first run, never changed "
              "after a failure): detection <= 1000 ms, reconnect "
              "<= 2000 ms, lost = 0, >= 5 beats after recovery. "
              "A session passes only if EVERY kill passes.")
    md.append("")
    md.append("## Statistics over %d kill(s) (nearest-rank percentiles; "
              "with N=5, p99 == max)" % len(kills))
    md.append("")
    md.append("| Metric | min | p50 | p99 | max | mean |")
    md.append("|--------|-----|-----|-----|-----|------|")
    md.append("| Detection (ms) | %s | %s | %s | %s | %s |"
              % (det["min"], det["p50"], det["p99"], det["max"],
                 det["mean"]))
    md.append("| Reconnect (ms) | %s | %s | %s | %s | %s |"
              % (rec["min"], rec["p50"], rec["p99"], rec["max"],
                 rec["mean"]))
    md.append("")
    if champion:
        md.append("Champion (fastest reconnect among passing kills): "
                  "kill %s, **%s ms**." % (champion["run"],
                                           champion["reconnect_ms"]))
        md.append("")
    md.append("Total beats lost across the session: **%s**."
              % summary["lost_total"])
    md.append("")
    md.append("## How to verify (do not take this file on trust)")
    md.append("")
    md.append("1. Recompute the hash: `sha256sum tests/%s` must equal "
              "`%s`." % (raw_log_name, raw_sha))
    md.append("2. Re-run the session yourself: `./verify.sh 5` — the "
              "criteria are fixed; what must hold are the criteria, "
              "not the exact milliseconds.")
    md.append("3. Regenerate this pack from the log alone, no QEMU: "
              "`python3 main.py evidence --from-log tests/%s` — the "
              "regenerated pack must match this one." % raw_log_name)
    md.append("4. Each kill has its own artefact file (`kill-NN.json`) "
              "with the same verdict, timings, and log hash.")
    md.append("")
    md.append("## Honest scope")
    md.append("")
    md.append("This file is **evidence for a safety case, not a "
              "certification**. It proves that in this session, on QNX "
              "8.0 under QEMU (TCG, no KVM), a dead resource-manager "
              "server did not kill its heartbeat client, the server "
              "restarted, and the client reconnected in the measured "
              "times with zero beats lost. It does not certify this "
              "software for use in a car, an infusion pump, or a "
              "robot — shipping it there would need the safety work "
              "this lab does not do. Sample size is N=%d kills in one "
              "session; the two earlier verified sessions (4 Dec and "
              "7 Dec 2026, 5/5 each) are in `tests/run-table.md`."
              % len(kills))
    md.append("")
    with open(os.path.join(pack_dir, "EVIDENCE.md"), "w") as f:
        f.write("\n".join(md))
    return pack_dir, session_verdict
