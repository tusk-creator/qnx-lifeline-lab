# QNX Lifeline Lab

**The server died. The app didn't.**

A live microkernel-isolation lab for QNX 8.0: a resource-manager server
(`/dev/lifeline`) and a heartbeat client talk over native QNX message
passing inside QEMU. Press **KILL SERVER** on the host dashboard — the
server panel turns red, but the client stays green and keeps beating.
A host watchdog restarts the server and the client reconnects by
itself, in a measured number of milliseconds, with zero beats lost.

Category: **Developer Tooling & Host Tools** (QNX Global Hackathon,
Devpost). Work done 2–4 Dec 2026; submission deadline 16 Dec 2026
02:00 WIB.

> **Evidence mode.** Every claim in this README points at a file you
> can open and check. If a claim has no proof file next to it, treat
> it as unproven. Numbers are always from a recorded run, and the run
> is named.

## What it proves

In a car, a medical device, or a robot, one dead process must not kill
the system. QNX's answer is the microkernel: processes are isolated,
so a dead server can be restarted while its clients keep running. This
lab lets you *watch* that happen in 15 seconds, instead of reading a
claim about it.

## Who this is for

- **A brake controller team.** The service reporting wheel speed dies
  mid-drive. The controller must keep braking while a watchdog restarts
  the service — it cannot wait for a reboot, and it cannot trust a
  claim that "isolation works". This lab is the 15-second proof they
  show a safety reviewer: kill the server on camera, watch the client
  keep beating, read the reconnect time off the screen.
- **An infusion-pump team.** Same shape, higher stakes: the dosing
  service dies, the pump must keep its last safe state and resume
  without losing a beat. The lab's run table (5 runs, 0 beats lost) is
  the shape of evidence a safety case needs — measured, repeated, and
  filed with the raw logs, not a single best run.
- **A developer learning QNX.** The microkernel is QNX's whole pitch,
  but the first time you meet it, it is abstract. The lab makes it
  concrete in one command: press KILL SERVER and see isolation happen.
  The 15-minute path is in [`TUTORIAL.md`](TUTORIAL.md).
- **A student or a judge.** No embedded background needed: the
  dashboard explains itself in 10 seconds, and every number on it
  names the session it came from.

What the lab is NOT: a production safety component. It is a proof and
teaching tool that runs the real primitives on real QNX — the evidence
it produces is real, but shipping it in a car or a pump would need the
safety work this lab does not do.

## How it works

```
QEMU guest (QNX 8.0, x86_64)                Host (Linux)
┌─────────────────────────────────┐          ┌──────────────────────┐
│ lifeline_server (C, qcc)        │          │ dashboard (Python)   │
│  • name_attach("lifeline")      │ MsgSend/ │  • boots QEMU        │
│  • MsgReceive/MsgReply heartbeat│◄────────►│  • parses serial log │
│  • resmgr /dev/lifeline         │ 500 ms   │  • KILL / RESTART    │
│    (io_read: beats/uptime/pid)  │          │  • live panels + ms  │
├─────────────────────────────────┤          └──────────────────────┘
│ lifeline_client (C, qcc)        │
│  • name_open + MsgSend beat     │
│  • death detected → RECONNECTING│
│  • name_open retry 100 ms,      │
│    pending beats re-sent        │
│    (lost = 0 by design)         │
└─────────────────────────────────┘
```

Two QNX-native primitives at once — resource manager **and** message
passing — which is what the $3,500 *Best Use of QNX-specific
Technologies* bonus asks for.

## Evidence — claim by claim

### 1. It really runs on QNX 8.0 in QEMU

- **Claim:** hello world boots on QNX 8.0.0 under QEMU 8.2.2 (TCG,
  `-cpu max -smp 2 -m 1G`, boot < 20 s).
- **Proof:** [`qemu-test/boot-final.log`](qemu-test/boot-final.log)
  — `Hello, QNX!`, `sysname=QNX release=8.0.0`, `pidin info` (17
  processes), interactive shell (`MARKER-DONE`). Full foundation log:
  [`SETUP-LOG.md`](SETUP-LOG.md) §12.
- **Toolchain:** QNX SDP 8.0 (`~/qnx800`, 3.6 GB), `qcc`
  `gcc_ntox86_64 12.2.0` (`cc: no files to process`), target QEMU
  x86_64, image built with official `mkqnximage`
  (`~/qnxvm/output/ifs.bin` 10.9 MB + disk 157 MB).

### 2. Kill the server, the client survives — 5 out of 5 runs

- **Claim:** in every fault-injection run the client detects the dead
  server in ≤ 1000 ms, the server restarts, the client reconnects in
  ≤ 2000 ms, **0 beats lost**, ≥ 5 beats after recovery.
- **Proof:** [`tests/run-table.md`](tests/run-table.md) (all 5 runs of
  the passing session) + raw serial log
  [`tests/fault-injection-20261204-1048.log`](tests/fault-injection-20261204-1048.log)
  (build id `4ef5bc9`, session 04 Dec 2026 10:49 WIB). The earlier
  failing session (build `db13b2d`, 09:49 WIB) is kept in the same
  table — it is not hidden.
