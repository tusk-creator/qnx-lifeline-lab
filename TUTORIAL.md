# Tutorial — prove microkernel isolation in 15 minutes

You will build two small native QNX programs, boot them in QEMU, kill
the server in front of your own eyes, and read the reconnect time off
the screen. No embedded experience needed; every step prints what it
is doing, and every number you see names the run it came from.

**You need:** Linux, QNX SDP 8.0 + `qcc`, QEMU 8.2.2
(`qemu-system-x86_64`), Python 3.12. No KVM. About 15 minutes, most of
it waiting for QEMU to boot.

## 1. Build (2 minutes)

```bash
python3 main.py build
```

This cross-compiles two C programs with `qcc -Vgcc_ntox86_64`:

- `lifeline_server` — a resource manager. It registers the name
  `lifeline`, answers heartbeats with `MsgReceive`/`MsgReply`, and
  serves `/dev/lifeline` (`cat` it and you get live
  `beats=… uptime=…s pid=…`).
- `lifeline_client` — it opens `lifeline`, sends a heartbeat every
  500 ms, and if the server dies it reconnects by itself, re-sending
  any beat that was in flight (lost = 0 by design).

## 2. Boot and watch it beat (2 minutes)

```bash
python3 main.py dashboard
# open http://127.0.0.1:8765/
```

QEMU boots QNX 8.0 (under 20 seconds). Two panels go green: SERVER
ALIVE, CLIENT ALIVE — BEATING. The heartbeat round-trip bar at the
bottom fills in as beats arrive. The orange card on the right is the
champion from the verified session (run 5, 210 ms) — a recorded result,
labelled as such, not a live claim.

## 3. Kill the server (15 seconds)

Press **KILL SERVER**. Watch three things happen in order:

1. The server panel turns red: DEAD.
2. The client panel **stays green** and keeps beating — the client
   survived the death of the server it talks to. That is microkernel
   isolation, visible.
3. A watchdog restarts the server (~1 second hold, so the red state is
   visible), the client reconnects by itself, and LAST RECONNECT shows
   the measured time — usually about **1100–1300 ms** in a dashboard
   session (the clock includes the deliberate 1-second hold); under
   host load it has been seen up to ~1900 ms, still inside the
   2000 ms criterion.

## 4. Read the numbers — and what they mean

- **Detection ~500 ms.** The client notices the dead server on its
  next heartbeat check. In every verified run it was 502–506 ms.
- **Reconnect ~1100–1300 ms live, up to ~1900 ms under host load.** In the hand-driven
  fault-injection session (no watchdog hold) the same reconnect took
  **210–318 ms**; the fastest, run 5, was **210 ms**. The two numbers
  differ because the dashboard deliberately waits ~1 s before
  restarting, so you can see the red state. Both are inside the
  ≤ 2000 ms criterion, and both are labelled with their session.
- **Lost = 0.** No heartbeat was dropped in any passing run. Delayed
  beats (re-sent after reconnect) are counted separately and shown.
- **Diagnosis.** After each kill the dashboard classifies the recovery
  against the measured envelope: healthy (detection ~500 ms,
  reconnect inside the live envelope, 0 lost), slow, or unhealthy
  (beats lost). It is a verdict from measured thresholds, not a guess.

## 5. Prove it five times (5 minutes)

```bash
./verify.sh 5
```

This rebuilds the image, boots QEMU, and kills the server five times,
writing every run to `tests/run-table.md` with the raw serial log next
to it. A session only passes if **all five runs** meet the criteria
(detection ≤ 1000 ms, reconnect ≤ 2000 ms, 0 lost, ≥ 5 beats after
recovery). The failing first session is kept in the same table — it is
not hidden.

## 6. File the evidence (5 minutes)

```bash
python3 main.py evidence --runs 5
```

This runs a fresh fault-injection session and writes the Safety-Case
Evidence File pack to `evidence/<session>/`: one JSON artefact per
kill (`kill-01.json` … `kill-05.json` — verdict, detection/reconnect
ms, beats lost, SHA-256 of the raw log), `evidence.json` (session
statistics: p50/p99/max), and a one-page `EVIDENCE.md` a safety
reviewer can file. Verify it without trusting the author:
`sha256sum tests/fault-injection-<session>.log` must equal the hash in
`evidence.json`, and `python3 main.py evidence --from-log <log>`
regenerates the pack byte-identically with no QEMU. The file is
evidence *for* a safety case, not a certification — it says so on the
page.

## What you just proved

A dead server did not kill its client, a watchdog brought the server
back, and the client reconnected by itself in a measured time with
zero beats lost. That is the property a brake controller or an
infusion pump is bought for — and you watched it happen instead of
taking it on trust.

## If something looks wrong

- **Reconnect much slower than ~1300 ms live?** The guest runs under
  TCG (no KVM); a busy host starves the guest scheduler. The first
  verification session ever run here failed exactly this way (detection
  1395 ms) — close other heavy programs and re-run.
- **`cat /dev/lifeline` empty?** That was a real bug in this project
  (fixed): for `_IO_READ` the reply status must be the byte count, not
  0. See `SETUP-LOG.md` §13.
- **Numbers differ from the README?** They should — every session
  measures again. What must hold are the criteria (≤ 1000 ms
  detection, ≤ 2000 ms reconnect, 0 lost), not the exact milliseconds.
