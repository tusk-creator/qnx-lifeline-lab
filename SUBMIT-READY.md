# SUBMIT-READY — QNX Lifeline Lab (final check 7 Des 2026)

Status: FINAL, repo sudah publik dan terverifikasi 8 Des 2026 10:09 WIB.
Siap submit ke Devpost begitu gerbang submit lulus.

Status v2 (8 Des 2026): entry SUBMITTED 11:40 WIB; koreksi v2 Safety-Case
Evidence File selesai dibangun + terverifikasi (lihat checklist bawah);
tinggal push + update proyek Devpost setelah preflight submit v2 lulus.

## Yang sudah siap
- Kode: commit lokal `5aa9e01` (78 file), QNX 8.0, dua primitif native
  (resource manager `/dev/lifeline` + heartbeat MsgSend/MsgReceive).
- Bukti: fault-injection 5/5 LOLOS dua sesi terverifikasi — sesi 4 Des 10:49 WIB
  (champion run 5 reconnect 210 ms) DAN sesi ulang 7 Des 11:08 WIB
  (5/5 lolos, champion run 1 reconnect 102 ms, deteksi ~501 ms, hilang 0,
  5 beat pasca-pulih tiap run, build id sama 4ef5bc9 — kode tidak berubah);
  dashboard test 12/12 lolos tiga run beruntun (4 Des), tes ulang 7 Des
  sedang jalan.
- Video: `demo-video.mp4`, 2:15 (135,4 detik), 1920x1080, PUBLIC di
  YouTube: https://youtu.be/asb4-59Gxwg
- README Mode Bukti (Inggris) + TUTORIAL.md codelab 15 menit.
- LICENSE Apache 2.0 di root repo (terdeteksi GitHub/GitLab di About).
- Self-review putaran 2: 8/8/8/8 — lihat `RUBRIK_FINAL.md`.
- PREFLIGHT.md: field submit sudah diisi jujur (SKOR_FINAL 8.0 =
  rata-rata rubrik, lomba juri). BLOCKER repo RESOLVED 8 Des 10:09 WIB
  (lihat di bawah).

## Repo — SUDAH PUBLIK (8 Des 2026 10:09 WIB)
- Akun GitHub baru tusk-creator (email tuskdigital235@gmail.com).
  Repo publik https://github.com/tusk-creator/qnx-lifeline-lab —
  push commit c1222c6 berhasil, terverifikasi via API GitHub:
  publik, lisensi Apache-2.0 terdeteksi, README + LICENSE 200.
- Jalur GitLab tidak jadi dipakai.
- Sisa sebelum submit: edit deskripsi video YouTube (ganti link GitHub
  mati dengan URL repo baru), lalu submit ke Devpost.
- Fitur lompatan Safety-Case Evidence File (dari ricek 6 Des):
  DITAHAN — keputusan Mad: submit dulu atau bangun lompatan dulu.

## Teks submit Devpost (final, Inggris)

Project name: QNX Lifeline Lab

Tagline: Server dies. App survives. Reconnect measured in milliseconds.

Category: Developer Tooling & Host Tools

Bonuses: Best Codelab / Tutorial, Best Use of QNX-specific Technologies

Repo URL: https://github.com/tusk-creator/qnx-lifeline-lab

Video URL: https://youtu.be/asb4-59Gxwg

Story (ringkas — versi lengkap mengikuti README Mode Bukti):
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

## Teks update Devpost v2 — Safety-Case Evidence File (8 Des 2026)

Tambahkan paragraf ini ke Story (setelah paragraf "Measured, not
claimed"), dan tautkan file-nya di repo:

Safety-Case Evidence File (new in v2): every kill now ships as a filed
artefact, not just a log line. One JSON file per kill (verdict,
detection/reconnect ms, beats lost, SHA-256 of the raw serial log),
session statistics (p50/p99/max over 5 kills), and a one-page summary a
safety reviewer can file — labelled honestly as evidence for a safety
case, not certification. Fresh session 8 Dec 2026: 5/5 kills passed —
detection p50 502 ms (max 503 ms), reconnect p50 103 ms (max 204 ms),
zero beats lost, champion kill 3 at 103 ms. The pack regenerates
byte-identically from the raw log alone
(`python3 main.py evidence --from-log <log>`, no QEMU needed), so a
reviewer can verify every number without trusting the author.

File-nya di repo:
- https://github.com/tusk-creator/qnx-lifeline-lab/blob/main/evidence/20261208-0542/EVIDENCE.md
- https://github.com/tusk-creator/qnx-lifeline-lab/blob/main/evidence/20261208-0542/evidence.json
- https://github.com/tusk-creator/qnx-lifeline-lab/blob/main/evidence/20261208-0542/kill-01.json (+ kill-02..05.json)
- https://github.com/tusk-creator/qnx-lifeline-lab/blob/main/host/evidence.py

## Checklist submit (centang saat dikirim)
- [x] Video PUBLIC <3 menit (2:15)
- [x] README + build/run instructions (QNX 8.0, QEMU, toolchain)
- [x] LICENSE Apache 2.0
- [x] Kategori: Developer Tooling & Host Tools
- [x] Self-review 8/8/8/8
- [x] Repo publik + lisensi terdeteksi (tusk-creator/qnx-lifeline-lab, Apache-2.0, verified 8 Des 10:09 WIB)
- [x] Deskripsi YouTube diperbarui ke URL GitHub baru (verified 8 Des 10:45 WIB, link lama tidak ada lagi di halaman video)
- [x] Preflight submit LULUS (8 Des 10:11 WIB)
- [x] Submit + verifikasi SUBMITTED di halaman Devpost (verified 8 Des 11:40 WIB, 5/5 langkah, Mad isi 3 jawaban terakhir sendiri di HP: Very likely / A lot / centang umur)
- [x] Koreksi v2 Safety-Case Evidence File: generator + pack 3 sesi (segar 8 Des 12:42 WIB 5/5, deteksi p50 502/maks 503, reconnect p50 103/maks 204, hilang 0, champion kill 3 @ 103 ms), replay reproduksi run-table persis, regenerasi identik byte demi byte, unit test 31 cek lolos
- [x] Uji buta v2 dimenangkan entri baru: 7.50 vs 6.25 (`tests/blind-test-v2.md`, hakim independen, kandidat A=v2)
- [x] Self-review putaran 3: 8/8/9/8, rata-rata 8.25 > 8.0 entry lama (Force_Last)
- [x] Preflight build + submit v2 LULUS (lihat output di laporan)
- [x] Push v2 ke repo tusk-creator + verifikasi publik via API (commit e5119b5, 38 file, verified 8 Des 12:48 WIB: publik, Apache-2.0, HEAD e5119b5, semua file kunci 200)
- [ ] Update proyek Devpost (tambah paragraf Evidence File ke Story + tautkan file repo) + verifikasi SUBMITTED ulang di halaman proyek — BUTUH BROWSER (teks update ada di atas, di "Teks update Devpost v2")
