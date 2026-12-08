# Run table — fault injection KILL SERVER (QNX Lifeline Lab)

Aturan champion (REVIEW-POLA Temuan 2): run yang dipakai di video demo = run dengan reconnect tercepat **di antara run yang lolos semua assert**, dan nomor run-nya disebut di video + README (bukan "angka terbaik dari run yang tidak dicatat").

Kriteria lolos per run: deteksi mati <= 1000 ms, reconnect <= 2000 ms, heartbeat hilang = 0, >= 5 beat pasca-pulih. Sesi lolos hanya kalau SEMUA run lolos.

## Sesi 04 Dec 2026 09:50 WIB — GAGAL

Build id (md5 src): `db13b2d`. Heartbeat 500 ms. Log mentah: `fault-injection-20261204-0949.log`.

| Run | Build | Heartbeat (ms) | Deteksi mati (ms) | Restart (ms) | Reconnect (ms) | Delayed | Hilang | Beat pasca-pulih | Hasil |
|-----|-------|--------------|-------------------|--------------|----------------|---------|--------|------------------|-------|
| 1 | db13b2d | 500 | 1395 | 293 | 312 | 0 | 0 | 5 | FAIL |
| 2 | db13b2d | 500 | 502 | 721 | 955 | 1 | 0 | 5 | OK |
| 3 | db13b2d | 500 | 506 | 263 | 363 | 1 | 0 | 5 | OK |
| 4 | db13b2d | 500 | 504 | 187 | ? | ? | ? | ? | FAIL |

## Sesi 04 Dec 2026 10:49 WIB — LOLOS

Build id (md5 src): `4ef5bc9`. Heartbeat 500 ms. Log mentah: `fault-injection-20261204-1048.log`.

| Run | Build | Heartbeat (ms) | Deteksi mati (ms) | Restart (ms) | Reconnect (ms) | Delayed | Hilang | Beat pasca-pulih | Jam | Hasil |
|-----|-------|--------------|-------------------|--------------|----------------|---------|--------|------------------|-----|-------|
| 1 | 4ef5bc9 | 500 | 502 | 218 | 317 | 0 | 0 | 5 | guest | OK |
| 2 | 4ef5bc9 | 500 | 502 | 206 | 215 | 0 | 0 | 5 | guest | OK |
| 3 | 4ef5bc9 | 500 | 506 | 247 | 318 | 0 | 0 | 5 | guest | OK |
| 4 | 4ef5bc9 | 500 | 502 | 112 | 211 | 0 | 0 | 5 | guest | OK |
| 5 | 4ef5bc9 | 500 | 502 | 108 | 210 | 0 | 0 | 5 | guest | OK |

## Sesi 07 Dec 2026 11:08 WIB — LOLOS

Build id (md5 src): `4ef5bc9`. Heartbeat 500 ms. Log mentah: `fault-injection-20261207-1107.log`.

| Run | Build | Heartbeat (ms) | Deteksi mati (ms) | Restart (ms) | Reconnect (ms) | Delayed | Hilang | Beat pasca-pulih | Jam | Hasil |
|-----|-------|--------------|-------------------|--------------|----------------|---------|--------|------------------|-----|-------|
| 1 | 4ef5bc9 | 500 | 502 | 92 | 102 | 0 | 0 | 5 | guest | OK |
| 2 | 4ef5bc9 | 500 | 501 | 80 | 102 | 0 | 0 | 5 | guest | OK |
| 3 | 4ef5bc9 | 500 | 501 | 73 | 103 | 0 | 0 | 5 | guest | OK |
| 4 | 4ef5bc9 | 500 | 501 | 70 | 103 | 0 | 0 | 5 | guest | OK |
| 5 | 4ef5bc9 | 500 | 502 | 86 | 103 | 0 | 0 | 5 | guest | OK |

## Sesi 08 Dec 2026 05:43 WIB — LOLOS

Build id (md5 src): `4ef5bc9`. Heartbeat 500 ms. Log mentah: `fault-injection-20261208-0542.log`.

| Run | Build | Heartbeat (ms) | Deteksi mati (ms) | Restart (ms) | Reconnect (ms) | Delayed | Hilang | Beat pasca-pulih | Jam | Hasil |
|-----|-------|--------------|-------------------|--------------|----------------|---------|--------|------------------|-----|-------|
| 1 | 4ef5bc9 | 500 | 503 | 146 | 204 | 0 | 0 | 5 | guest | OK |
| 2 | 4ef5bc9 | 500 | 502 | 136 | 204 | 0 | 0 | 5 | guest | OK |
| 3 | 4ef5bc9 | 500 | 502 | 85 | 103 | 0 | 0 | 5 | guest | OK |
| 4 | 4ef5bc9 | 500 | 501 | 69 | 103 | 0 | 0 | 5 | guest | OK |
| 5 | 4ef5bc9 | 500 | 501 | 47 | 103 | 0 | 0 | 5 | guest | OK |