- **Champion (fastest reconnect among passing runs): run 5, 210 ms.**
  Detection 502–506 ms, reconnect 210–318 ms across the 5 runs.

### 3. The dashboard is live against real QEMU — not a mock

- **Claim:** the dashboard (`python3 main.py dashboard`) shows the
  real server/client state parsed from the QEMU serial stream; KILL
  SERVER turns the server panel red while the client panel stays
  green; the reconnect number on screen is measured live.
- **Proof:** [`tests/dashboard-test.log`](tests/dashboard-test.log)
  — **12/12 checks passed** (latest run 04 Dec 2026 11:12 WIB).
  Live kills across the dashboard runs: detection **502–545 ms**,
  reconnect **1128–1872 ms**, delayed=1, lost=0 — all inside the
  ≤ 2000 ms criterion. Latest run: detection **502 ms**, reconnect
  **1413 ms**. Screenshots of the real rendered page at each moment
  (saved HTML next to each PNG, same HTML the live browser shows):
  - [`tests/dashboard-before-kill.png`](tests/dashboard-before-kill.png)
    — both panels green, beating.
  - [`tests/dashboard-kill-red.png`](tests/dashboard-kill-red.png)
    — server DEAD (red), client ALIVE — BEATING (green).
  - [`tests/dashboard-recovered.png`](tests/dashboard-recovered.png)
    — both green again, **LAST RECONNECT 1413 ms** on screen (latest
    run, 04 Dec 2026 11:12 WIB), with the diagnosis line under it.
  - Raw serial logs of the dashboard sessions:
    `tests/dashboard-20261204-1056.log`,
    `tests/dashboard-20261204-1057.log`,
    `tests/dashboard-20261204-1058.log`.
  - Test script (criteria written before the first run):
    [`tests/dashboard_test.py`](tests/dashboard_test.py).
- **Why the live number (1128–1872 ms) is slower than the champion
  (210 ms):** the dashboard watchdog deliberately waits ~1 s after
  the client reports the death before restarting the server, so the
  red DEAD state is visible on screen. The reconnect clock includes
  that hold, plus TCG scheduling variance under host load (the 1872 ms
  run). Both numbers are inside the ≤ 2000 ms criterion; the
  champion comes from the hand-driven fault-injection session, the
  live numbers from the dashboard loop. They are labelled as such on
  the dashboard itself.
- **Diagnosis:** after each kill the dashboard classifies the recovery
  against the measured envelope (detection ~500 ms, live reconnect
  usually ~1.1–1.3 s, 0 lost) and prints a verdict — HEALTHY, SLOWER
  THAN USUAL, SLOW DETECTION, SLOW RECOVERY, or UNHEALTHY (beats
  lost). The verdict is a threshold check on recorded runs, not a
  guess; the thresholds are documented in `host/dashboard.py`.

### 4. The resource manager really answers

- **Claim:** `cat /dev/lifeline` returns live status from the server
  (`beats=… uptime=…s pid=…`).
- **Proof:** the dashboard polls it every 10 s and shows the readout
  in the server panel — visible in
  [`tests/dashboard-before-kill.png`](tests/dashboard-before-kill.png)
  (`/dev/lifeline: beats=1 uptime=0s pid=278547`, latest run) and in
  the `resmgr=` field of
  [`tests/dashboard-test.log`](tests/dashboard-test.log); the read
  path itself was verified separately with `readtest`
  (`READTEST data=[beats=5 uptime=2s pid=282642]`, `RESULT n=29 OK`
  — see [`SETUP-LOG.md`](SETUP-LOG.md) §13). A real bug was found and
  fixed here: for `_IO_READ` the reply status must be the byte count,
  not 0 (`MsgReply(rcvid, nbytes, …)`).

## Reproduce it

```bash
# 1. Cross-compile both QNX binaries (needs SDP 8.0 installed)
python3 main.py build

# 2. Full fault-injection verification, 5 runs (rebuilds the QEMU
#    image, boots QEMU, kills the server 5x, writes the run table)
./verify.sh 5

# 3. Live dashboard (boots the existing image, serves the page)
python3 main.py dashboard --port 8765
#    open http://127.0.0.1:8765/ — press KILL SERVER, watch it recover.

# 4. Dashboard test (Playwright; needs the venv python — see below)
~/workspace/emmi/agents/self-improve/venv/bin/python tests/dashboard_test.py

# 5. Safety-Case Evidence File — fresh session + pack (builds the
#    image, boots QEMU, kills the server 5x, writes one JSON artefact
#    per kill + session stats + one-page EVIDENCE.md)
python3 main.py evidence --runs 5
#    pack: evidence/<session>/  (EVIDENCE.md, evidence.json, kill-01..05.json)
#    regenerate the pack from the raw log alone, no QEMU:
python3 main.py evidence --from-log tests/fault-injection-20261208-0542.log
```

Requirements: Linux host, QNX SDP 8.0 + `qcc`, QEMU 8.2.2
(`qemu-system-x86_64`), Python 3.12 (stdlib only for the dashboard;
Playwright only for the screenshot test). No KVM needed (TCG).

