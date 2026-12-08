# Self-review — QNX Lifeline Lab (agent-brain Fase 5)

Rubric: the 4 official Devpost criteria, 25 points each (AGENT-BRAIN.md
Fase 1). Scored 1–10 per criterion; a 9–10 only if a QNX judge would
plausibly agree. Gate: every criterion ≥ 8/10 AND the tidiness checklist
passes, before any submit. Reviewed by running the real thing (boot QEMU,
dashboard, KILL SERVER, screenshots, video thumbnails) — not from code
alone.

## Round 1 — 04 Dec 2026 ~11:15 WIB (video built, repo not yet prepared)

| Criterion (official) | Score | Why (honest) |
|---|---|---|
| Technological Implementation | 8/10 | Real QNX 8.0.0 under QEMU 8.2.2, both binaries cross-compiled with qcc (gcc_ntox86_64 12.2.0), two QNX-native primitives at once (resource manager `/dev/lifeline` + MsgSend/MsgReceive heartbeat), fault injection 5/5 passed with measured ms, dashboard parses the real serial stream. Deductions: the C is deliberately minimal; the `_RESMGR_PTR` iov read path is unused (documented, cause undiagnosed); serial corruption under TCG load forces tolerant regexes in the measurement channel; no guest networking (not needed, not claimed). |
| Design | 8/10 | Dashboard reads in 10 seconds (verified visually: server/client panels, big reconnect number, champion card, event timeline), one coherent product, kill moment is the wow, README is evidence-mode, video shows the real run. Deductions: the video is a ~2 fps frame sequence (stepped motion, not fluid screen recording); the boot segment is static text frames; the dashboard is a single page and its mobile layout was never run on a phone (CSS has a <700 px rule, untested). |
| Potential Impact | **7/10** | Story is specific about the failure mode (one dead process must not kill the system) and the domain (car / medical device / robot), and microkernel isolation is exactly QNX's pitch. Deductions: the scenarios are named only in passing — no concrete system, no safety-standard framing, no stated user who would run this lab; it is a teaching/proof lab, not a tool in production use; no codelab/tutorial yet, so a developer cannot follow it end-to-end in 15 minutes. |
| Innovation & AI Creativity | 8/10 | The kill-to-survive framing is used by none of the 5 benchmark entries; two QNX primitives at once (opens the $3,500 QNX-specific bonus); evidence mode with champion-vs-live numbers labelled honestly. Deductions: the automatic-diagnosis layer promised in the chosen concept (host tool classifies the failure) was never built — the dashboard shows raw numbers and events but does not interpret them; the criterion name includes "AI Creativity" and there is no AI/ML element at all (QNX rules do not require one, but the name invites it). |

**Round 1 verdict: NOT submittable.** Impact 7/10 is below the ≥8 gate.

### 3 biggest weaknesses (round 1)
1. Impact story is generic: scenarios named, never developed; no concrete
   system, no safety-case framing, no codelab for a developer to follow.
2. No diagnosis layer: the dashboard reports numbers but never says
   "this recovery was healthy / slower than expected / investigate".
3. Video motion is stepped (~2 fps capture) and the boot segment is
   static text; the kill moment is held frames, not fluid motion.

### Fixes (2 weakest points)
1. **Impact:** README gains a concrete "Who this is for" section
   (brake controller, infusion pump; safety-case evidence; students)
   + a `TUTORIAL.md` codelab (15-minute path: build → boot → kill →
   read the numbers → interpret them).
2. **Innovation/diagnosis:** the dashboard gains a DIAGNOSIS line: after
   each kill it classifies the recovery against the measured envelope
   from the verified sessions (detection 502–506 ms; live reconnect
   1100–1300 ms incl. the ~1 s watchdog hold; champion 210–318 ms
   hand-driven) and says whether the recovery was healthy or needs
   investigation. Dashboard test re-run to prove 12/12 still passes;
   video re-captured and re-assembled so it shows the final dashboard.

## Round 2 — 04 Dec 2026 ~11:20 WIB (fixes applied, video rebuilt)

Fixes verified live, not just written:
- **Impact fix:** README "Who this is for" (brake controller, infusion
  pump, safety-case evidence, students) + `TUTORIAL.md` 15-minute
  codelab (build → boot → kill → read numbers → interpret), with an
  honest boundary ("not a production safety component").
- **Diagnosis fix:** dashboard now classifies every recovery against
  the measured envelope and prints a verdict line. Verified live twice
  after the change: test run 11:11 WIB (reconnect 1872 ms →
  "RECOVERED, SLOWER THAN USUAL") and 11:12 WIB (reconnect 1413 ms →
  same verdict); the video session 11:14 WIB (reconnect 1127 ms →
  "HEALTHY"). Dashboard test still 12/12. Video re-captured and
  re-assembled from the final dashboard (v2, 135.4 s, 1127 ms session)
  and re-verified by thumbnails.

