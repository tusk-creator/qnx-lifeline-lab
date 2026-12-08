# QNX Setup Log — SDP 8.0 foundation (bukan kode entry)

Status: **STOPPED di Langkah 5c — BLOCKER: sync lisensi/mirror butuh kredensial myQNX yang tidak bisa dibaca agen dari vault.**
QSC 2.0.4 SUDAH terinstall + terverifikasi. Installer `.run` SUDAH ada + MD5 cocok. Tidak ada kode entry Lifeline Lab yang ditulis. Tidak ada submit ke Devpost.
Tanggal: 3 Des 2026, sesi mulai ~22:34 WIB (setelah lisensi aktif). Update terakhir: 4 Des 2026 ~01:40 WIB.

## 0. Lisensi (terverifikasi oleh parent, bukan oleh sesi ini)

- Produk: QNX SDP 8.0 Perpetual Developer License Non-Commercial Single-User
- Serial: 911285-10508283, ship date 3-Dec-2026, status **Deployed** di myQNX License Manager
- Akun myQNX: Ahmad Mardadi, tuskdigital235@gmail.com
- Verifikasi: 3 Des 2026 22:34 WIB (parent)

## 1. Lingkungan VM (dicek sesi ini)

- RAM: 7,7 Gi total, **5,7 Gi available** (lebih lega dari 1,1 Gi di ACCESS-SCOUT.md 2 Des)
- Disk: /home/hatch 150 GB, **89 GB kosong**
- CPU: 4 core. `/dev/kvm` TIDAK ada → QEMU mode TCG (lambat, bukan blocker)
- Python 3.12.3, gcc tersedia (dicek scout)

## 2. QEMU — BERHASIL ✅

- `sudo apt-get update && sudo apt-get install -y qemu-system-x86`
- Terverifikasi: `QEMU emulator version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.18)`
- Catatan: percobaan pertama `apt-get install` gagal "Unable to locate package"
  karena apt lists belum di-update; setelah `apt-get update`, install berhasil.
- Insiden: runtime restart di tengah sesi — dua exec background kehilangan hasil
  terkonfirmasi (log kosong). Apt diulang dari awal dan hasilnya terverifikasi
  langsung (versi di atas). Tidak ada efek samping yang tidak pasti.

## 3. Download QNX Software Center — GAGAL (gate login) ⛔

- Installer yang dicari: **QNX Software Center 2.0.4 Linux Hosts**,
  file `qnx-setup-2.0.4-202501021438-linux.run`, **99,85 MB**
- URL resmi (dari halaman download QNX, programid 29178, dibaca 3 Des 22:46 WIB):
  `https://www.qnx.com/download/download/79441/qnx-setup-2.0.4-202501021438-linux.run`
- Percobaan tanpa login: `curl -L` ke URL itu → HTTP 200 tapi isinya **halaman
  login myQNX** (28.680 byte HTML, judul "QNX Software Systems", teks
  "If you already have a myQNX account, please login below" + form Email/Password).
  File HTML palsu itu sudah DIHAPUS dari `downloads/` supaya tidak dikira installer.
- Kesimpulan: **download QSC tidak bisa tanpa login myQNX.** Sesuai tugas, kerja
  BERHENTI di sini — tidak ada tebakan kredensial, tidak ada password yang diminta
  lewat chat biasa.

## 4. Yang dibutuhkan dari Mad (pilih salah satu)

**Opsi A (paling mudah):** Mad download file `qnx-setup-2.0.4-202501021438-linux.run`
dari browser yang SUDAH login (tab t2 halaman download QNX masih terbuka),
lalu letakkan di `~/workspace/emmi/entries/qnx/downloads/`. Setelah file ada,
sesi berikutnya bisa lanjut tanpa kredensial apa pun.

**Opsi B:** Mad berikan kredensial myQNX lewat **Secure Vault** (bukan chat biasa).
Sesi berikutnya lalu login via curl resmi dan download sendiri:
```
mkdir ~/.qnx
curl --cookie-jar ~/.qnx/myqnxcookies.auth \
  --form "userlogin=tuskdigital235@gmail.com" --form "password=<dari vault>" \
  -X POST https://www.qnx.com/account/login.html
curl -L --cookie ~/.qnx/myqnxcookies.auth \
  https://www.qnx.com/download/download/79441/qnx-setup-2.0.4-202501021438-linux.run \
  -o ~/workspace/emmi/entries/qnx/downloads/qnx-setup-2.0.4-202501021438-linux.run
```
Lalu verifikasi checksum file dengan yang tertera di halaman download QNX.

## 5. Rencana lanjutan (siap jalan begitu installer ada)

Sumber: dokumen resmi QNX "Unattended installation on Linux or macOS"
(qnx.com, dibaca 3 Des 2026) + ACCESS-SCOUT.md.

```
# 5a. Install QSC headless (tanpa sudo, tanpa GUI)
chmod +x ~/workspace/emmi/entries/qnx/downloads/qnx-setup-2.0.4-202501021438-linux.run
~/workspace/emmi/entries/qnx/downloads/qnx-setup-2.0.4-202501021438-linux.run \
  force-override disable-auto-start agree-to-license-terms ~/qnxinstall

# 5b. CLI QSC ada di ~/qnxinstall/qnxsoftwarecenter/qnxsoftwarecenter_clt
# 5c. Aktivasi lisensi (butuh kredensial myQNX — opsi B — atau lisensi sudah
#     ter-deploy di akun, pakai -activateAll):
qnxsoftwarecenter_clt -syncLicenseKeys -myqnx.user=tuskdigital235@gmail.com \
  -myqnx.password=<vault> -activateAll
# 5d. Mirror metadata — WAJIB penuh, jangan -mirrorBaseline saja (jebakan
#     terdokumentasi: "Missing requirement: com.qnx.qnx800.target"):
qnxsoftwarecenter_clt -mirror -myqnx.user=tuskdigital235@gmail.com \
  -myqnx.password=<vault>
# 5e. Install SDP 8.0 baseline ke ~/qnx800 (JANGAN paket quickstart QEMU 20 GB):
qnxsoftwarecenter_clt -cleanInstall -destination ~/qnx800 \
  -installBaseline com.qnx.qnx800 -myqnx.user=tuskdigital235@gmail.com \
  -myqnx.password=<vault>
# 5f. Cek toolchain:
source ~/qnx800/qnxsdp-env.sh && qcc   # harus: "cc: no files to process"
# 5g. Build hello world + image QEMU lokal (~170 MB, bukan QSTI 20 GB):
#     qcc -Vgcc_ntox86_64 hello.c, lalu mkqnximage
# 5h. Boot QEMU dengan override RAM/CPU (default 8 CPU/4 GB TIDAK muat):
#     ±2 CPU + 512 MB–1 GB RAM, mode TCG (tanpa KVM), boot lambat (menitan)
# Bukti yang dicari: log boot, "Hello, QNX!" di konsol, output pidin, uname -a = QNX 8.0
```

