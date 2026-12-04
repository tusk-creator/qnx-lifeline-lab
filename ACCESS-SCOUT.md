# QNX Access Scout — QNX Global Hackathon ($50.000, tutup 16 Des 2026 02:00 WIB)

Riset saja, 2 Des 2026. Tidak ada akun dibuat, tidak ada login, tidak ada download, tidak ada install.
Sumber: halaman QNX Everywhere (qnx.software), QNX SDP 8.0 Quick Start Guide + QSTI QEMU docs (qnx.com),
Official Rules Devpost (qnx.devpost.com/rules), codelab qnx-trace-lens + tutorial dev.to (keduanya
direplay Nov 2026 di SDP 8.0 / QEMU x86_64), dan cek read-only di VM ini (`apt-cache policy`, `df`, `free`).

## Jawaban singkat

- **Jalur SDP 8.0 + QEMU realistis dalam 3 hari: YA**, dengan satu syarat: Mad menyelesaikan
  langkah akun + lisensi (total ~15 menit kerja manusia, tersebar selama ±1 jam provisioning).
  Kerja agen setelah lisensi aktif: ±1,5–2,5 jam sampai hello world jalan di QEMU.
- **Satu hal pertama yang butuh Mad:** buat akun myQNX + isi form lisensi QNX Everywhere di
  qnx.com/getqnx, lalu accept + deploy lisensi di myQNX License Manager. Tanpa ini, tidak ada
  jalan masuk — semua download SDP terkunci di balik login + lisensi.
- **QNX 7.x BUKAN jalan pintas — dikonfirmasi tidak.** Aturan resmi Devpost: proyek "must run on
  or target QNX 8.0 (QNX Everywhere)", QEMU disebut eksplisit sebagai target yang sah.
  QNX Everywhere juga hanya menyediakan 8.0 (FAQ resmi menjawab "No" untuk versi lain).
- **Tidak ada cara legal dapat image QNX 8.0 QEMU tanpa akun.** GitHub QNX hanya berisi
  source sample/ports (bukan image OS). Repo GitLab CTI (custom-target-image-builds) tidak
  terverifikasi publik/tidak — dan kalaupun publik, build CTI tetap butuh toolchain SDP,
  jadi bukan jalan pintas lepas-akun. Image QSTI untuk QEMU maupun Raspberry Pi hanya
  didistribusikan lewat QNX Software Center (butuh login + lisensi aktif).
- **Download SDP butuh login: YA.** QNX Software Center (QSC) menentukan paket yang boleh
  diinstal dari daftar produk terdaftar di akun myQNX; tanpa lisensi valid, instalasi gagal
  ("Without a valid license, installation via Software Center will fail").

## Ukuran download (angka terverifikasi dari sumber di atas)

| Item | Ukuran |
|---|---|
| QNX Software Center installer Linux (`qnx-setup-2.0.4-…-linux.run`) | ~104 MB |
| QNX SDP 8.0 (installed size menurut installer) | ~6,4 GB (nyata di disk ~3,5 GB) |
| Paket Quick Start QEMU Image (QSTI) di QSC | 20 GB installed — **SKIP, jangan instal** |
| Image QEMU yang di-build lokal dari SDP (`mkqnximage`) | ~170 MB |
| `qemu-system-x86` via apt | ~49 MB |
| Total ruang kosong yang dibutuhkan | ~10 GB (aman: `/home/hatch` 129 GB kosong) |

## Cek QEMU di VM ini (read-only, tanpa install)

- `qemu-system-x86` **tersedia di apt**: kandidat `1:8.2.2+ds-0ubuntu1.18` (Ubuntu noble),
  belum terpasang. `qemu-system-aarch64` tidak ada kandidat (tidak relevan — target x86_64).
- **Tidak butuh Docker.** `sudo` jalan tanpa password (sesi ini root, `sudo -n true` exit 0),
  jadi `sudo apt install qemu-system-x86` bisa langsung oleh agen saat gas.
- **Tidak ada `/dev/kvm`** → QEMU jalan mode TCG (emulasi, tanpa akselerasi KVM). Boot akan
  lambat (menitan), tapi hello world tetap bisa jalan. Ini risiko kecepatan, bukan blocker.
- **RAM ketat:** total 7,7 Gi, saat ini hanya ~1,1 Gi available (6,7 Gi terpakai). Default
  `mkqnximage --run` memakai 8 CPU + 4 GB RAM — **wajib di-override** ke ±2 CPU + 512 MB–1 GB.
  VM ini hanya punya 4 CPU.
