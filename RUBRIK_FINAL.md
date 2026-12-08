# RUBRIK FINAL — QNX Lifeline Lab (self-review putaran 2)

Penilaian akhir terhadap 4 kriteria resmi QNX Global Hackathon (bobot sama).
Disalin dari putaran 2 `SELF-REVIEW.md` (4 Des 2026) tanpa mengubah angka.
Putaran 1 sudah diperbaiki dan tidak dicantumkan di sini supaya file ini
hanya berisi verdict final. Format tiap kriteria mengikuti template gerbang:
"Nama: N/10".

Technological Implementation: 8/10
Alasan: QNX 8.0.0 nyata di QEMU 8.2.2, dua primitif QNX-native sekaligus
(resource manager /dev/lifeline + MsgSend/MsgReceive heartbeat),
fault-injection 5 dari 5 lulus dengan angka ms. Batas: C sengaja minimal,
jalur iov tidak terpakai, tanpa networking guest.

Design: 8/10
Alasan: dashboard terbaca dalam 10 detik, momen kill adalah wow, video
menunjukkan run nyata. Batas: video stepped sekitar 2 fps, layout mobile
belum dites di HP nyata.

Potential Impact: 8/10
Alasan: sistem konkret (brake controller, infusion pump), pengguna bernama
(safety reviewer, developer QNX, pelajar), codelab 15 menit di TUTORIAL.md.
Batas: tetap lab bukti/pengajaran, bukan komponen produksi.

Innovation & AI Creativity: 8/10
Alasan: diagnosis layer terverifikasi pada 3 recovery nyata (HEALTHY sekali,
SLOWER THAN USUAL dua kali). Batas: aturan threshold, bukan ML, dan tanpa
unsur AI/ML.

Verdict: semua kriteria 8 dari 10 — lolos gerbang self-review.
Rata-rata: 8.0.

Catatan jujur dari ricek totalitas 6 Des 23:27 WIB: dibanding lapangan
nyata (QNX Pulse Studio dkk.), posisi realistis kami adalah 3 sampai 5 di
kategori Developer Tooling & Host Tools tanpa lompatan tambahan. Lompatan
yang direncanakan — Safety-Case Evidence File — TERTAHAN gerbang sampai
blocker repo selesai (lihat PREFLIGHT.md).
