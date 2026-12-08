# PREFLIGHT — isi semua. Isian path harus ada di disk. Pisahkan banyak path dengan koma.
ENTRI: QNX Lifeline Lab
ARENA: QNX Global Hackathon (Devpost)
ARENA_URL: https://qnx.devpost.com/
JENIS_LOMBA:      JURI

## GERBANG BUILD — wajib lulus sebelum satu baris kode
ATM_DOSSIER:      ~/workspace/emmi/entries/qnx/ATM_DOSSIER.md
ATM_SECTION:      QNX Global Hackathon 2026
TOP5_DIBEDAH:     qnx-porter, MD-Confirm-RTOS, rtcollector-qnx, Shadow Lap, QNX SensorHub
HERMES_RISET:     ~/workspace/hermes/research/qnx-lifeline-lab.md
ASET_DIPAKAI:     ~/workspace/ASET_GUDANG.md
POLA_DITIRU:      Bukti eksekusi nyata di QNX 8.0/QEMU + primitif QNX-native, dengan dashboard yang bisa dibaca juri dalam 10 detik (menyerang kelemahan Design semua benchmark).
ALAT_DIPAKAI:     TIDAK_DIPAKAI: keenam alat (OpenCode, Gemini CLI, Perplexity, Consensus, NotebookLM, Arena.ai) belum ada di mesin Devpost 6 Des 10:29 WIB — tidak ada CLI, connector, atau skill; butuh kunci atau akun Mad dan ditahan per perintah Mad, sudah dilaporkan ke Emmi. Repo gudang dipakai (lihat ASET_DIPAKAI). Hermes diganti riset builder atas izin Mad 4 Des 16:42 WIB (file di HERMES_RISET). OpenClaude tidak dipakai di entry ini, dibangun sebelum perintah tumpukan alat 6 Des. UPDATE 6 Des 23:35 WIB: OpenCode TERKONEK dan terverifikasi hidup di Devpost (jawab "4" ~7 detik via provider gemini-openai, stdin wajib ditutup); Perplexity, Arena.ai, Gemini web bisa dipakai bareng lewat profil browser cloud sebagai Tusk Digital; Gemini CLI masih mentok (400, butuh login OAuth Google Mad).
HARNESS2:       TIDAK_DIPAKAI: entry QNX dibangun 4 Des, sebelum perintah Harness² 6 Des 23:33 WIB. Repo google-research/harness2 kini sudah di-clone ke ~/workspace/emmi/ransel/harness2/ dan demo lokal terverifikasi jalan tanpa kredensial (2 task, 0 gagal); run model-backed tetap ditahan karena butuh Vertex AI berbayar. Pola kerja entry ini mirip metodenya (kriteria pass ditulis sebelum run, sesi fault-injection menguji efek, perbaikan dari kontras sesi 1 gagal vs sesi 2 lulus) tapi bukan Harness² formal. Metode Propose-Probe-Compose akan dipakai untuk langkah berikutnya (fitur Safety-Case Evidence File) begitu repo beres. Catatan pelajaran berbasis bukti dari siklus ini: ~/workspace/emmi/entries/qnx/HARNESS2_LESSON.md (8 pelajaran, tiap poin menunjuk bukti di disk).
ARAH_SKOR:        N/A (juri)
SKOR_PERINGKAT5:  N/A

## GERBANG SUBMIT — wajib lulus sebelum kirim
OPENCLAUDE_LOG:   ~/workspace/emmi/entries/qnx/OPENCLAUDE_LOG.md
OPTUNA_STUDY:     N/A
SKOR_TIRUAN:      N/A (lomba juri, tidak ada grader angka)
SKOR_FINAL:       8.0 (rata-rata self-review rubrik putaran 2, 4 kriteria @ 8/10 — lomba juri, bukan skor grader)
SKOR_ENTRY_LAMA: N/A (entry pertama, tidak ada yang digantikan)
UJI_BUTA:        N/A (entry pertama)
RUBRIK_REVIEW:    ~/workspace/emmi/entries/qnx/RUBRIK_FINAL.md
BUKTI_VISUAL:     ~/workspace/emmi/entries/qnx/demo-video.mp4

## BLOCKER
(RESOLVED 8 Des 10:09 WIB: repo https://github.com/tusk-creator/qnx-lifeline-lab sudah ke-push dari commit c1222c6 dan terverifikasi publik via API GitHub — license Apache-2.0 terdeteksi, README + LICENSE 200, semua file ada. Riwayat blocker lengkap tersimpan di git history dan SETUP-LOG.md. Jalur GitLab tidak jadi dipakai.)