- Disk root overlay kecil (7,5 GB) tapi `/home/hatch` di volume 150 GB (129 GB kosong) —
  instal SDP di `~/qnx800` aman. gcc 13.3.0 + python3 3.12.3 sudah ada.
- Catatan versi: panduan resmi QSTI "merekomendasikan upgrade ke QEMU 10", tapi tutorial
  codelab/dev.to yang sudah direplay berhasil dengan `qemu-system-x86` dari apt. Build QEMU 10
  dari source (±30–60 menit + banyak dependensi) hanya jadi fallback bila apt 8.2.2 gagal boot.

## Urutan langkah tercepat menuju "hello world di QEMU"

### Langkah 1 — Buat akun myQNX
- **[butuh Mad: buka qnx.com/getqnx di browser, klik Sign up / Create myQNX account, isi
  email + password, verifikasi email yang masuk.]**
- Estimasi: ~5 menit (+ tunggu email verifikasi).
- Tidak bisa agen: butuh email + password milik Mad; agen dilarang membuat akun atas nama Mad.

### Langkah 2 — Isi form lisensi QNX Everywhere
- **[butuh Mad: setelah login myQNX, isi form lisensi non-commercial (data lisensi: nama,
  email, dan isian form yang diminta halaman — isi persisnya baru terlihat setelah login,
  tidak bisa diverifikasi dari riset ini), submit.]**
- Estimasi: ~5 menit.
- Setelah submit, lisensi butuh **waktu provisioning sampai 1 jam** sebelum muncul di profil
  myQNX (FAQ resmi: "Please allow up to 1 hour").

### Langkah 3 — Accept + DEPLOY lisensi di myQNX License Manager
- **[butuh Mad: buka myQNX → License Manager / profil → Registered Products, klik Accept
  pada lisensi QNX Everywhere, lalu klik Deploy ke akun. Accept saja TIDAK cukup — codelab
  menekankan deploy sebagai langkah yang sering terlewat.]**
- Estimasi: ~5 menit, setelah lisensi muncul (tunggu sampai 1 jam dari Langkah 2).
- Cek berhasil: lisensi tampil sebagai "deployed" di profil myQNX.

### Langkah 4 — Download installer QNX Software Center (~104 MB)
- **[bisa agen — SETELAH kredensial myQNX tersedia lewat Secure Vault]** atau
  [butuh Mad: download file `qnx-setup-*-linux.run` (Linux Hosts) dari area Download akun
  myQNX di browser].
- Jalur agen (terdokumentasi resmi, "Unattended installation"): `curl` login myQNX dengan
  cookie, lalu download installer. Butuh username + password myQNX — hanya boleh lewat
  Secure Vault, jangan pernah ditempel di chat. Keputusan jalur ini di tangan Mad/parent.
- Estimasi: ~5 menit.

### Langkah 5 — Instal QNX Software Center
- **[bisa agen]** — `chmod +x qnx-setup-*-linux.run && ./qnx-setup-*-linux.run
  force-override disable-auto-start agree-to-license-terms ~/qnxinstall` (headless, tanpa sudo).
  Alternatif: ekstrak CLI-nya saja (`--tar xvf -C /opt`) lalu pakai `qnxsoftwarecenter_clt`.
- Estimasi: ~5 menit.

