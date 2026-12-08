# Blind-test candidate B — QNX Lifeline Lab (Devpost submission)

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

## Repo contents (key files)

- src/lifeline_server.c, src/lifeline_client.c, src/common.h (native QNX, qcc)
- host/lifeline_lab.py, host/dashboard.py (host tools, Python stdlib)
- main.py (build / test / dashboard), verify.sh (fixed pass criteria)
- tests/run-table.md (all sessions incl. the one failing session, not hidden)
- tests/fault-injection-*.log (raw serial logs, 2 verified sessions)
- README.md (evidence mode: every claim points at a proof file)
- TUTORIAL.md (15-minute codelab)
