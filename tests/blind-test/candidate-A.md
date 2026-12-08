# Blind-test candidate A — QNX Lifeline Lab (Devpost submission)

Project name: QNX Lifeline Lab
Tagline: Server dies. App survives. Reconnect measured in milliseconds.
Category: Developer Tooling & Host Tools
Repo: public GitHub, Apache-2.0, QNX 8.0 + QEMU 8.2.2, Python stdlib host dashboard.
Video: 2:15, PUBLIC YouTube, shows the real run.

## Story (as submitted)

QNX Lifeline Lab is a visible microkernel-isolation lab. A host dashboard
drives two small native QNX 8.0 binaries in QEMU: a resource-manager server
at /dev/lifeline and a heartbeat client using message passing. Press
KILL SERVER and the server panel goes red — but the client stays green and
keeps beating. The server restarts and the client reconnects, with the
reconnect time shown large on screen.

Measured, not claimed: in verified 5-run fault-injection sessions,
all 5 runs passed — 4 Dec 2026 (fastest reconnect 210 ms, run 5) and
again 7 Dec 2026 (fastest reconnect 102 ms, run 1, same build, zero
heartbeats lost, 5 beats after every recovery). The dashboard also
classifies each recovery against the measured envelope (HEALTHY /
SLOWER THAN USUAL). Every number in this story points at a named
session, a raw log, and a run table in the repo.

Who it is for: a safety reviewer checking that one dead process cannot
kill the system, a QNX developer learning resource managers and message
passing, a student. The repo includes a 15-minute codelab (TUTORIAL.md)
that rebuilds the lab from scratch.

Built with: QNX SDP 8.0 (qcc gcc_ntox86_64 12.2.0), QEMU 8.2.2
(-cpu max, 2 CPU, 1 GB, TCG), Python stdlib host dashboard. No
networking in the guest, no AI/ML element — the diagnosis is threshold
rules over measured timings, labelled honestly as such.

## Safety-Case Evidence File (new in this version)

Every kill now ships as a filed artefact, not just a log line. One JSON
file per kill (verdict, detection/reconnect ms, beats lost, SHA-256 of
the raw serial log), session statistics (p50/p99/max over 5 kills), and
a one-page summary a safety reviewer can file — labelled honestly as
evidence for a safety case, not certification.

Fresh session, 8 Dec 2026: 5/5 kills passed — detection p50 502 ms
(max 503 ms), reconnect p50 103 ms (max 204 ms), zero beats lost,
champion kill 3 at 103 ms. The pack regenerates byte-identically from
the raw log alone (`python3 main.py evidence --from-log <log>`, no QEMU
needed), so a reviewer can verify every number without trusting the
author. The one-page summary is in the appendix below.

## Repo contents (key files)

- src/lifeline_server.c, src/lifeline_client.c, src/common.h (native QNX, qcc)
- host/lifeline_lab.py, host/dashboard.py, host/evidence.py (host tools, Python stdlib)
- main.py (build / test / dashboard / evidence), verify.sh (fixed pass criteria)
- tests/run-table.md (all sessions incl. the one failing session, not hidden)
- tests/fault-injection-*.log (raw serial logs, 3 verified sessions)
- evidence/20261208-0542/EVIDENCE.md (one-page summary, session 8 Dec 2026)
- evidence/20261208-0542/evidence.json (session stats + log SHA-256)
- evidence/20261208-0542/kill-01.json … kill-05.json (per-kill artefacts)
- evidence/20261207-1107/, evidence/20261204-1048/ (same pack, earlier sessions)
- README.md (evidence mode: every claim points at a proof file)
- TUTORIAL.md (15-minute codelab incl. generating the Evidence File)

## Appendix — one-page Evidence File summary (session 8 Dec 2026)

Verdict: PASS — 5 kills, build 4ef5bc9. Detection p50 502 ms, p99 503 ms,
max 503 ms. Reconnect p50 103 ms, p99 204 ms, max 204 ms. Champion:
kill 3, 103 ms. Total beats lost: 0. Each kill has its own artefact
file with the same verdict, timings, and raw-log SHA-256. Verification:
recompute sha256sum of the raw log; re-run ./verify.sh 5; or regenerate
the pack from the log alone. Scope, stated in the file: evidence for a
safety case, not a certification; N=5 kills in one session.