### Langkah 6 — Instal SDP 8.0 via CLI QSC (headless, tanpa GUI)
- **[bisa agen — SETELAH kredensial myQNX tersedia]** — perintah resmi:
  `qnxsoftwarecenter_clt -myqnx.user <email> -myqnx.password <pass> -syncLicenseKeys`,
  lalu `-activateAll`, lalu `-mirror` (discovery penuh — WAJIB, jangan loncat: blog
  mendokumentasikan jebakan `-mirrorBaseline` saja gagal dengan "Missing requirement:
  com.qnx.qnx800.target"), lalu install baseline `com.qnx.qnx800` ke `~/qnx800`.
- **JANGAN instal paket `com.qnx.qnx800.quickstart.qemu` (20 GB)** — image di-build lokal saja.
- Estimasi: ~30–60 menit, mayoritas download beberapa GB.
- Cek berhasil: `source ~/qnx800/qnxsdp-env.sh && qcc` → output `cc: no files to process`.

### Langkah 7 — Instal QEMU dari apt
- **[bisa agen]** — `sudo apt install qemu-system-x86` (~49 MB, tanpa Docker).
- Estimasi: ~5 menit. Bisa dikerjakan paralel sambil menunggu download SDP.

### Langkah 8 — Build image hello world (~170 MB)
- **[bisa agen]** — `source ~/qnx800/qnxsdp-env.sh`, tulis `hello.c`, compile dengan
  `qcc -Vgcc_ntox86_64`, build image dengan `mkqnximage` (ikuti codelab qnx-trace-lens /
  tutorial dev.to — keduanya sudah direplay Nov 2026).
- Estimasi: ~5–10 menit.

### Langkah 9 — Boot QEMU + jalankan hello world
- **[bisa agen]** — `mkqnximage --run` dengan override CPU/RAM (default 8 CPU/4 GB tidak muat:
  pakai ±2 CPU, 512 MB–1 GB RAM), tanpa KVM → mode TCG, boot lambat (menitan). Bukti: output
  `Hello, QNX!` di konsol QEMU + screenshot/log.
- Estimasi: ~10–30 menit (termasuk troubleshooting boot TCG pertama).
- Cek berhasil: konsol QNX muncul, binary hello world jalan, `uname -a` menunjukkan QNX 8.0.

**Total: kerja manusia ±15 menit (tersebar ±1 jam) + kerja agen ±1,5–2,5 jam.**

## Risiko terbesar (urut)

1. **Gate manusia + provisioning lisensi.** Semua langkah agen macet total sampai Mad
   menyelesaikan Langkah 1–3 dan lisensi ter-deploy. Kalau Mad lambat merespons atau
   provisioning >1 jam, jadwal 3 hari tergerus dari depan. Mitigasi: minta Mad kerjakan
   Langkah 1–2 SEKARANG (hari ini), karena 1 jam provisioning berjalan sendiri.
2. **RAM host hanya ~1,1 Gi available + tanpa KVM.** Guest QEMU harus dikecilkan
   (512 MB–1 GB) dan boot TCG lambat; build besar di dalam guest tidak mungkin — semua
   build dilakukan di host (cross-compile), guest hanya untuk menjalankan. Kalau RAM host
   makin penuh (agen lain), QEMU bisa OOM. Mitigasi: jalankan QEMU saat VM sepi, matikan
   proses berat lain dulu.
3. **QSC CLI rewel.** Perintah `-mirrorBaseline` saja gagal (jebakan terdokumentasi);
   urutan `-syncLicenseKeys → -activateAll → -mirror → install` harus persis. Mitigasi:
   ikuti urutan blog/codelab, jangan improvisasi.
4. **QEMU 8.2.2 (apt) vs QEMU 10 (rekomendasi resmi).** Kalau image QSTI gagal boot di
   8.2.2, fallback build QEMU 10 dari source makan 30–60 menit + dependensi berat.
   Mitigasi: pakai image hasil `mkqnximage` lokal (bukan QSTI 20 GB) — itulah yang dipakai
   tutorial yang sudah terbukti jalan di QEMU apt.
5. **Ketidakpastian kecil:** isi persis form lisensi (baru terlihat setelah login) dan
   apakah repo GitLab CTI publik — keduanya tidak mengubah rencana, karena jalur resmi
   di atas sudah lengkap dan terverifikasi.

## Yang TIDAK dilakukan (sesuai tugas)

Tidak membuat akun myQNX, tidak login ke situs apa pun, tidak download file besar,
tidak install apa pun. Satu-satunya fetch eksternal yang gagal: GitLab (domain diblokir
kebijakan browser) — dicatat sebagai belum terverifikasi, bukan sebagai bukti.

## Sumber

- https://qnx.software/en/developers/get-started/qnx-everywhere
- https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/getting_started.html
- https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/about.html
- https://www.qnx.com/developers/docs/qsc/com.qnx.doc.qsc.inst_larg_org/topic/create_headless_installation_linux_macos.html
- https://www.qnx.com/developers/docs/qsc/com.qnx.doc.qsc.user_guide/topic/commandline_qsc.html
- https://qnx.devpost.com/rules
- https://masboyalexandria.github.io/qnx-trace-lens/codelab.html
- https://dev.to/adedayoke/run-qnx-80-on-windows-with-wsl2-and-capture-your-first-kernel-trace-5ekg
- https://www.rtos.club/qnx/how-to-install-qnx-sdp-8.0-complete-2026-guide/
- https://qnx.software/en/blog/2026/using-qnx-sdp-with-wsl2-on-windows
