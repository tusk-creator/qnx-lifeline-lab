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
POLA_DITIRU:      Bukti eksekusi nyata di QNX 8.0/QEMU + primitif QNX-native, dengan dashboard yang bisa dibaca juri dalam 10 detik (menyerang kelemahan Design semua benchmark). LOMPATAN v2 (koreksi atas entry SUBMITTED, gas Mad 8 Des 12:38 WIB): Safety-Case Evidence File — artefak bukti per-kill (verdict, deteksi/reconnect ms, beats hilang, SHA-256 log mentah) + statistik p50/p99/max atas N kill + ringkasan satu halaman, dilabeli jujur "evidence-for-safety-case" BUKAN sertifikasi. Ini mekanisme BARU, bukan variasi: tidak satu pun dari 5 benchmark (qnx-porter, MD-Confirm-RTOS, rtcollector-qnx, Shadow Lap, QNX SensorHub) menghasilkan artefak bukti per-kill yang bisa difile-kan reviewer safety — mereka berhenti di log mentah / metrik tanpa interpretasi / klaim belum terukur.
ALAT_DIPAKAI:     TIDAK_DIPAKAI: keenam alat tidak semuanya dipakai dalam satu alur v2 ini — keadaan jujur 8 Des 2026: OpenCode 1.19.6 DICOBA untuk v2 lewat ~/workspace/emmi/agents/run_opencode_gemini.sh tapi MENTOK kuota Gemini free (429, 20 request/hari terlampaui, reset ~15:00 WIB) — review model gagal karena kuota, bukan karena kode; penggantinya: unit test deterministik tests/evidence_unit_test.py (31 cek lolos) + validasi empiris (replay reproduksi run-table, regenerasi identik, SHA-256 cocok) + uji buta independen oleh subagent fresh (lihat OPENCLAUDE_LOG.md). Perplexity, Arena.ai, Gemini web tersedia lewat profil browser cloud sebagai Tusk Digital; Gemini CLI masih mentok (400, butuh login OAuth Google Mad); Consensus di-skip perintah Mad 6 Des 18:31 WIB; NotebookLM butuh login Google Mad; OpenClaude 0.37.0 tetap belum login (lihat OPENCLAUDE_LOG.md). Repo gudang dipakai (lihat ASET_DIPAKAI). Hermes diganti riset builder atas izin Mad 4 Des 16:42 WIB (file di HERMES_RISET).
HARNESS2:       DIPAKAI: metode Propose-Probe-Compose dari harness2 untuk lompatan v2 Safety-Case Evidence File — Propose: lompatan dirumuskan dari celah 5 benchmark (tidak ada artefak bukti per-kill yang bisa difile-kan reviewer safety); Probe: sesi fault-injection baru 5 kill mengukur deteksi/reconnect/hilang dengan kriteria lolos yang sama dan tidak diubah; Compose: evidence pack (per-kill JSON + EVIDENCE.md satu halaman + statistik p50/p99/max) disusun dari hasil ukur, bukan klaim. Catatan pelajaran berbasis bukti: ~/workspace/emmi/entries/qnx/HARNESS2_LESSON.md. Run model-backed harness2 tetap ditahan (butuh Vertex AI berbayar); yang dipakai metodenya, bukan framework model-backed-nya.
ARAH_SKOR:        N/A (juri)
SKOR_PERINGKAT5:  N/A

## GERBANG SUBMIT — wajib lulus sebelum kirim
OPENCLAUDE_LOG:   ~/workspace/emmi/entries/qnx/OPENCLAUDE_LOG.md
OPTUNA_STUDY:     N/A
SKOR_TIRUAN:      N/A (lomba juri, tidak ada grader angka)
SKOR_FINAL:       8.25
SKOR_ENTRY_LAMA: 8.0
UJI_BUTA:        ~/workspace/emmi/entries/qnx/tests/blind-test-v2.md
RUBRIK_REVIEW:    ~/workspace/emmi/entries/qnx/RUBRIK_FINAL.md
BUKTI_VISUAL:     ~/workspace/emmi/entries/qnx/demo-video.mp4

## BLOCKER
(RESOLVED 8 Des 10:09 WIB: repo https://github.com/tusk-creator/qnx-lifeline-lab sudah ke-push dari commit c1222c6 dan terverifikasi publik via API GitHub — license Apache-2.0 terdeteksi, README + LICENSE 200, semua file ada. Riwayat blocker lengkap tersimpan di git history dan SETUP-LOG.md. Jalur GitLab tidak jadi dipakai.)
