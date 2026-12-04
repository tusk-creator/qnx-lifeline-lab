# REPO-MAP — QNX Lifeline Lab (1 halaman)

Entry: `~/workspace/emmi/entries/qnx/` — QNX Global Hackathon, kategori
Developer Tooling & Host Tools. Fondasi (SDP 8.0 + QEMU hello world) sudah
di `qemu-test/` + `~/qnxvm/` (lihat SETUP-LOG.md §12).

## File C (sisi QNX, cross-compile `qcc -Vgcc_ntox86_64`)

| File | Fungsi kunci |
|---|---|
| `src/common.h` | Protokol bersama: nama channel `lifeline`, path `/dev/lifeline`, struct heartbeat req/reply, interval + timeout. |
| `src/lifeline_server.c` | Thread heartbeat: `name_attach("lifeline")` + loop `MsgReceive`/`MsgReply`. Thread resmgr: `dispatch_create` + `resmgr_attach("/dev/lifeline")` + `io_read` status (`beats=… uptime=…s pid=…`). Hitung beats + uptime (mutex). |
| `src/lifeline_client.c` | `name_open("lifeline")` + loop `MsgSend` heartbeat tiap 500 ms. Mati terdeteksi → status RECONNECTING → `name_open` ulang tiap 100 ms → kirim ulang beat yang tertunda (lost = 0, delayed tercatat). Cetak baris `LIFELINE …` yang bisa di-parse host tool. |

## File host (Linux, Python stdlib saja)

| File | Fungsi kunci |
|---|---|
| `main.py` | Entry root: `python3 main.py [build\|test\|dashboard]` → panggil `host/lifeline_lab.py`. |
| `host/lifeline_lab.py` | `build()` qcc kedua binary; `image()` update snippet mkqnximage + `mkqnximage --build`; `boot()` QEMU `-cpu max -smp 2 -m 1G -serial stdio`; `fault_injection(n)` kill server via `slay`, restart via serial, parse log, hitung ms; `report()` tabel run + assert. Perintah `dashboard` diteruskan ke `host/dashboard.py`. |
| `host/dashboard.py` | Dashboard live (stdlib saja): boot QEMU, parse serial ke state, sajikan halaman + `GET /api/state` + `POST /api/kill|restart|shutdown`. Panel server merah saat KILL, client tetap hijau; angka reconnect besar; kartu champion (run 5, 210 ms, build 4ef5bc9) berlabel "verified, not a live claim". **Diagnosis:** tiap recovery diklasifikasi terhadap envelope terukur (HEALTHY / SLOWER THAN USUAL / SLOW DETECTION / SLOW RECOVERY / UNHEALTHY) dan ditampilkan di bawah angka reconnect. State live di-render ke HTML server-side (`render_page()`) supaya salinan halaman tetap menunjukkan state saat capture. |
| `README.md` | README Mode Bukti (Inggris): klaim per klaim + bukti yang bisa diklik, cara reproduce, known limits yang jujur, AI disclosure, bagian "Who this is for" (brake controller, infusion pump, safety-case, students), License Apache-2.0. |
| `TUTORIAL.md` | Codelab 15 menit: build → boot → kill → baca angka → interpretasi, + troubleshooting jujur. |
| `VIDEO-NOTES.md` | Catatan video demo (durasi, apa yang live, apa yang tidak diklaim, known limits). |
| `SELF-REVIEW.md` | Self-review 2 ronde terhadap 4 kriteria resmi (ronde 1: Impact 7/10 → diperbaiki; ronde 2: semua ≥ 8/10) + checklist kerapihan. |
| `LICENSE` | Apache License 2.0 (Copyright 2026 Ahmad Mardadi) — identik dengan repo Sela; GitHub mendeteksi Apache-2.0 di About. |
| `PUSH-INSTRUCTIONS.md` | Langkah push ke `tusk-digital-id/qnx-lifeline-lab` (belum di-push) + verifikasi About/license. |
| `demo-video.mp4` | Video demo v2: 2:15 (135.4 s), 1920×1080, voiceover Inggris suara perempuan (Aria), sesi live 1127 ms + champion 210 ms. Dibangun `video/capture.py` + `video/make_cards.py` + `video/assemble.py`; log sesi `video/capture-log.json`. |
| `video/` | `capture.py` (rekam frame live dashboard), `make_cards.py` (kartu + frame boot dari log asli), `assemble.py` (ffmpeg), `capture-log.json` (state per frame sesi video), `voiceover-en.mp3` + `voiceover-script.txt` (skrip + audio narasi). |
| `tests/dashboard_test.py` | Uji dashboard Playwright (12 cek, kriteria ditulis sebelum run pertama): boot live → KILL → server merah/client hijau → reconnect ≤2000 ms + lost 0 → ≥5 beat pasca-pulih. Screenshot dari halaman live yang disimpan (Chromium sandbox tidak punya loopback). |
| `verify.sh` | Wrapper: `build → boot → heartbeat(10) → kill → recover → assert`, 5 run. Kriteria lolos tertulis di header file ini — jangan diubah setelah run gagal. |
| `tests/run-table.md` | Tabel baku tiap run (format REVIEW-POLA Temuan 2) + aturan champion. |

## File bukti / log

| File | Isi |
|---|---|
| `qemu-test/boot-final.log` | Bukti fondasi hello world (sudah ada, jangan timpa). |
| `tests/fault-injection-<tanggal>.log` | Log serial mentah tiap sesi uji (satu file per sesi). |
| `tests/dashboard-test.log` | Log uji dashboard (12/12 cek; run terakhir 04 Des 2026 10:59 WIB: deteksi 504 ms, reconnect 1219 ms, delayed=1, lost=0). |
| `tests/dashboard-*.{png,html}` | Screenshot + HTML tersimpan dashboard di 3 momen (before-kill / kill-red / recovered) — HTML yang sama dengan yang dilihat browser live, dari sesi QEMU yang sama. |
| `tests/dashboard-*.log` | Log serial mentah tiap sesi dashboard. |
| `SETUP-LOG.md` §13 | Catatan kemajuan build inti (di repo ini, bukan file terpisah). |
| `SETUP-LOG.md` §14 | Catatan fase dashboard + README (04 Des 2026 ~11:00 WIB). |

## Alur kerja satu sesi

`verify.sh` → qcc build → mkqnximage rebuild → QEMU boot → tunggu 10 beat →
5x (slay server → client deteksi → restart server → reconnect → 5 beat pasca
pulih) → tabel run + assert → log mentah tersimpan. Dashboard: `python3
main.py dashboard` → boot image → buka http://127.0.0.1:8765/ → KILL SERVER
→ saksikan pulih. Uji dashboard: `venv/bin/python tests/dashboard_test.py`
(12 cek, screenshot dari halaman live yang disimpan — Chromium sandbox
tidak punya loopback).
