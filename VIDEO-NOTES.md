# Demo video — notes (QNX Lifeline Lab)

File: `demo-video.mp4` — **2:15 (135.4 s), 1920×1080, 30 fps, H.264 +
AAC, 4.3 MB**, md5 `5e4dcea309819544dfe1d2ca960b94f2`. Under the 3-minute
Devpost limit. Voiceover: English, female voice (Aria), speed 90, no
burned-in subtitles. Script: `video/voiceover-script.txt`, audio:
`video/voiceover-en.mp3`.

## What is actually live in the video

- **Boot frames (0:29–0:53):** real lines from `qemu-test/boot-final.log`
  (QNX 8.0.0 boot under QEMU 8.2.2), rendered as terminal frames. The
  lines `Hello, QNX!` and `sysname=QNX release=8.0.0` are the real log.
  The log's networking/sshd failure lines are visible in the scroll and
  are NOT hidden — networking is not installed in the guest and is not
  claimed anywhere.
- **Dashboard frames (0:53–2:06):** 65 frames captured from a FRESH live
  session on 04 Dec 2026 11:13–11:14 WIB (`video/capture.py` +
  `video/capture-log.json`, second capture — the dashboard now shows
  the DIAGNOSIS line): the dashboard booted the real QEMU image,
  the page was saved live (`curl /`) and screenshotted via Playwright
  `file://` (the sandboxed Chromium has no loopback network — same
  method as the verified dashboard test). Beat counters climb frame to
  frame; nothing is a mock render.
- **The kill (1:05–1:11):** frames 17–18, server DEAD (red) while the
  client stays ALIVE — BEATING. The capture itself caught only ~1.4 s of
  red state (the watchdog restarts fast), so the two red frames are held
  ~2.9 s each in the video so the moment reads on screen. They are real
  frames, only held longer.
- **Recovery (1:11–1:32):** server ALIVE again, LAST RECONNECT **1127 ms**
  on screen with the amber diagnosis line **"HEALTHY — inside the usual
  live envelope (detection ~500 ms, reconnect ~1.1–1.3 s incl. the ~1 s
  watchdog hold, 0 beats lost)"**, beats keep climbing, lost=0 — the
  numbers of THIS session (detection 502 ms). The champion **210 ms**
  (run 5, build 4ef5bc9, session 04 Dec 2026 10:49 WIB, 5/5 runs) is
  shown next to it, labelled on screen as a verified session, not a
  live claim. The voiceover says both numbers and explains why they
  differ (the dashboard watchdog deliberately holds the red state ~1 s
  so it is visible).

## What the video does NOT claim

No Rovo, no networking, no sshd, no on-call anything — none of those
exist in this entry. No number is quoted without naming which session it
came from. The reconnect clock in the live session includes the watchdog
hold; the champion comes from the hand-driven fault-injection session
(`tests/run-table.md`).

## How it was assembled

`video/capture.py` (live frame capture) → `video/make_cards.py`
(title/problem/numbers/closing cards + boot frames, PIL) →
`video/assemble.py` (ffmpeg concat, 1920×1080, `-shortest` to the
voiceover). Segment boundaries were fitted to the voiceover length
(135.396 s, measured with ffprobe). Thumbnails were spot-checked at
t=67/73/100/130 s (v2): red DEAD, recovered 1127 ms + HEALTHY
diagnosis, numbers card, closing — all correct and readable. (v1 of
the video, 133.5 s, 1128 ms session, is superseded; its notes were the
same except the session numbers.)

## Known limits (honest list)

- The dashboard motion is a ~2 fps frame sequence, not a fluid 30 fps
  screen recording: each Playwright screenshot cycle takes ~0.6 s in
  this VM, so the capture runs at ~1.6 fps. Beat counters and state
  changes are visibly live; the motion is stepped, not smooth.
- The boot segment is static text frames scrolling through the real log,
  not a live terminal recording.
- Voiceover timing is fitted by word-count estimates, not word-level
  timestamps: the kill is spoken within ~4 s of the red frames appearing,
  and the numbers are spoken while the numbers card is on screen.
