# SUBMIT-READY — QNX Lifeline Lab (final check 7 Des 2026)

Status: FINAL, repo sudah publik dan terverifikasi 8 Des 2026 10:09 WIB.
Siap submit ke Devpost begitu gerbang submit lulus.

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
