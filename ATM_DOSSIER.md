# QNX Global Hackathon 2026 — ATM Dossier

Ditulis 4 Des 2026 dari riset terverifikasi (`~/workspace/emmi/devpost-qnx-research.md`,
`~/workspace/emmi/entries/qnx/AGENT-BRAIN.md`) + bukti fondasi di disk.
Bukan dossier make.fun — dossier ini khusus arena QNX/Devpost.

## Arena

- Nama: QNX Global Hackathon, platform Devpost — https://qnx.devpost.com/
- Hadiah total $50.000, Grand Prize $10.000; bonus Best Use of QNX-specific
  Technologies $3.500, Best Codelab/Tutorial $3.500 (1 Overall + 1 Bonus +
  Community Choice bisa ditumpuk).
- Deadline: Rab 16 Des 2026 02:00 WIB (15 Des 2026 14:00 ET).
- Syarat submit: repo PUBLIK + lisensi open-source terdeteksi, deskripsi teks,
  video demo <3 menit PUBLIC di YouTube yang menunjukkan proyek jalan di QNX,
  build+run instructions (versi QNX, target QEMU/hardware, toolchain),
  tepat 1 dari 5 kategori.
- Kategori entry ini: Developer Tooling & Host Tools.
- Indonesia BOLEH ikut (tidak ada di daftar eksklusi). Usia 18+, tim boleh.
- Aturan AI: TIDAK ADA klausul larangan AI di rules resmi; kriteria juri #4
  bernama "Innovation & AI Creativity". Pemakaian AI tool tetap di-disclose
  di deskripsi.
- Juri: 4 kriteria bobot sama (25/25/25/25) — Technological Implementation,
  Design, Potential Impact, Innovation & AI Creativity. Ada Stage One
  pass/fail dulu (cocok tema + memakai API/SDK yang diminta).
- JENIS_LOMBA: JURI (tidak ada papan skor angka — SKOR_PERINGKAT5 N/A).

## Top 5 benchmark (entry terkuat yang dibedah)

1. **qnx-porter** — porting 57 library + 1.332/1.366 tes lolos di QNX.
   Kelemahan: CLI-only, tanpa UX visual; juri non-embedded sulit menilai
   dalam 10 detik.
2. **MD-Confirm-RTOS** — attestation + Merkle journal, 7 binary native.
   Kelemahan: sebagian klaim diakui belum terukur; frame sintetis; tidak ada
   antarmuka yang menjelaskan apa yang terjadi.
3. **rtcollector-qnx** — telemetry jalan di Pi 4 + QEMU.
   Kelemahan: metrik mentah tanpa interpretasi ("ini bahaya / ini normal");
   tanpa diagnosis, tanpa visualisasi yang bercerita.
4. **Shadow Lap** — 5 proses + 7 skenario, mode shadow otomotif.
   Kelemahan: log-only, tidak ada UI live; data sintetis; demo sulit dipahami
   tanpa latar otomotif.
5. **QNX SensorHub** — resource manager sensor virtual, IFS terverifikasi
   boot QEMU 8.2.2.
   Kelemahan: satu fungsi, tanpa visualisasi, tanpa cerita dampak.

Pola umum semua 5: bukti eksekusi nyata di QNX 8.0/QEMU + primitif
QNX-native (resource manager, message passing, kernel trace, isolasi
multi-proses). Kelemahan bersama: Design/UX — tidak ada satu pun yang punya
dashboard/host UI yang membuat juri mengerti dalam 10 detik.

## Konsep terpilih — QNX Lifeline Lab

Host dashboard + 2 binary QNX native kecil di QEMU: server resource-manager
(`/dev/lifeline`) + client heartbeat via message passing. Momen wow: presenter
tekan KILL SERVER — server merah, client tetap hijau dan terus berdetak,
server restart, client reconnect dalam X ms terukur. Menyerang kelemahan
Design semua benchmark + menarget bonus QNX-specific Technologies (dua
primitif QNX-spesifik sekaligus). Detail penuh: AGENT-BRAIN.md Fase 3.

## Bukti fondasi (sudah di disk, terverifikasi 4 Des 2026)

- SDP 8.0 ter-install di `~/qnx800` (3,6 GB), toolchain `qcc` terverifikasi
  (`cc: no files to process`, gcc_ntox86_64 12.2.0).
- Hello world BOOT di QEMU 8.2.2 (TCG, `-cpu max -smp 2 -m 1G`, boot <20 dtk):
  bukti `~/workspace/emmi/entries/qnx/qemu-test/boot-final.log` — "Hello, QNX!",
  `sysname=QNX release=8.0.0`, `pidin info` 17 proses, shell interaktif.
- Image resmi `mkqnximage` di `~/qnxvm/output/` (ifs.bin 10,9 MB + disk 157 MB).
- Lisensi myQNX: QNX SDP 8.0 Perpetual Developer Non-Commercial, status
  Deployed + Activated di QSC.
- Kill rule 3 hari TIDAK terpicu (hello world boot 4 Des ~15:00 WIB).
- Log lengkap: `~/workspace/emmi/entries/qnx/SETUP-LOG.md` §12.

## Aset gudang yang dipakai

Lihat `~/workspace/ASET_GUDANG.md` — pola yang relevan: Playwright (verifikasi
dashboard lokal), tailwindcss + motion (frontend dashboard), skills (pola
teks), self-improving-agent + claude-self-improve (pola review). Tidak ada
aset yang dieksekusi tanpa izin Mad.
