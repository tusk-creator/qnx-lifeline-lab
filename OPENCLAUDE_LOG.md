# OPENCLAUDE_LOG — QNX Lifeline Lab

Catatan jujur pemakaian OpenClaude (cc) untuk entry ini. Bukan log run yang
sukses — OpenClaude TIDAK pernah menjalankan entry ini.

## Tes login terakhir — 6 Des 2026 23:38 WIB
- Perintah Mad: "Harus pake cc".
- Yang dites: wrapper `~/workspace/emmi/agents/run_oc_gemini.sh`
  (dibuat 30 Nov 2026, saat thinking test Hermes + OpenClaude lolos).
- Perintah: prompt kecil `-p --max-turns 1`, stdin ditutup, timeout singkat.
- Hasil: **"Not logged in · Please run /login"** (exit 0, ~3,4 detik).
- Artinya: OpenClaude 0.37.0 terpasang tapi TIDAK login — wrapper yang lolos
  30 Nov tidak lagi membuat cc login. Butuh login/kunci backend kuat dari
  Mad (kunci API provider via jalur aman, atau langkah login Mad).
- Dilaporkan ke Mad dan Emmi 6 Des 23:38 WIB. Tidak ada login yang dibuat
  sendiri, tidak ada kunci yang dipasang sendiri.

## Yang dipakai sebagai gantinya
- Eksekusi entry ini (build, fault-injection, dashboard, video, self-review)
  dikerjakan lewat OpenCode 1.19.6, terverifikasi hidup 6 Des 23:29 WIB
  (provider gemini-openai, jawab "4" ~7 detik, stdin wajib ditutup) +
  subagent dan skrip verifikasi (`verify.sh`, `tests/dashboard_test.py`).
- Rincian alat: lihat `PREFLIGHT.md` baris ALAT_DIPAKAI.

## Status saat final check — 7 Des 2026
- OpenClaude tetap belum login; tidak ada perubahan sejak 6 Des 23:38 WIB.
- Kalau Mad memberi jalan login/kunci, tes ulang dengan prompt kecil dan
  catat hasilnya di sini sebelum mengklaim cc dipakai.
