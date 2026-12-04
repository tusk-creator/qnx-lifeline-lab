#!/bin/bash
# verify.sh — Verifikasi inti QNX Lifeline Lab (pola P4: skrip verifikasi DULU, baru kode).
#
# KRITERIA LOLOS — ditulis SEBELUM run pertama, JANGAN diubah setelah run gagal
# (pola P20: definisi lolos tidak diubah saat kode gagal).
#   1. build   — qcc cross-compile server + client, exit 0. GAGAL = stop.
#   2. boot    — QEMU boot sampai prompt + "LIFELINE_SERVER READY" +
#                "LIFELINE READY", timeout 120 detik.
#   3. heartbeat — 10 heartbeat berturut-turut tercatat. Kurang dari itu = GAGAL.
#   4. kill    — `slay lifeline_server`, catat T0 (jam monotonik guest, ms).
#   5. recover — client tetap hidup; deteksi mati <= 1000 ms; server restart
#                (READY lagi) ; reconnect <= 2000 ms; heartbeat hilang = 0
#                (beat tertunda dikirim ulang, tercatat sebagai delayed);
#                >= 5 beat pasca-pulih.
#   6. assert  — 5 run kill/recover, SEMUA run harus lolos kriteria 5.
#                Satu run gagal = sesi GAGAL (bukan "rata-rata lolos").
# Output: satu baris per langkah OK/FAIL + angka, tabel run di
# tests/run-table.md, log serial mentah di tests/fault-injection-<tanggal>.log.
#
# Pakai: ./verify.sh [jumlah_run]   (default 5)
set -e
cd "$(dirname "$0")"
RUNS="${1:-5}"
echo "== Lifeline Lab verify: $RUNS run fault-injection =="
python3 main.py test --runs "$RUNS"