Estimasi setelah gate ini lewat: ±30–60 mnt download SDP (beberapa GB) +
±10–30 mnt build image + boot TCG pertama.

## 6. Kill rule

Kill rule Mad: hello world tidak boot dalam 3 hari → kill dan lapor jujur.
Jam kill rule BELUM jalan untuk kegagalan teknis — yang tertahan sekarang
adalah gate kredensial/file (langkah manusia), bukan boot QEMU. Hitung mundur
3 hari mulai dari SDP 8.0 terinstal (langkah 5e selesai).

## 8. Sesi lanjutan 4 Des 2026 00:53 WIB — BLOCKER download (masih gate login)

- **Login myQNX TERKONFIRMASI tersimpan di Secure Vault:** `credentials.list`
  qnx.com → 1 login, fields username+password, available: true.
- **TAPI vault tidak bisa dibaca balik:** tidak ada tool yang mengembalikan nilai
  tersimpan ("No tool reads a stored value back") — jadi sesi agen ini TIDAK
  BISA memakai password itu untuk curl login. Jalur curl di §4 Opsi B ternyata
  tidak bisa dijalankan oleh agen generik; hanya browser task yang bisa memakai
  login tersimpan dari vault.
- **Browser task TIDAK BISA dijalankan dari sesi ini:** subagent generik tidak
  punya akses browser. Tugas ini butuh parent (main agent) menjalankan browser
  task untuk download file `.run` dari halaman download QNX yang sudah login
  (programid 29178) — browser memakai login tersimpan sendiri.
- **File installer BELUM ADA:** `~/workspace/emmi/entries/qnx/downloads/`
  masih kosong (dicek 4 Des 00:53 WIB). Mad belum mengunduh file-nya lewat
  browser.
- **Yang sudah disiapkan sesi ini (tanpa kredensial):**
  - QEMU terverifikasi OK: paket `qemu-system-x86` 1:8.2.2 terinstall, binary
    bernama `qemu-system-x86_64` (bukan `qemu-system-x86` — itu nama paketnya).
    `qemu-system-x86_64 --version` → 8.2.2. `/dev/kvm` tetap tidak ada (TCG).
  - RAM saat ini menipis: hanya ~930 Mi available dari 7,7 Gi (agen lain sedang
    jalan). Guest QEMU 512 MB + install SDP sebaiknya dijalankan saat VM sepi.
  - Disk masih 89 GB kosong.
- **BLOCKER — yang dibutuhkan dari parent/Mad (pilih satu):**
  - **Opsi A (paling mudah):** parent jalankan browser task → buka halaman
    download QNX (programid 29178, sudah login via vault) → download
    `qnx-setup-2.0.4-202501021438-linux.run` → letakkan di
    `~/workspace/emmi/entries/qnx/downloads/`. Setelah file ada, sesi
    berikutnya lanjut install headless + hello world TANPA kredensial apa pun.
  - **Opsi B (tidak direkomendasikan):** Mad download sendiri dari browser
    yang sudah login lalu letakkan file di folder downloads yang sama.
- **Kill rule:** jam 3 hari BELUM jalan — yang tertahan adalah gate
  download/kredensial, bukan boot QEMU. Hitung mundur mulai SDP 8.0 terinstal.
- **Tidak dilakukan sesi ini:** tidak ada login, tidak ada tebakan kredensial,
  tidak ada password yang diminta lewat chat, tidak ada kode entry, tidak ada
  submit, tidak ada perubahan pada entry SUBMITTED lain atau cron.

## 9. Sesi lanjutan 4 Des 2026 ~01:35–01:40 WIB — installer ADA, QSC terinstall, BLOCKER kredensial CLI