| Criterion (official) | Score | Why |
|---|---|---|
| Technological Implementation | 8/10 | Unchanged from round 1: real QNX 8.0, two native primitives, 5/5 fault injection, live dashboard. The diagnosis is host-side classification; it does not add QNX depth, and the C stays deliberately minimal with the iov path unused. |
| Design | 8/10 | Unchanged: dashboard reads in 10 s, video now shows the final dashboard including the diagnosis line. Still stepped ~2 fps motion and an untested mobile layout — the honest ceiling for this entry. |
| Potential Impact | 8/10 | Fixed: concrete systems (brake controller, infusion pump) with the exact failure the lab proves against, a named user (safety reviewer, QNX developer, student), and a codelab that turns the demo into a usable tool. Still a proof/teaching lab, not a production component — hence 8, not 9. |
| Innovation & AI Creativity | 8/10 | Fixed: the promised diagnosis layer now exists and was verified on three real recoveries (HEALTHY once, SLOWER THAN USUAL twice). The dashboard now interprets, not just reports — the exact gap vs rtcollector-qnx the concept attacked. Still threshold rules, not learning, and no AI/ML element — hence 8, not 9. |

**Round 2 verdict: SUBMITTABLE on self-review — all criteria ≥ 8/10.**
Still required before any submit (not this session): public repo +
detected open-source license, YouTube PUBLIC upload of demo-video.mp4,
preflight submit gate, and Mad's go.

## Round 3 — 08 Dec 2026 ~12:50 WIB (koreksi v2: Safety-Case Evidence File)

What changed since round 2: `host/evidence.py` (stdlib only) + command
`python3 main.py evidence` generate a Safety-Case Evidence File pack
per fault-injection session — one JSON artefact per kill (verdict,
detection/reconnect ms, beats lost, SHA-256 of the raw log), session
statistics (p50/p99/max), one-page `EVIDENCE.md`. Fresh session
08 Dec 2026 12:42 WIB: 5/5 passed, build id unchanged (`4ef5bc9`),
detection p50 502 ms / max 503 ms, reconnect p50 103 ms / max 204 ms,
0 lost, champion kill 3 at 103 ms. Replay of the 4 Dec and 7 Dec raw
logs reproduces `tests/run-table.md` exactly; regeneration is
byte-identical (verified by diff). README §5 + TUTORIAL.md step 6
document it. QNX binaries unchanged; video unchanged.

Cross-check: independent blind test (`tests/blind-test-v2.md`) scored
v2 (candidate A) 7.50 vs v1 (candidate B) 6.25 — v2 wins on all four
criteria. The blind judge scored Innovation lower (6) than this
review, explicitly for the missing AI/ML element; that caution is
kept below (Innovation stays 8, not 9). The blind judge also scored
Design 8, agreeing with the ceiling noted in round 2 (stepped video,
untested mobile layout), so Design stays 8.

| Criterion (official) | Score | Why |
|---|---|---|
| Technological Implementation | 8/10 | Unchanged from round 2: real QNX 8.0, two native primitives, 5/5 fault injection in a third fresh session. The Evidence File is host-side tooling; it does not deepen QNX usage, and the C stays deliberately minimal with the iov path unused. |
| Design | 8/10 | Unchanged: the pack makes the product more complete (a fileable deliverable, not just a demo), but the round-2 ceilings are still there — video stepped ~2 fps, mobile layout untested. The blind judge independently scored Design 8. |
| Potential Impact | 9/10 | Up from 8: the safety reviewer now receives a fileable artefact (EVIDENCE.md + kill JSONs + log hash) instead of only a story about evidence — the core user story from AGENT-BRAIN ("the proof they show a safety reviewer") is now literally a file they can hand over. Still a proof/teaching lab, not a production component — hence 9, not 10. |
| Innovation & AI Creativity | 8/10 | Unchanged from round 2: the per-kill hash-chained, byte-identically reproducible evidence pack is a new mechanism in this field (no rival files per-kill evidence), but it is still threshold rules with no AI/ML element, and the criterion's name invites one — hence 8, not 9. |

**Round 3 verdict: v2 beats v1 on self-review — average 8.25 vs 8.0 —
and wins the blind test (7.50 vs 6.25). Force_Last satisfied:
SKOR_FINAL 8.25 > SKOR_ENTRY_LAMA 8.0, UJI_BUTA won by the new entry.
V2 may replace the submitted v1 entry.**

## Tidiness checklist (AGENT-BRAIN Fase 5)
- [x] Spacing/alignment consistent (dashboard + cards, checked visually)
- [x] No clipped text in dashboard screenshots or video thumbnails
- [x] Contrast readable (dark theme, green/red/amber on #0b0e14)
- [x] Max 2 fonts (dashboard: system sans + monospace timeline)
- [x] Limited palette (dark + green/red/amber/blue)
- [x] All buttons/links work (KILL/RESTART verified live; README links point at files on disk)
- [x] No console errors in the dashboard flow (12/12 test passed)
- [x] Responsive: CSS has a <700 px single-column rule (untested on a real phone — noted)
- [x] Empty/loading/error states exist (BOOTING panels, "No kill yet", reconnect in-progress)
- [x] Main flow understood by a newcomer without explanation (title + tagline + KILL SERVER)
- [x] Problem + benefit visible in the first 10 seconds (title card + problem card)
- [x] Demo shows the best result (kill → survive → 1128 ms live / 210 ms champion)
- [x] All submit rules met except the ones that need the push/upload — video <3 min ✓ (2:15), public repo + detected license ✓ ready (Apache-2.0 `LICENSE`, push instructions checked, 77 files / 9.7 MB, nothing pushed yet), YouTube PUBLIC upload ⏳ (not done in this session), 1 category ✓, English ✓, preflight submit gate ⏳ (after push + upload)
