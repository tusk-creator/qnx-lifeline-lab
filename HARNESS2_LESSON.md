# HARNESS2_LESSON — QNX Lifeline Lab

Pelajaran berbasis bukti dari siklus build entry ini (Propose-Probe-Compose),
ditulis dari catatan yang sudah ada, bukan karangan. Tiap pelajaran menunjuk
bukti di disk.

## 1. Tulis kriteria lulus SEBELUM run pertama, jangan diubah sesudah gagal
- Propose: sebelum sesi fault-injection pertama, kriteria ditulis: deteksi
  ≤1000 ms, reconnect ≤2000 ms, lost=0, ≥5 beat pasca-pulih, 5/5 run harus lulus.
- Probe: sesi 1 GAGAL (deteksi 1395 ms di run 1, run 4 lapor FAIL palsu,
  `cat /dev/lifeline` 0 byte).
- Compose: kriteria TIDAK diubah; yang diperbaiki adalah kodenya (lihat #2, #3).
  Sesi 2: 5/5 LULUS, champion reconnect 210 ms (run 5).
- Bukti: `tests/run-table.md`, `tests/fault-injection-20261204-1048.log`,
  `SETUP-LOG.md` §13.

## 2. Balasan `_IO_READ` QNX harus berisi jumlah byte, bukan 0
- Propose: resource manager `/dev/lifeline` membalas read dengan status 0.
- Probe: `cat /dev/lifeline` mengembalikan 0 byte; probe `readtest` membuktikan
  jalur iov (`_RESMGR_PTR`) tidak terpakai dan penyebab pastinya tidak teridentifikasi.
- Compose: `MsgReply(ctp->rcvid, nbytes, buf + off, nbytes)`; terbukti oleh
  `readtest` (`READTEST data=[beats=5 uptime=2s pid=282642]`, `RESULT n=29 OK`).
  Jalur iov tetap tidak terpakai — dicatat jujur di komentar kode, bukan disembunyikan.
- Bukti: `src/lifeline_server.c`, `src/readtest.c`, `SETUP-LOG.md` §13.

## 3. Kanal ukur harus tahan terhadap korupsi, bukan diasumsikan bersih
- Propose: ukur reconnect dari aliran serial QEMU.
- Probe: sesi 1 menunjukkan baris serial rusak (FIFO overrun di TCG) dan
  run 4 FAIL palsu karena kanal ukur, bukan karena entry.
- Compose: server hanya mencetak BEAT tiap beat ke-10; regex host mentoleransi
  token dengan `t_ms` opsional + fallback jam host.
- Bukti: `tests/run-table.md`, `host/lifeline_lab.py`, `SETUP-LOG.md` §13.

## 4. Angka yang berbeda harus dijelaskan, bukan disamakan
- Fakta: reconnect champion fault-injection 210 ms; reconnect live dashboard
  1219–1223 ms. Keduanya dalam kriteria ≤2000 ms.
- Sebab: watchdog dashboard sengaja menahan ~1 detik supaya keadaan DEAD
  (panel merah) sempat terbaca. Keduanya dicatat apa adanya di dashboard,
  README, dan SETUP-LOG — bukan dipilih yang paling bagus saja.
- Bukti: `tests/dashboard-test.log` (12/12), `README.md`, `SETUP-LOG.md` §14.

## 5. Perangkap lisensi dan boot QNX yang sudah terbukti
- Lisensi myQNX harus di-accept DAN di-deploy; accept saja tidak cukup.
  Serial number BUKAN activation key (key asli ada di panel detail License
  Manager / sertifikat PDF).
- QEMU: `-cpu max` WAJIB (CPU default `qemu64` macet diam-diam tanpa output).
  Networking tidak terpasang dan sshd fault saat boot — keduanya tidak
  memengaruhi bukti dan dicatat sebagai batasan jujur.
- Bukti: `SETUP-LOG.md` §9–§12, `qemu-test/boot-final.log`.

## 6. Lingkungan uji sandboxed mengubah cara bukti diambil
- Fakta: Chromium sandboxed di VM ini tidak punya network termasuk loopback,
  jadi `page.goto(http://127.0.0.1:8765/)` selalu gagal walau dashboard hidup.
- Compose: dashboard me-render state live ke HTML di sisi server
  (`render_page()`); screenshot diambil dari file hasil simpan via `file://`,
  dan itu dilabeli jujur sebagai saved render, bukan live capture.
- Bukti: `host/dashboard.py`, `tests/dashboard_test.py` (12/12, tiga run),
  `SETUP-LOG.md` §14.

## 7. Self-review dua putaran dengan perbaikan yang diverifikasi live
- Putaran 1: Implementation 8, Design 8, Impact 7 (di bawah gerbang),
  Innovation 8. Perbaikan: README tambah "Who this is for" + `TUTORIAL.md`
  codelab 15 menit (Impact); dashboard tambah baris DIAGNOSIS yang
  mengklasifikasi tiap recovery terhadap envelope terukur (Innovation),
  terbukti pada 3 recovery nyata (1127 ms HEALTHY; 1413 dan 1872 ms
  SLOWER THAN USUAL).
- Putaran 2: 8/8/8/8 — lulus gerbang. Video direkam ulang (v2) dari
  dashboard final. Kelemahan sisa dicatat jujur: gerakan video stepped
  (~2 fps), layout mobile belum dites di HP nyata, diagnosis aturan
  threshold bukan ML.
- Bukti: `SELF-REVIEW.md`, `VIDEO-NOTES.md`, `TUTORIAL.md`.

## 8. Blocker repo: satu akun mati bisa menahan entry yang sudah selesai
- Entry selesai dan terverifikasi (core 5/5, dashboard 12/12, video 2:15,
  self-review 8/8/8/8), tapi tidak bisa submit tanpa repo publik.
  Akun GitHub tusk-digital-id suspended (403 + 404, 5 Des); pindah GitLab
  mentok di aturan password (3x), lalu di verifikasi telepon yang GitLab
  nyatakan tidak tersedia (6 Des 23:38 WIB, minta kartu kredit).
- Pelajaran: jalur repo harus dipastikan SEBELUM build selesai, bukan sesudah;
  dan tiap blocker ditulis di PREFLIGHT.md dengan tanggal + bukti, bukan
  dibiarkan tanpa jejak.
- Bukti: `PREFLIGHT.md` (bagian BLOCKER), `SETUP-LOG.md` §16,
  `PUSH-INSTRUCTIONS.md`, commit lokal `5aa9e01`.