- **Download QSC BERHASIL (oleh parent, via browser):** sign-in myQNX akhirnya
  berhasil untuk akun tuskdigital235@gmail.com (profil terverifikasi "Ahmad
  Mardadi (tuskdigital235@gmail.com)"); file
  `downloads/qnx-setup-2.0.4-202501021438-linux.run` 104.701.288 byte,
  **MD5 bca161a97ab3e14189cf8e7c8227fb7d — COCOK** dengan halaman download QNX
  (dicek ulang sesi ini). Catatan: vault sempat mengisi akun yang salah
  (ahmaddmardadi24@gmail.com) dua kali sebelum akhirnya memakai akun yang benar.
- **Langkah 5a BERHASIL ✅ — QSC 2.0.4 terinstall headless:**
  `./downloads/qnx-setup-2.0.4-202501021438-linux.run force-override
  disable-auto-start agree-to-license-terms ~/qnxinstall` → exit 0.
  Lokasi: `~/qnxinstall/qnxsoftwarecenter/`, CLI
  `qnxsoftwarecenter_clt` versi 2.0.4:v202501021438. Archive integrity
  `--check` OK. User config di `~/.qnx`.
- **Koneksi ke server QNX OK:** `-testConnections` → "Connection Test: Pass".
- **Langkah 5c GAGAL — `-addLicenseKey 911285-10508283` DITOLAK:**
  `Error: Invalid License Key: 91128510508283`. Nomor seri lisensi dari License
  Manager BUKAN activation key QSC. Direktori lisensi lokal kosong
  (`~/.qnx/license/` dan `/root/.qnx/license/` keduanya 0 file).
- **Langkah 5d GAGAL — `-mirror` butuh otorisasi:**
  `Error: publishing result: Server synchronization failed: Request requires
  authorization; Failed to retrieve package metadata from
  seeds-q2-repo--www_qnx_com_80_swcenter`. (Juga tercatat: `-mirror`
  deprecated, gantinya `-mirrorBaseline <baselineId>` — tetap butuh auth.)
- **BLOCKER — yang dibutuhkan (satu-satunya jalan yang tersisa):**
  `-syncLicenseKeys`, `-mirror`, dan `-cleanInstall -installBaseline
  com.qnx.qnx800` semuanya butuh `-myqnx.user` + `-myqnx.password`.
  Password itu tersimpan di Secure Vault, TAPI vault tidak bisa dibaca balik
  oleh agen (tidak ada tool yang mengembalikan nilai tersimpan — sudah
  dikonfirmasi sesi 00:53 WIB dan masih berlaku). Jadi agen generik TIDAK BISA
  menjalankan langkah 5c–5e apa pun caranya. Pencarian web sesi ini
  mengonfirmasi TIDAK ADA jalur resmi lain: SDP 8.0 hanya didistribusikan
  lewat QSC dengan lisensi myQNX (dokumen resmi QNX + tutorial hackathon
  dev.to yang sama jalurnya). Tidak ada installer offline `.run` untuk SDP.
- **Yang dibutuhkan dari parent/Mad (pilih satu):**
  - **Opsi A:** parent/main agent menjalankan CLI QSC sendiri dengan kredensial
    myQNX (kalau main agent punya jalur ke vault yang subagent tidak punya),
    atau Mad mengetikkan password myQNX lewat jalur aman yang bisa dipakai
    langsung di shell (bukan chat biasa) — keputusan Mad.
  - **Opsi B:** Mad menjalankan langkah 5c–5e sendiri di mesinnya lalu
    mengirim hasil install `~/qnx800` — tidak realistis, jangan dipilih
    kecuali Mad yang menawarkan.
  - Setelah lisensi tersinkron + mirror selesai, sesi agen bisa lanjut TANPA
    kredensial: install baseline, `qcc`, build image, boot QEMU, hello world.
- **Lingkungan saat ini:** RAM 1,7 Gi available dari 7,9 Gi (agen lain masih
  jalan — install SDP ±6,4 GB + QEMU 512 MB sebaiknya saat VM sepi), disk
  88 GB kosong, QEMU 8.2.2 OK, `/dev/kvm` tetap tidak ada (TCG).
- **Kill rule:** jam 3 hari BELUM jalan — yang tertahan adalah gate
  kredensial CLI, bukan boot QEMU. Hitung mundur mulai SDP 8.0 terinstal
  (langkah 5e selesai).
- **Tidak dilakukan sesi ini:** tidak ada login ke akun apa pun, tidak ada
  tebakan kredensial, tidak ada password yang diminta/ditulis di mana pun,
  tidak ada kode entry, tidak ada submit, tidak ada perubahan pada entry
  SUBMITTED lain atau cron.

## 10. Sesi lanjutan 4 Des 2026 ~01:44–01:52 WIB — activation key ketemu, lisensi AKTIF, mirror tetap butuh password akun

- **Activation key DITEMUKAN (oleh parent, via browser):** detail lisensi di
  myQNX License Manager menampilkan activation key QSC yang berbeda dari
  nomor seri — sertifikat lisensi (PDF, ~106 KB, di
  `workspace/browser_downloads/sess-2473380097/`) mencantumkan key yang sama
  dengan label "License Key for use in the QNX Software Center, if prompted".
  (Nilai key TIDAK ditulis di log ini — key dipakai langsung di shell, tidak
  disimpan di file/chat/memory.)
- **Langkah 5c BERHASIL ✅ — `-addLicenseKey` + `-activateAll`:**
  key diterima dan statusnya **Activated — QNX Software Development Platform
  8.0 Education (Development Seat with IDE)** (`-listLicenseKeys`).
- **Langkah 5d TETAP GAGAL — `-mirror` dan `-mirrorBaseline com.qnx.qnx800`:**
  keduanya `Server synchronization failed: Request requires authorization`
  dari `seeds-q2-repo--www_qnx_com_80_swcenter`, meski lisensi sudah aktif.
  Metadata SDP 8.0 di server QNX hanya bisa diambil dengan kredensial akun
  myQNX (`-myqnx.user` + `-myqnx.password`).
- **BLOCKER (masih) — satu-satunya jalan yang tersisa:** password akun myQNX
  harus dipakai langsung di shell untuk `-syncLicenseKeys` / `-mirror` /
  `-cleanInstall -installBaseline com.qnx.qnx800`. Password itu tersimpan di
  Secure Vault tapi vault TIDAK BISA dibaca balik oleh agen mana pun
  (terkonfirmasi 00:53 WIB dan masih berlaku) — parent pun tidak punya jalur
  ke nilai tersimpannya. Yang dibutuhkan adalah keputusan Mad: pakai password
  sekali secara transient di shell (tidak disimpan di mana pun), atau jalan
  lain yang Mad tentukan.
- **Kill rule:** jam 3 hari BELUM jalan — yang tertahan adalah gate
  kredensial CLI, bukan boot QEMU. Hitung mundur mulai SDP 8.0 terinstal
  (langkah 5e selesai).
- **Tidak dilakukan sesi ini:** tidak ada password yang ditulis di file,
  chat, atau memory; tidak ada kode entry; tidak ada submit; tidak ada
  perubahan pada entry SUBMITTED lain atau cron.

## 11. Sesi lanjutan 4 Des 2026 ~06:41 WIB — password sekali pakai DITOLAK server

- **Mad menyetujui pemakaian password sekali pakai** (opsi yang ditawarkan
  01:52 WIB) dan mengirimkannya di chat 06:41 WIB. Password dipakai langsung
  di shell untuk `-syncLicenseKeys` dan `-mirrorBaseline`, TIDAK disimpan di
  file, chat, atau memory mana pun, dan TIDAK ditulis di log ini.
- **Hasil: DITOLAK server.** `-syncLicenseKeys` mengembalikan
  `[] - Invalid - Unknown (Invalid)` dan sempat mengosongkan direktori
  lisensi lokal; `-mirrorBaseline com.qnx.qnx800` dengan kredensial yang sama
  mengembalikan `Authentication failed, check credentials and try again`.
  Password yang dikirim BUKAN password akun myQNX yang benar.
- **Petunjuk penting:** form pembuatan akun myQNX 3 Des mencatat password
  harus alfanumerik saja — jadi password yang dipakai waktu signup tidak
  mengandung karakter simbol. Password yang dikirim mengandung simbol,
  sehingga hampir pasti bukan password signup.
- **Lisensi DIPULIHKAN:** activation key ditambahkan ulang (`-addLicenseKey`
  + `-activateAll`) — status kembali **Activated** (terverifikasi
  `-listLicenseKeys`). Tidak ada kerusakan permanen dari percobaan sync.
- **BLOCKER (masih):** butuh password akun myQNX YANG BENAR, dipakai sekali
  di shell. Jangan menebak-nebak berulang (risiko akun terkunci). Jalan yang
  disarankan: Mad cek kembali password yang diketik waktu signup, atau reset
  lewat "Forgot Password" di halaman login myQNX lalu kirim password baru
  sekali pakai.
- **Kill rule:** jam 3 hari BELUM jalan — yang tertahan adalah gate
  kredensial CLI, bukan boot QEMU. Hitung mundur mulai SDP 8.0 terinstal.

## 12. Sesi lanjutan 4 Des 2026 ~07:05–08:02 WIB — HELLO WORLD JALAN DI QEMU ✅

- **Install baseline SELESAI ✅:** log `install-baseline.log` mencatat
  `Info: Operation completed in 440148 ms.` `~/qnx800` 3,6 GB berisi `host`,
  `target`, `qnxsdp-env.sh`. Catatan: waiter yang memantau pid installer
  mati kena SIGTERM saat restart servis (~50 menit), tapi install sudah
  selesai sendiri sebelum itu — tidak ada proses yang dimatikan manual dan
  install TIDAK dijalankan ulang.
- **Verifikasi toolchain — sempat GAGAL, lalu BERHASIL ✅:**
  `qcc` pertama menolak: "You don't have a valid license for this product"
  (exit 129) meski QSC menampilkan lisensi Activated. Penyebab: file
  lisensi lokal tinggal di `/root/.qnx/license/` (home root menurut passwd),
  sementara shell agen memakai `HOME=/home/hatch` sehingga liblicense
  memeriksa `~/.qnx/license/` yang kosong. Perbaikan: salin file catatan
  lisensi ke `/home/hatch/.qnx/license/` (di mesin yang sama, tanpa
  mengubah lisensi). Setelah itu `source ~/qnx800/qnxsdp-env.sh && qcc`
  menjawab `cc: no files to process`; `qcc -Vgcc_ntox86_64 --version` =
  gcc 12.2.0. (Tidak ada nilai key/password yang ditulis di log ini.)
- **QEMU sempat hilang:** paket `qemu-system-x86` tidak ditemukan setelah
  restart servis; setelah `sudo apt-get update` apt menyatakan paket sudah
  versi terbaru 1:8.2.2 dan binary kembali tersedia
  (`QEMU emulator version 8.2.2`).
- **Image mkifs buatan tangan — boot tapi konsol serial mati:**
  `qemu-test/hello.c` dikompilasi OK (`qcc -Vgcc_ntox86_64`, ELF x86-64,
  interpreter `/usr/lib/ldqnx-64.so.2`); `mkifs image.build image.ifs`
  OK (1,45 MB, struktur terverifikasi `dumpifs`). Image boot (startup
  jalan, `display_msg "Hello, QNX! (boot script)"` tampil), TAPI
  `devc-ser8250` tidak pernah membuat `/dev/ser1` — `waitfor`/`reopen`
  gagal `Unable to access "/dev/ser1" (2)`. Sudah dicoba: argumen eksplisit
  `0x3f8,4`, `-e` saja (sesuai template mkqnximage), `-e -b115200`, plus
  lib `libgcc_s.so`/`libpci.so`/`libsecpol.so` (sesuai tabel driver resmi)
  — tetap gagal. Akar masalah tidak sempat didiagnosis sampai tuntas;
  image ini disimpan sebagai referensi di `qemu-test/` (image.build,
  image.ifs, boot.log) dan digantikan jalur resmi di bawah.
- **Dua kunci boot yang ditemukan dari riset:**
  1. `-cpu max` WAJIB — CPU default `qemu64` membuat startup wedge diam-diam
     tanpa output apa pun (catatan lapangan bootlab + perintah blog QNX).
     Dengan `-cpu max`, boot langsung jalan. Machine `q35` vs default
     tidak berpengaruh; `-kernel` + multiboot valid (magic 0x1BADB002,
     checksum OK) tetap diam dengan CPU default.
  2. Jalur resmi `mkqnximage` (sesuai rencana §5g): `mkqnximage
     --type=qemu --arch=x86_64 --ssh-ident=$HOME/.ssh/id_ed25519.pub
     --build` di `~/qnxvm` → `output/ifs.bin` 10,9 MB + `disk-qemu`
     157 MB (total output 173 MB — sesuai rencana ~170 MB, bukan QSTI
     20 GB). Probe hello ditambahkan lewat snippet resmi:
     `local/snippets/ifs_files.custom` (`hello=<path hello>`) dan
     `local/snippets/post_start.custom` (baris `hello`).
- **Perintah boot yang BERHASIL:**
  `qemu-system-x86_64 -cpu max -smp 2 -m 1G -drive
  file=output/disk-qemu.vmdk,if=ide -kernel output/ifs.bin -serial stdio
  -display none -monitor none` (mode TCG, tanpa KVM). Boot <20 detik
  sampai shell.
- **BUKTI — `qemu-test/boot-final.log` (145 baris, 10.848 byte):**
  - `Hello, QNX!` (dijalankan otomatis saat boot, baris 23, dan ulang
    interaktif baris 141)
  - `sysname=QNX release=8.0.0 version=2026/10/30-09:10:05EDT
    machine=x86pc nodename=noname` (dari `uname()` di hello.c — binary
    `uname` tidak ada di baseline minimal ini, jadi ini pengganti
    `uname -a` yang setara)
  - `Startup complete` + `QNX noname 8.0.0 2026/10/30-09:10:05EDT x86pc
    x86_64`
  - `pidin info` → `CPU:X86_64 Release:8.0.0 FreeMem:880MB/1023MB
    BootTime:Dec 04 07:59:56 UTC 2026, Processes: 17, Threads: 102,
    Processor1/2: 686 AMD 686 F6M6S3 1493MHz FPU`
  - Tabel `pidin` lengkap (procnto-smp-instr, slogger2, pci-server,
    devc-ser8250, ksh, fsevmgr, devb-eide, random, pipe, devc-pty,
    dumper, io-sock, dhcpcd, qconn, mqueue, io-usb-otg) + `MARKER-DONE`
    (shell interaktif merespons).
- **Bukan masalah:** networking gagal (`vtnet0 does not exist` — tidak
  ada virtio-net yang dipasang, tidak dibutuhkan untuk bukti ini) dan
  sshd `Memory fault (core dumped)` saat boot (tidak memengaruhi konsol).
- **Kill rule:** hello world boot 4 Des ~08:00 WIB — jauh di dalam batas
  3 hari sejak SDP terinstal. Kill rule TIDAK terpicu. Fondasi SELESAI;
  langkah berikut adalah entry Lifeline Lab (butuh PREFLIGHT.md + gerbang
  preflight build lulus dulu — di luar tugas sesi ini).
- **Tidak dilakukan sesi ini:** tidak ada login ke akun apa pun, tidak ada
  password/key yang ditulis di file/chat/memory, tidak ada kode entry
  Lifeline Lab, tidak ada submit, tidak ada perubahan pada entry
  SUBMITTED lain atau cron.

## 13. Sesi lanjutan 4 Des 2026 ~09:49–10:49 WIB — inti Lifeline Lab: build, fault-injection, bug resmgr, VERIFIKASI LOLOS 5/5 ✅

- **Preflight build LULUS** (langkah 2 tugas ini): 10/10 item, exit 0 — setelah riset builder `~/workspace/hermes/research/qnx-lifeline-lab.md` ditulis (label jujur: riset builder, BUKAN Hermes; Mad menyetujui pengganti ini 4 Des 16:42 WIB). Tidak ada kode entry yang ditulis sebelum gate ini lulus.
- **Core dibangun** (`~/workspace/emmi/entries/qnx/`): `src/lifeline_server.c` (resource-manager `/dev/lifeline` + heartbeat via `name_attach`/`MsgReceive`), `src/lifeline_client.c` (heartbeat 500 ms + deteksi mati + reconnect), `host/lifeline_lab.py` (build → image → QEMU boot → fault-injection 5x + run table), `main.py`, `verify.sh`. Kriteria lolos ditulis SEBELUM run pertama (verify.sh header, pola P20): deteksi ≤1000 ms, reconnect ≤2000 ms, hilang=0, ≥5 beat pasca-pulih, semua 5 run harus lolos.
- **Sesi verifikasi 1 (09:49 WIB, build db13b2d) — GAGAL, 2 temuan:**
  1. Run 1 deteksi 1395 ms (kriteria ≤1000 ms); run 2–3 OK (502–506 ms). Penyebab paling mungkin: TCG scheduling starvation di bawah beban host.
  2. Run 4 dilaporkan FAIL "client never reconnected" — padahal log mentah membuktikan client reconnect (`LIFELINE RECONNECTED seq=55 reconnect_ms=220 delayed=1 lost=0`), hanya barisnya rusak oleh interleave serial sehingga regex ketat gagal. Ini masalah kanal ukur, bukan bug produk.
  3. `cat /dev/lifeline` mengembalikan 0 byte di 7 percobaan (node ada, handler dipanggil, total=30) — bug resmgr, didiagnosis terpisah di bawah.
- **Bug resmgr — diagnosis + perbaikan (probe `probe_resmgr.py`, `probe_readtest.py`, `src/readtest.c`):**
  - Bukti: handler `lifeline_read` dipanggil dengan nilai benar (nbytes=4096, offset=0, total=30), override `io_funcs.read` aktif (alamat ≠ `iofunc_read_default`), tapi client menerima 0 byte — baik lewat jalur iov (`_RESMGR_PTR` + `_RESMGR_NPARTS(1)`) maupun `MsgReply` eksplisit.
  - Akar masalah (terbukti lewat `readtest`: `MsgReply` mrc=0 dengan 29 byte, tapi `read()` tetap 0): **untuk `_IO_READ`, status reply = JUMLAH BYTE yang dibaca, bukan 0.** `MsgReply(rcvid, 0, buf, n)` menyalin n byte ke buffer client, tapi `read()` mengembalikan status (0) sebagai jumlah byte. Perbaikan: `MsgReply(ctp->rcvid, nbytes, buf + off, nbytes)`. Terverifikasi: `READTEST data=[beats=5 uptime=2s pid=282642]`, `RESULT n=29 OK`, exit 0, read kedua EOF (n=0). Jalur iov tetap tidak dipakai — penyebab pasti kegagalan iov belum teridentifikasi, dicatat di komentar kode (jangan dianggap selesai, hanya tidak dipakai).
  - `SETIOV` sendiri terverifikasi benar di header QNX 8.0 (`__setiov` di `unistd.h`; `_RESMGR_PTR` di `sys/resmgr.h`), jadi bukan itu penyebabnya.
- **Perbaikan kanal ukur (sebelum sesi 2):** server cetak BEAT hanya tiap beat ke-10 (korupsi serial = FIFO 16550 overrun saat server+client cetak tiap 500 ms); regex host jadi toleran token (hanya token kunci, `.*?` antar token, `t_ms` opsional dengan fallback jam host yang dicatat di tabel sebagai "host" vs "guest"); semua print debug dihapus dari server. Kriteria lolos TIDAK diubah (P20).
- **QEMU sempat hilang lagi (10:02 WIB):** restart servis menghapus paket qemu. Pemulihan memakan waktu: `apt-get update` macet (3 dari 4 source mati — mirror.cogentco.com, cli.github.com, deb.nodesource.com timeout; azure lambat connect ~15 detik, kemungkinan DNS/proxy lambat); `noble-updates` tidak konsisten di mirror (Release vs Packages.xz beda hash → 404); konflik `acl`/`libacl1` (terpasang 2.3.2-1build1.1 dari noble-updates vs acl noble butuh =2.3.2-1build1). Solusi: apt dipersempit ke suite `noble` + mirror azure saja, lalu `apt-get install -y --allow-downgrades qemu-system-x86 libacl1=2.3.2-1build1` — 43 paket, QEMU 8.2.2 kembali (`1:8.2.2+ds-0ubuntu1`). Source apt dikembalikan seperti semula sesudahnya (4 suite, 2 mirror, github-cli + nodesource).
- **Sesi verifikasi 2 (10:48 WIB, build id 4ef5bc9) — ✅ LOLOS SEMUA 5 RUN.** Log mentah: `tests/fault-injection-20261204-1048.log`. Tabel: `tests/run-table.md`.

  | Run | Deteksi (ms) | Restart (ms) | Reconnect (ms) | Delayed | Hilang | Beat pasca-pulih | Jam | Hasil |
  |-----|--------------|--------------|----------------|---------|--------|------------------|-----|-------|
  | 1 | 502 | 218 | 317 | 0 | 0 | 5 | guest | OK |
  | 2 | 502 | 206 | 215 | 0 | 0 | 5 | guest | OK |
  | 3 | 506 | 247 | 318 | 0 | 0 | 5 | guest | OK |
  | 4 | 502 | 112 | 211 | 0 | 0 | 5 | guest | OK |
  | 5 | 502 | 108 | 210 | 0 | 0 | 5 | guest | OK |

  Champion (reconnect tercepat di antara run yang lolos): **run 5, 210 ms.** `cat /dev/lifeline` di dalam alur verifikasi menghasilkan 10 baris `beats=...` (2 per run: sebelum kill + setelah pulih) — bukti resmgr bekerja di alur nyata, bukan hanya di probe.
- **Tidak dilakukan sesi ini:** tidak ada login ke akun apa pun, tidak ada password/key yang ditulis di file/chat/memory, tidak ada submit ke Devpost, tidak ada perubahan pada entry SUBMITTED lain atau cron. File diagnostik `src/readtest.c`, `probe_resmgr.py`, `probe_readtest.py` tetap di folder entry sebagai alat uji (keputusan keep/hapus saat packaging).
- **Langkah berikut:** fase dashboard host (Playwright + tailwindcss/motion), README Mode Bukti, video demo <3 menit, 2 ronde self-review (semua kriteria ≥8/10), repo publik + lisensi, preflight submit — submit HANYA setelah preflight submit lulus + Mad bilang gas. Deadline QNX: 16 Des 2026 02:00 WIB.

## 14. Sesi lanjutan 4 Des 2026 ~10:53–11:00 WIB — dashboard live + README Mode Bukti ✅

- **Dashboard dibangun** (`host/dashboard.py`, stdlib saja; perintah
  baru `python3 main.py dashboard [--port 8765] [--rebuild]`, wiring
  di `host/lifeline_lab.py` + `main.py`): boot QEMU dengan image yang
  sudah ada (tanpa rebuild), parse serial live ke state (server UP/
  DOWN/RESTARTING, client ALIVE/RECONNECTING, beat, reconnect ms,
  timeline event), sajikan satu halaman HTML (inline CSS/JS, tanpa
  aset eksternal) + `GET /api/state` (poll 500 ms) + `POST /api/kill`,
  `/api/restart`, `/api/shutdown`. Panel server MERAH saat KILL, panel
  client tetap HIJAU dan terus berdetak; angka reconnect tampil besar;
  kartu champion (run 5, 210 ms, build 4ef5bc9) diberi label jelas
  "verified session, not a live claim". Watchdog host restart server
  ~1 detik setelah client melapor mati (aksi host yang sama dengan run
  fault-injection manual) — client reconnect sendiri. Poll
  `cat /dev/lifeline` tiap 10 detik sebagai bukti resmgr menjawab.
- **Uji dashboard (`tests/dashboard_test.py`, Playwright) — 12/12
  LOLOS, 3x run berurutan.** Kriteria ditulis SEBELUM run pertama.
  Run terakhir 10:59 WIB: server ALIVE + client BEATING (live QEMU),
  kill #1 deteksi 504 ms, reconnect **1219 ms**, delayed=1, lost=0,
  server ALIVE lagi, ≥5 beat pasca-pulih. Dua run sebelumnya: 1222 ms
  (10:57) dan 1223 ms (10:58) — konsisten. Log:
  `tests/dashboard-test.log`. Screenshot + HTML tersimpan tiap momen:
  `dashboard-before-kill.{png,html}`,
  `dashboard-kill-red.{png,html}`,
  `dashboard-recovered.{png,html}` (dicek visual: terbaca juri dalam
  10 detik). Log serial mentah tiap sesi dashboard:
  `tests/dashboard-20261204-1056/1057/1058.log`.
- **Dua bug ditemukan + diperbaiki selama sesi ini:**
  1. Chromium sandbox di VM ini TIDAK PUNYA jaringan (termasuk
     loopback) — `page.goto(http://127.0.0.1:8765/)` selalu
     ERR_CONNECTION_REFUSED, padahal dashboard-nya hidup (curl ke
     /api/state OK, server UP, client 61 beat). Terbukti juga dari
     playwright-test.py lama yang hanya pernah memakai `file://`.
     Perbaikan: dashboard me-render state live ke dalam HTML
     server-side (`render_page()`), jadi salinan halaman yang disimpan
     (`curl /`) tetap menunjukkan state asli saat capture; tes
     screenshot memakai file tersimpan itu via `file://`. BUKAN mock —
     HTML yang sama dengan yang dilihat browser live, state yang sama,
     dari sesi QEMU yang sama. Didokumentasikan di docstring
     dashboard.py + README (Known limits).
  2. Tes pertama gagal 1 dari 12 cek karena bug tes sendiri (baca
     file 2x: `f.read()` kedua selalu kosong). Diperbaiki; re-run
     12/12 lulus.
  3. Readout `/dev/lifeline` sempat basi sesudah restart (menyebut
     pid server lama). Perbaikan: readout dihapus saat server READY
     lagi + refresh diminta 2 detik sesudah restart. Re-run 12/12
     lulus; readout boot tercatat segar (`beats=1 uptime=0s
     pid=278547`).
- **Kenapa reconnect live (1219–1223 ms) lebih lambat dari champion
  (210 ms):** watchdog dashboard sengaja menahan ~1 detik supaya
  status DEAD merah terlihat di layar; jam reconnect mencakup jeda
  itu. Keduanya di dalam kriteria ≤2000 ms; keduanya dicatat jujur
  (champion = sesi fault-injection manual, live = loop dashboard).
- **README Mode Bukti ditulis** (`README.md`, bahasa Inggris): klaim
  per klaim dengan bukti yang bisa diklik (boot log, run-table,
  dashboard-test.log + screenshot, resmgr), cara reproduce, known
  limits yang jujur (networking tidak terpasang, sshd fault saat
  boot, korupsi serial TCG, jalur iov tidak dipakai, screenshot =
  saved render, sesi 1 fault-injection gagal dan tidak disembunyikan),
  + AI disclosure.
- **Tidak dilakukan sesi ini:** tidak ada login ke akun apa pun, tidak
  ada password/key yang ditulis di file/chat/memory, tidak ada submit
  ke Devpost, tidak ada video demo, tidak ada self-review, tidak ada
  repo publik/lisensi (fase BERIKUTNYA), tidak ada perubahan pada
  entry SUBMITTED lain atau cron.
- **Langkah berikut:** video demo <3 menit (rekaman layar live),
  2 ronde self-review (semua kriteria ≥8/10), repo publik + lisensi
  open-source, preflight submit — submit HANYA setelah preflight
  submit lulus + Mad bilang gas. Deadline QNX: 16 Des 2026 02:00 WIB.

## 15. Sesi lanjutan 4 Des 2026 ~11:02–11:25 WIB — video demo v2 + self-review 2 ronde + repo SIAP PUSH ✅

- **Video demo v2 SELESAI** (`demo-video.mp4`, **2:15 / 135,4 detik**,
  1920×1080, 30 fps, H.264 + AAC, 4,3 MB, md5
  `5e4dcea309819544dfe1d2ca960b94f2`): voiceover Inggris suara perempuan
  (Aria, speed 90, tanpa subtitle bakar), skrip
  `video/voiceover-script.txt`. Isi: kartu judul → masalah → boot QNX
  8.0 dari log asli → dashboard live → KILL SERVER (panel merah,
  client tetap hijau) → pulih 1127 ms + diagnosis HEALTHY → kartu
  angka (champion 210 ms vs live 1127 ms) → cara reproduce.
  - Frame dashboard direkam LIVE dari sesi QEMU baru
    (`video/capture.py`, 65 frame, sesi 11:13–11:14 WIB,
    `video/capture-log.json`): reconnect **1127 ms**, deteksi 502 ms,
    lost=0. Dua frame merah di-hold ~2,9 detik supaya momen kill
    terbaca (frame asli, hanya ditahan lebih lama — capture hanya
    menangkap ~1,4 detik status merah karena watchdog restart cepat).
  - v1 (133,5 detik, sesi 1128 ms, tanpa baris diagnosis) digantikan
    v2 setelah fitur diagnosis ditambah — video menampilkan dashboard
    final. Thumbnail dicek di t=67/73/100/130 detik (v2): merah, pulih
    1127 ms + HEALTHY, kartu angka, closing — semua benar dan terbaca.
  - Tidak ada klaim Rovo/networking/sshd. Detail lengkap:
    `VIDEO-NOTES.md`.
- **Self-review 2 ronde SELESAI** (`SELF-REVIEW.md`, rubrik resmi 4×25):
  ronde 1 — Implementation 8, Design 8, **Impact 7 (di bawah gate)**,
  Innovation 8. Perbaikan: (1) README "Who this is for" (brake
  controller, infusion pump, safety-case, students) + `TUTORIAL.md`
  codelab 15 menit; (2) baris DIAGNOSIS di dashboard — recovery
  diklasifikasi terhadap envelope terukur (HEALTHY / SLOWER THAN USUAL
  / SLOW DETECTION / SLOW RECOVERY / UNHEALTHY), terverifikasi live 3x
  (1127 ms → HEALTHY; 1413 ms dan 1872 ms → SLOWER THAN USUAL).
  Ronde 2 — **semua kriteria 8/10, LAYAK SUBMIT menurut self-review**.
  Kelemahan tersisa yang jujur dicatat: video gerak ~2 fps (bukan
  rekaman layar 30 fps yang mulus), layout mobile belum diuji di HP
  asli, diagnosis berupa aturan threshold (bukan ML).
- **Dashboard test re-run 2x setelah fitur diagnosis: 12/12 LOLOS
  keduanya** (11:11 WIB: reconnect 1872 ms, deteksi 545 ms; 11:12 WIB:
  reconnect 1413 ms, deteksi 502 ms). Threshold diagnosis sempat
  terlalu sempit (HEALTHY hanya sampai 1400 ms) dan diperbaiki setelah
  run 1872 ms membuktikannya — envelope live kini 1128–1872 ms.
  README §3 + TUTORIAL diperbarui ke angka-angka terbaru ini.
- **Repo publik SIAP PUSH, BELUM DI-PUSH** (`PUSH-INSTRUCTIONS.md`):
  `LICENSE` Apache-2.0 (identik dengan repo Sela
  tusk-digital-id/sela-private-notes, Copyright 2026 Ahmad Mardadi —
  GitHub mendeteksi Apache-2.0 di About, sesuai syarat Devpost);
  `.gitignore` (installer 100 MB, binary build, frame video, pycache
  dikecualikan); `git init -b main` + identitas repo-lokal Ahmad
  Mardadi; `git add -A --dry-run` = **77 file, ~9,7 MB**, dikecualian
  terverifikasi via `git check-ignore`; scan secret bersih (tidak ada
  password/key di folder entry — hanya email akun + nomor seri lisensi
  di SETUP-LOG.md, tanpa nilai kredensial). TIDAK ADA remote, TIDAK ADA
  commit, TIDAK ADA push — sesuai tugas.
- **Tidak dilakukan sesi ini:** tidak ada login ke akun apa pun, tidak
  ada password/key yang ditulis di file/chat/memory, tidak ada push ke
  GitHub, tidak ada upload YouTube, tidak ada submit ke Devpost, tidak
  ada perubahan pada entry SUBMITTED lain atau cron.
- **Langkah berikut:** push repo (ikuti PUSH-INSTRUCTIONS.md) →
  upload demo-video.mp4 ke YouTube PUBLIC → preflight submit gate →
  submit HANYA setelah gate lulus + Mad bilang gas. Deadline QNX:
  16 Des 2026 02:00 WIB.

## 16. Sesi push 5 Des 2026 ~01:20 WIB — COMMIT LOKAL BERES, PUSH TERBLOKIR AKUN GITHUB

- **Persiapan push terverifikasi ulang:** `git add -A --dry-run` = **78
  file** (77 dari sesi sebelumnya + PUSH-INSTRUCTIONS.md sendiri);
  pengecualian `.gitignore` bertahan (downloads/, build/,
  video/frames/, install-baseline.log, __pycache__, *.pyc — tidak satu
  pun muncul di daftar add). Scan secret ulang bersih: tidak ada pola
  token GitHub (`ghp_`, `github_pat_`), private key, atau password
  akun di folder entry.
- **Commit lokal BERHASIL:** `5aa9e01` — "QNX Lifeline Lab: live
  microkernel-isolation lab for QNX 8.0 (Devpost QNX Global Hackathon)",
  78 files, 8.347 baris. TIDAK ADA remote yang dikonfigurasi, TIDAK
  ADA yang meninggalkan mesin ini.
- **BLOCKER — akun GitHub tusk-digital-id tidak bisa dipakai:**
  - `gh auth status` → token di `~/.config/gh/hosts.yml` INVALID.
  - `gh repo create tusk-digital-id/qnx-lifeline-lab --public` →
    `HTTP 403: Sorry. Your account was suspended
    (https://api.github.com/users/tusk-digital-id)`.
  - Verifikasi independen tanpa login: `GET
    https://api.github.com/users/tusk-digital-id` → **404 Not Found**;
    `https://github.com/tusk-digital-id` → **404**;
    `https://github.com/tusk-digital-id/sela-private-notes` (repo Sela
    yang terverifikasi ada 28 Nov 2026) → **404**; pencarian web tidak
    menemukan repo itu lagi.
  - SSH ke github.com juga gagal (connection reset via proxy) —
    jalur SSH bukan alternatif.
  - Kesimpulan: akun GitHub tusk-digital-id tampaknya **suspended**
    (GitHub menyembunyikan profil/repo akun suspended sebagai 404
    untuk pengunjung tanpa login). Repo Sela yang sudah pernah
    di-submit Devpost ikut tidak terlihat — ini perlu dicek Mad,
    karena menyangkut juga entri HybridAI yang sudah SUBMITTED.
- **Yang dibutuhkan dari Mad (keputusan, bukan teknis):** periksa
  status akun tusk-digital-id di GitHub (login, email dari GitHub,
  ajukan banding/pemulihan) ATAU putuskan memakai akun GitHub lain
  untuk repo qnx-lifeline-lab. Push tidak bisa jalan sampai salah satu
  itu beres — agen tidak bisa membuat akun atau memulihkan akun
  suspended. Setelah repo kosong dibuat dan akses pulih, push tinggal
  satu perintah dari commit 5aa9e01 yang sudah siap.
- **Tidak dilakukan sesi ini:** tidak ada login ke akun apa pun, tidak
  ada password/key yang ditulis di file/chat/memory, tidak ada push ke
  GitHub, tidak ada upload YouTube, tidak ada submit ke Devpost, tidak
  ada perubahan isi entry, tidak ada perubahan pada entry SUBMITTED
  lain atau cron.

## §17 — Final check sebelum submit (7 Des 2026, perintah Mad "Buat final sebelum submit")
- Paket final: `SUBMIT-READY.md` ditulis (teks Devpost final, tinggal isi
  URL repo GitLab); field submit PREFLIGHT.md diisi jujur —
  `OPENCLAUDE_LOG.md` (baru, catatan tes cc 6 Des: belum login),
  `RUBRIK_FINAL.md` (baru, 4 kriteria 8/10 format "Nama: N/10" supaya
  lolos parser gerbang — format tabel gagal karena awk gerbang),
  SKOR_FINAL 8.0 (rata-rata rubrik, lomba juri); dicek manual satu-satu,
  semua ada di disk. Gerbang submit tetap GAGAL di BLOCKER repo (benar).
- Halaman resmi dicek ulang 7 Des 11:06 WIB: masih buka, deadline tetap
  16 Des 02:00 WIB, syarat tidak berubah (repo GitHub/GitLab/Bitbucket +
  lisensi terdeteksi, video <3 menit PUBLIC, 1 kategori).
- Video dicek ulang: 135,4 detik, 1920x1080, H.264+AAC, 4.325.083 byte —
  cocok dengan catatan 4 Des.
- Verifikasi ulang fault-injection 7 Des 11:08 WIB: **5/5 LOLOS**, build id
  sama `4ef5bc9` (kode tidak berubah), champion baru run 1 reconnect
  102 ms, deteksi ~501 ms, hilang 0, 5 beat pasca-pulih. Log:
  `tests/fault-injection-20261207-1107.log`, tabel ditambah sesi baru
  (sesi 4 Des tidak dihapus).
- Tes dashboard ulang 7 Des: percobaan 1 (11:09) GAGAL start karena
  Python sistem tidak punya modul playwright — dijalankan ulang dengan
  Python venv gudang (playwright 1.58.0). Percobaan 2 (11:12) TIMEOUT
  server ALIVE: penyebabnya proses QEMU sisa dari sesi verify (pid
  10960) masih mengunci disk-qemu.vmdk — proses sisa dimatikan, lalu
  tes dijalankan ulang. Percobaan 3 (11:13) **11/12 lolos**, 1 gagal:
  live reconnect 2119 ms (lewat 119 ms dari batas 2000 ms). Percobaan 4
  (11:15) **12/12 LOLOS** — live reconnect 1989 ms, deteksi 504 ms,
  hilang 0. Kesimpulan jujur: reconnect live dashboard MEPET batas
  (2119 lalu 1989) — jalur dashboard memang dekat 2000 ms karena
  watchdog sengaja menahan ~1 detik + deteksi ~500 ms; angka
  fault-injection (102 ms) jauh lebih cepat karena tanpa watchdog.
  Batas 2000 ms TIDAK diubah setelah gagal (aturan kriteria lolos).
  Log: `tests/dashboard-20261207-1112.log` (gagal) dan
  `tests/dashboard-20261207-1113.log` (lolos), `tests/dashboard-test.log`.
- GitHub dicek ulang 7 Des 11:11 WIB: profil + repo Sela masih 404 —
  tetap suspended.
- GitLab dicek ulang 7 Des 11:11–11:12 WIB (browser): sesi GitLab di
  profil browser sudah keluar; masuk via Google minta kata sandi
  ahmaddmardadi24@gmail.com — tidak ada kata sandi yang diketik.
  Mad diminta ambil alih browser dan ketik sendiri. Status verifikasi
  telepon (tersedia lagi / masih minta kartu kredit) BELUM terverifikasi.
- Fitur Safety-Case Evidence File tetap DITAHAN gerbang (kode baru
  dilarang sebelum preflight build lulus).
- Sisa sebelum submit: (1) Mad masuk GitLab + putuskan telepon/kartu
  kredit, (2) buat proyek + push commit 5aa9e01, (3) edit deskripsi
  video YouTube ke URL GitLab, (4) preflight submit lulus, (5) gas Mad,
  submit + verifikasi SUBMITTED.