## Known limits (honest list)

- **Networking is not installed in the guest image** (`vtnet0 does
  not exist`); `sshd` faults at boot. Neither is needed for this lab,
  and neither is claimed.
- **QEMU serial lines can corrupt under TCG load** (dropped/swapped
  characters when server + client print every 500 ms). The host
  parser uses tolerant token-based regexes; the raw logs are the
  audit source, not the parsed table.
- **The `_RESMGR_PTR` iov read path is not used.** It returned 0 bytes
  for an undiagnosed reason; the working path is an explicit
  `MsgReply` with the byte count as status (see §13). Do not treat
  the iov path as fixed — it is documented, not used.
- **Dashboard screenshots are saved renders.** The sandboxed Chromium
  in this VM has no network (not even loopback), so the test saves
  the live-rendered page (`curl /`) and screenshots the saved file
  via `file://`. It is the same HTML the live browser shows, with the
  same state, captured from the real QEMU session — not a mock page.
- **Session 1 of fault injection failed** (build `db13b2d`): one run
  detected death in 1395 ms (TCG scheduling starvation under host
  load) and one run was misread by a strict regex. Both causes are
  documented in [`SETUP-LOG.md`](SETUP-LOG.md) §13 and
  [`tests/run-table.md`](tests/run-table.md); the passing session is
  build `4ef5bc9`.

### 5. The Safety-Case Evidence File — every kill ships as a filed artefact

- **Claim:** each fault-injection kill produces its own evidence
  artefact (verdict, detection/reconnect ms, beats lost, SHA-256 of
  the raw log), plus session statistics (p50/p99/max over N kills)
  and a one-page summary a safety reviewer can file.
- **Proof:** [`evidence/20261208-0542/EVIDENCE.md`](evidence/20261208-0542/EVIDENCE.md)
  (one-page summary) +
  [`evidence/20261208-0542/evidence.json`](evidence/20261208-0542/evidence.json)
  (session stats + log hash) +
  [`evidence/20261208-0542/kill-01.json`](evidence/20261208-0542/kill-01.json)
  … `kill-05.json` (one artefact per kill). Same pack for the two
  earlier sessions:
  [`evidence/20261207-1107/`](evidence/20261207-1107/),
  [`evidence/20261204-1048/`](evidence/20261204-1048/).
- **Fresh session, 08 Dec 2026 12:42 WIB: 5/5 kills passed** — build
  `4ef5bc9` (same build as the two earlier sessions), detection p50
  **502 ms** (max 503 ms), reconnect p50 **103 ms** (max 204 ms),
  **0 beats lost**, champion kill 3 at **103 ms**. Raw log:
  [`tests/fault-injection-20261208-0542.log`](tests/fault-injection-20261208-0542.log)
  (SHA-256 in `evidence.json` — recompute it with `sha256sum`).
- **Regenerate it yourself, no QEMU needed:**
  `python3 main.py evidence --from-log tests/fault-injection-20261208-0542.log`
  re-parses the raw log and produces a byte-identical pack (verified:
  two regenerations diffed clean). A new live session + pack:
  `python3 main.py evidence --runs 5`.
- **Honest scope:** this is evidence *for* a safety case, not a
  certification. It proves the lab behaved as measured in this
  session; it does not certify the software for a car, a pump, or a
  robot. Sample size is N=5 kills per session; nothing was
  cherry-picked — every kill of the session is in the pack, pass or
  fail, and a session passes only if every kill passes.

## AI disclosure

Built with AI coding assistance (Muse) under human direction; all
numbers above are from real QEMU runs, and the code was verified by
running it, not by reading it. QNX rules have no AI ban (criterion 4
is literally "Innovation & AI Creativity").

## License

Copyright 2026 Ahmad Mardadi

Licensed under the Apache License, Version 2.0 (the "License"); you
may not use this project except in compliance with the License. You
may obtain a copy of the License at
http://www.apache.org/licenses/LICENSE-2.0. The full license text is
in the `LICENSE` file in this repository.

## Status

Dashboard + README + tutorial + demo video done (04 Dec 2026).
Self-review round 2: all four official criteria ≥ 8/10
(`SELF-REVIEW.md`). Repo prepared for publication (Apache-2.0 license,
`.gitignore`, push instructions in `PUSH-INSTRUCTIONS.md`) — not yet
pushed. Still to do, in order: push the public repo, upload the demo
video to YouTube (PUBLIC), preflight submit gate — submit only after
that gate passes and Mad says go.

## Status v2 — Safety-Case Evidence File (08 Dec 2026)

Entry SUBMITTED to Devpost 08 Dec 2026 11:40 WIB
(`https://devpost.com/software/qnx-lifeline-lab`). Correction v2 adds
the Safety-Case Evidence File (`host/evidence.py` + `evidence/` packs
for three verified sessions, fresh session 08 Dec 12:42 WIB 5/5 with
reconnect p50 103 ms, max 204 ms, 0 lost). Self-review round 3 in
`SELF-REVIEW.md`; blind test in `tests/blind-test-v2.md`. Devpost
project update (story + Evidence File link) pending after preflight
submit passes for v2.
