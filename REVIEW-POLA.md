# REVIEW-POLA — QNX Lifeline Lab (uji pola repo, baca-saja)

Tanggal: 2 Des 2026. Sifat: catatan tambahan untuk AGENT-BRAIN.md — file itu
TIDAK diubah. Desain entry belum ada kode, belum daftar, belum submit.
Pola yang diuji: P4 (SWE-agent test-first) + P6 (Aider edit-verify),
P13 (MLflow run-log) + P8 (Playwright trace), P10 (mem0) + P12 (Graphiti).
Sumber pola: `~/workspace/emmi/agents/self-improve/REPO-EXPANSION.md`.

---

## Temuan 1 — Rencana belum menulis spesifikasi skrip verifikasi (P4 + P6)

**Yang dicek:** AGENT-BRAIN.md Fase 4 Hari 4–7 menulis "uji fault injection
manual: bunuh server, verifikasi client hidup + reconnect + angka ms tercatat.
Ulangi minimal 5x, catat semua angka". Itu niat, bukan spesifikasi — tidak ada
perintah yang bisa dijalankan, tidak ada format output, tidak ada kriteria
lolos per langkah.

**Saran konkret (pola P4: tulis skrip verifikasi DULU, baru kode):**
Sebelum satu baris C ditulis, buat file `verify.sh` (host) dengan langkah:
1. `build` — cross-compile server + client dengan `qcc`; GAGAL = stop, jangan lanjut.
2. `boot` — boot QEMU, tunggu prompt QNX (timeout 120 detik, auto-wait ala P8 —
   tunggu kondisi terbukti, bukan `sleep` buta).
3. `heartbeat` — jalankan server + client, tunggu 10 heartbeat berturut-turut
   tercatat; kurang dari itu = GAGAL.
4. `kill` — matikan server (`slay`), catat waktu mati T0.
5. `recover` — ukur: waktu client mendeteksi mati (ms), waktu server restart
   (ms), waktu reconnect (ms), jumlah heartbeat hilang (target: 0).
6. `assert` — client tetap hidup + reconnect ≤ batas yang ditulis di awal
   (tulis batasnya DULU, mis. 2000 ms, jangan diubah setelah run gagal —
   pola P20: definisi lolos tidak diubah saat kode gagal).
7. Output skrip: satu baris per langkah `OK/FAIL + angka`, plus log mentah
   disimpan sebagai artefak.

**Repo map (pola P6):** sebelum Hari 4–7, tulis peta entry 1 halaman:
file C apa saja, fungsi kunci tiap file, file host Python apa saja — dibaca di
awal setiap sesi kerja supaya tidak ada yang "lupa struktur" di tengah jalan.

## Temuan 2 — Rencana belum punya format tabel run + aturan champion (P13 + P8)

**Yang dicek:** "Ulangi minimal 5x, catat semua angka (jangan hanya run
terbaik)" — bagus sebagai niat, tapi tanpa format tabel, angka 5 run itu akan
tersebar di catatan dan tidak bisa dibandingkan juri. Juga tidak ada aturan
run mana yang dipakai di video demo.

**Saran konkret (pola P13: jejak run + champion):**
Setiap uji KILL SERVER = satu run, dicatat dalam tabel baku ini:

| Run | Commit | Heartbeat (ms) | Timeout (ms) | Deteksi mati (ms) | Restart (ms) | Reconnect (ms) | Heartbeat hilang | Hasil |
|---|---|---|---|---|---|---|---|---|
| R1 | `abc1234` | 100 | 500 |  |  |  |  |  |
| R2 | `abc1234` | 250 | 500 |  |  |  |  |  |

Aturan champion: run yang dipakai di video demo = run dengan reconnect tercepat
**di antara run yang lolos semua assert**, dan nomor run-nya disebut di video +
README (bukan "angka terbaik dari run yang tidak dicatat").
**Bukti visual (pola P8):** tiap run menyimpan screenshot dashboard sebelum
kill + sesudah pulih (trace saat gagal wajib disimpan, bukan dihapus).

## Temuan 3 — Fakta kunci QNX ditulis ulang sebagai fakta + triplet (P10 + P12)

Tidak ada kontradiksi dengan AGENT-BRAIN.md yang ditemukan. Fakta ditulis ulang
supaya bisa diambil 5–10 teratas sebelum kerja, bukan baca seluruh file.

**Fakta (format mem0 — 1 kalimat + scope + tanggal + sumber):**
1. Deadline QNX 16 Des 2026 02:00 WIB | scope QNX | 2 Des 2026 | sumber: AGENT-BRAIN.md + qnx.devpost.com/rules.
2. Kill rule: hello-world di QEMU >3 hari = kill entry, lapor jujur | scope QNX | 2 Des 2026 | sumber: keputusan Mad 2 Des 10:45 WIB.
3. Docker diblokir di VM | scope umum | 2 Des 2026 | sumber: MEMORY.md.
4. VM tanpa GPU, 6 GB | scope umum | 2 Des 2026 | sumber: MEMORY.md.
5. Indonesia BOLEH ikut QNX (tidak ada di daftar eksklusi) | scope QNX | 29 Nov 2026 | sumber: devpost-qnx-research.md.
6. Jangan pilih port automation atau telemetry (sudah dikuasai entry lain) | scope QNX | 2 Des 2026 | sumber: AGENT-BRAIN.md Fase 2.

**Triplet (format Graphiti — entitas → relasi → entitas | valid | sumber):**
1. `QNX Lifeline Lab — memakai — resource manager /dev/lifeline` | valid: 2–16 Des 2026 | sumber: AGENT-BRAIN.md Fase 3.
2. `QNX Lifeline Lab — memakai — message passing (MsgSend/MsgReceive)` | valid: 2–16 Des 2026 | sumber: AGENT-BRAIN.md Fase 3.
3. `Mad — memutuskan — TAKE QNX, skip PromptWars/Zyrelyx/Twilio` | valid: 2 Des 2026– | sumber: pesan Mad 2 Des 10:45 WIB.
4. `Entry QNX — butuh — video demo <3 menit PUBLIC YouTube` | valid: 2–16 Des 2026 | sumber: qnx.devpost.com/rules.
5. `Tim — tidak punya — pengalaman embedded/RTOS` | valid: 2 Des 2026– | sumber: AGENT-BRAIN.md (konteks tim).

## Anggaran uji (pola P14 — Optuna + FLAML)

Anggaran fault-injection ditulis dulu, bukan coba-coba tanpa batas:
- Total anggaran uji: 30 menit per sesi fault-injection.
- Coba timeout heartbeat kecil dulu (100 ms → 250 ms → 500 ms); buang
  konfigurasi yang gagal pulih lebih awal (prune); perdalam 2 kandidat
  tercepat. Tulis anggaran + hasilnya di cerita Devpost sebagai bukti kerja
  sistematis.

## Yang TIDAK berubah dari uji ini

- Kill rule hello-world >3 hari tetap berlaku; tidak ada kode entry yang
  ditulis; tidak ada pendaftaran/submission.
- Pola-pola ini tidak menyelesaikan masalah inti QNX (toolchain/SDP,
  cross-compile C, message passing) — itu tetap kerja manual tim. Pola hanya
  mengatur cara kerja dan cara memeriksanya.
- AGENT-BRAIN.md tidak diubah; semua saran di atas adalah catatan tambahan di
  file ini. Saat eksekusi dimulai, pindahkan Temuan 1–2 ke dalam rencana
  Fase 4 sebagai checklist.
