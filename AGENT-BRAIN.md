# AGENT-BRAIN — QNX Global Hackathon (Devpost, $50.000)

**Ditanam:** 2 Des 2026 (desain saja — belum daftar, belum submit, belum tulis kode entry, belum login ke mana pun)
**Sumber:** `~/workspace/emmi/devpost-qnx-research.md` (riset 29 Nov 2026), `~/workspace/emmi/agents/self-improve/agent-brain-devpost.md` (standar juara), `~/workspace/emmi/agent-brain/bank-ide/ide.md`, `~/workspace/emmi/agent-brain/larangan.md`
**Deadline:** Rab 16 Des 2026 02:00 WIB (15 Des 2026 14:00 ET). Sisa waktu saat desain: ~14 hari.
**Kategori target:** Developer Tooling & Host Tools (tepat 1 kategori).
**Konteks tim:** zero pengalaman embedded/RTOS, kuat Python/TypeScript/web, VM Linux tanpa QEMU (belum terpasang). Ini BUKAN alasan menurunkan bukti: entry tetap harus eksekusi nyata di QNX 8.0/QEMU, bukan mockup.
**Keputusan Mad 2 Des 2026 10:45 WIB:** TAKE QNX, skip PromptWars/Zyrelyx/Twilio. Kill rule: kalau hello-world di QEMU >3 hari, kill dan lapor jujur.

---

## FASE 1 — Rubrik 100 (kriteria resmi, bobot sama)

Sumber kriteria: https://qnx.devpost.com/rules §6 — 4 kriteria berbobot SAMA. Kriteria resmi selalu menang atas file ini.

| # | Kriteria resmi (apa adanya) | Bobot | Yang dinilai juri |
|---|---|---|---|
| 1 | Technological Implementation | 25 | Seberapa baik dibangun; seberapa efektif memakai QNX 8.0; engineering nyata; implementasi non-trivial yang benar-benar build/run di QNX |
| 2 | Design | 25 | Produk lengkap dan koheren, bukan sekadar PoC teknis |
| 3 | Potential Impact | 25 | Kasus kredibel dan spesifik untuk masalah nyata di pasar yang dilayani QNX, dan kenapa fondasi real-time seperti QNX pilihan yang tepat |
| 4 | Innovation & AI Creativity | 25 | Penggunaan QNX yang kreatif dan tidak obvious + pemahaman genuine atas problem space |
| | **TOTAL** | **100** | |

Catatan: ada Stage One pass/fail dulu (proyek cukup cocok tema + cukup memakai API/SDK yang diminta). Bonus yang bisa ditumpuk (1 Overall + 1 Bonus + Community Choice): Best Codelab/Tutorial $3.500, Best Use of QNX-specific Technologies $3.500. Konsep terpilih di bawah secara sengaja menarget bonus kedua (message passing + resource manager = teknologi QNX-spesifik).

### 5 hal yang HARUS kuat (kalau satu lemah, kalah dari embedded engineer)

1. **Bukti eksekusi nyata di QNX 8.0/QEMU, terukur.** Bukan klaim, bukan screenshot web. Minimal: binary native di-cross-compile `qcc`/SDP 8.0, boot QEMU, jalan, angka terukur (waktu reconnect ms, jumlah pesan, skenario lolos). Video <3 menit HARUS menunjukkan boot + jalan di QNX, bukan mockup host.
2. **Primitif QNX-native, bukan POSIX generik.** Message passing (`MsgSend`/`MsgReceive`/`MsgReply`), resource manager (`/dev/...`), isolasi proses microkernel. Inilah yang dinilai Implementation DAN bonus $3.500. Kode POSIX generik yang "kebetulan jalan di QNX" = skor Implementation rendah.
3. **Desain yang dipahami juri non-embedded dalam 10 detik.** Semua 5 entry benchmark adalah CLI/C-only tanpa UX yang bisa dibaca orang awam. Dashboard host + visual yang menjelaskan "apa yang terjadi di QNX" adalah pembeda utama kita (lihat Fase 2).
4. **Cerita dampak yang spesifik dan kredibel.** Bukan "membantu developer". Tapi: siapa yang rugi kalau proses QNX mati dan tidak ketahuan, di domain apa (otomotif/medis/robotik), dan kenapa isolasi microkernel QNX — bukan Linux monolitik — adalah jawabannya.
5. **Mode Bukti di semua klaim.** Setiap klaim di README/deskripsi/video ditempeli bukti yang bisa diklik/dicek juri (log QEMU, output terminal, angka, screenshot). Satu klaim tanpa bukti = pola gagal Sela/Deck/CareRoute (semua 7,4 — satu jalur diklaim tapi tidak terbukti jalan).

### Aturan submit (melanggar = jatuh/diskualifikasi)

- Repo PUBLIK (GitHub/GitLab/Bitbucket) + file lisensi open-source yang terdeteksi di About repo. Semua source + build+run instructions di dalam repo.
- Video demo <3 menit, PUBLIC di YouTube, menunjukkan proyek berfungsi di QNX (target yang dibangun).
- Build+run instructions WAJIB menyebut: versi QNX (8.0 / SDP 8.0 + build), target (QEMU x86_64/aarch64 — tulis yang benar-benar dipakai), toolchain (`qcc` + versi).
- Tepat 1 kategori: Developer Tooling & Host Tools.
- Karya baru 2 Nov–15 Des 2026 (atau update signifikan setelah 2 Nov, dijelaskan di submission).
- Semua materi submission dalam bahasa Inggris (atau ada terjemahan Inggris). SOP kenegaraan: platform asing = Inggris.
- Indonesia BOLEH ikut (tidak ada di daftar eksklusi: Brazil, Rusia, Crimea, Kuba, Iran, Korea Utara + OFAC). Usia 18+.
- JANGAN pilih: port automation (sudah dikuasai qnx-porter: 57 library, 1.332/1.366 tes lolos) atau telemetry (sudah ada rtcollector-qnx). Jangan submit web app saja — harus build/run di QNX 8.0.
- Tidak ada larangan AI di rules QNX (AI justru ada di nama kriteria 4). Tetap: kode harus karya sendiri/dipahami, disclose pemakaian AI tool di deskripsi supaya aman.
- Jangan daftar/submit apa pun sebelum Mad bilang gas (alur wajib Devpost).

---

## FASE 2 — Analisis benchmark (5 entry terkuat, dari riset)

### 3 pola juara yang sama di semua entry kuat

1. **Bukti eksekusi nyata, bukan pitch.** Semua cross-compile `qcc`/SDP 8.0 dan jalan di QEMU (atau Pi), dengan angka terukur: qnx-porter 57/61 library + 1.332/1.366 tes; MD-Confirm-RTOS 7 binary native; rtcollector-qnx jalan di Pi 4 + QEMU; Shadow Lap 5 proses + 7 skenario; SensorHub IFS 2.662.468 byte terverifikasi boot QEMU 8.2.2. Video menunjukkan boot/run asli.
2. **Primitif QNX-native, bukan POSIX generik.** Resource manager (SensorHub), message passing, kernel trace (rtcollector), isolasi multi-proses (Shadow Lap), attestation + Merkle journal (MD-Confirm). Ini yang dikejar bonus $3.500 QNX-specific Technologies.
3. **Celah nyata di ekosistem QNX + cerita safety/reliability.** Telemetry agent yang tidak ada di repo 3.500 paket QNX; porting library yang manual; update brake-controller yang berisiko; attestation frame kamera. Engineering dipasangkan dengan kasus "kenapa harus real-time QNX".

### Kelemahan mereka yang bisa diperbaiki (celah kita)

| Entry | Kelemahan yang bisa diserang |
|---|---|
| qnx-porter | CLI-only, tanpa UX visual. Kalau build gagal, user hanya dapat log mentah — tidak ada penjelasan "kenapa gagal dan apa yang harus dilakukan". Onboarding berat; juri non-embedded sulit menilai dalam 10 detik. |
| MD-Confirm-RTOS | Klaim yang jujur diakui belum terukur; frame sintetis, bukan kamera nyata; sangat kompleks dan berat direproduksi juri. Tidak ada antarmuka yang menjelaskan apa yang terjadi. |
| rtcollector-qnx | Mengumpulkan metrik mentah (latensi, interrupt) tapi tidak menginterpretasikan: tidak bilang "ini bahaya / ini normal / ini yang harus dilakukan". Tanpa AI/diagnosis, tanpa visualisasi yang bercerita. |
| Shadow Lap | Shadow mode hanya mencatat (log-only), tidak ada UI live; data lap Monza sintetis; narasi kuat tapi demo sulit dipahami tanpa latar otomotif. |
| QNX SensorHub | Sensor virtual saja (bukan sensor nyata), satu fungsi, tanpa visualisasi dan tanpa cerita dampak di luar "resource manager jalan". |
| **Pola umum (semua 5)** | **Design/UX = titik lemah bersama.** Tidak ada satu pun yang punya dashboard/host UI yang membuat juri mengerti dalam 10 detik apa yang terjadi di dalam QNX. Tidak ada yang menerjemahkan output QNX ke bahasa manusia. Tidak ada yang menunjukkan kegagalan + pemulihan secara live dan visual. Inilah kriteria yang diserang (bank-ide: "Serang kriteria yang tetangga atas lemah"). |

**Kesimpulan Fase 2:** Menang lawan mereka di kedalaman C/embedded = kalah (mereka engineer embedded, kita zero pengalaman). Menang di **Design + interpretasi + bukti yang bisa dibaca manusia**, dengan fondasi QNX-native yang asli tapi minimal dan terukur, adalah satu-satunya jalur kredibel. Entry kita harus: C seminimal mungkin di sisi QNX (2 binary kecil yang benar-benar native), selebihnya kekuatan kita (Python/TypeScript + dashboard + narasi + Mode Bukti).

---

## FASE 3 — Lima konsep entry (kategori: Developer Tooling & Host Tools)

Semua konsep memakai host tool (Python/TypeScript, kekuatan tim) + bukti eksekusi nyata di QNX 8.0/QEMU. Tidak ada yang port automation atau telemetry mentah.

### Konsep 1 — QNX Boot Doctor: penerjemah error QNX ke bahasa manusia
Host tool Python yang membaca log `qcc`, build IFS, dan boot QEMU, lalu menerjemahkan error kriptik (mis. `No such file`, `undefined reference`, IFS gagal boot tanpa pesan jelas) menjadi: apa artinya, file/baris penyebab yang paling mungkin, dan 1 perintah perbaikan yang bisa dicoba. Diuji dengan sengaja memasukkan 5–8 kesalahan umum ke proyek hello-world QNX lalu menunjukkan diagnosis benar. Dampak: onboarding QNX terkenal curam; pemula kehilangan hari hanya karena pesan error. Kelemahan: QNX-native-nya tipis (hanya butuh hello-world), skor Implementation + bonus QNX-specific rendah; mudah ditiru.

### Konsep 2 — QNX Lifeline Lab: lab isolasi microkernel yang bisa dilihat ★ TERPILIH
Host dashboard + 2 binary QNX native kecil di QEMU: server resource-manager (`/dev/lifeline`) dan client yang mengirim heartbeat via message passing. Dashboard live menunjukkan graf IPC, lalu juri/user bisa **mematikan servernya** (fault injection) dan melihat: client tetap hidup, server restart, client reconnect otomatis dalam X ms terukur, tanpa data hilang. Membuktikan isolasi microkernel QNX secara visual dalam 15 detik — hal yang di Linux monolitik akan mematikan semuanya. Menarget bonus Best Use of QNX-specific Technologies (message passing + resource manager). Detail di bawah.

### Konsep 3 — QNX Microkernel Map: peta hidup proses & message passing ⚡ kemungkinan besar tidak terpikir peserta lain
Host tool yang mengambil `pidin` + jejak IPC dari QEMU yang sedang jalan dan menggambar peta interaktif: node = proses QNX, garis = siapa kirim pesan ke siapa, warna = sehat/mati/lambat. Peserta lain membangun alat; tidak ada yang memvisualisasikan arsitektur microkernel itu sendiri sebagai peta yang bisa dijelajahi. Kelemahan: butuh parsing `pidin`/trace yang dalam; risiko 14 hari tidak cukup untuk peta yang akurat; nilai tambah atas konsep 2 kecil kalau berdiri sendiri (lebih cocok jadi panel di dalam konsep 2).

### Konsep 4 — QNX Policy Guard: linter keamanan untuk image QNX ⚡ kemungkinan besar tidak terpikir peserta lain
Host tool Python yang mengaudit IFS image + security policy + permission file hasil build QNX, memberi skor keamanan dan daftar temuan ("proses ini jalan sebagai root tanpa perlu", "device ini terbuka untuk semua", "policy ini tidak membatasi X"), lengkap dengan saran perbaikan dan referensi ke praktik QNX. Cerita dampak safety/security kuat (otomotif/medis). Kelemahan: butuh pengetahuan mendalam soal security policy QNX yang tim tidak punya; validasi "temuan benar" sulit tanpa ahli; demo kurang dramatis (laporan statis, bukan live).

### Konsep 5 — QNX Log Storyteller: log QNX jadi timeline insiden yang bisa dibaca
Host tool yang mengubah `slog2info`/log sistem QEMU yang mentah dan membanjir menjadi timeline insiden berbahasa manusia: "10:02:14 — proses X mati; 10:02:15 — watchdog restart; 10:02:17 — kembali normal (2,8 detik)", dengan penanda anomali dan ringkasan 3 baris. Berbeda dari telemetry: bukan mengumpulkan metrik, tapi menginterpretasikan log yang sudah ada. Kelemahan: mirip keluarga Boot Doctor (interpretasi log), demo kurang wow (membaca log, bukan menyaksikan pemulihan), dan butuh banyak contoh log nyata untuk membuktikan akurasi.

### Konsep TERPILIH: Konsep 2 — QNX Lifeline Lab

**Alasan berbasis rubrik (bukan selera):**
- **Implementation (25):** satu-satunya konsep yang memakai DUA primitif QNX-spesifik sekaligus (resource manager + message passing) dengan bukti nyata di QEMU — ini juga membuka bonus $3.500 QNX-specific Technologies. Konsep 1/5 hanya butuh hello-world; konsep 4 butuh domain security yang tidak dikuasai.
- **Design (25):** menyerang titik lemah bersama semua 5 benchmark (tidak ada dashboard yang bisa dibaca juri dalam 10 detik). Dashboard live + tombol "matikan server" adalah produk yang koheren, bukan PoC CLI.
- **Potential Impact (25):** cerita paling konkret: di mobil/alat medis/robot, satu proses yang mati tidak boleh mematikan sistem. Lifeline Lab adalah alat bukti + alat belajar untuk sifat QNX yang paling dijual (isolasi microkernel) — developer dan pengambil keputusan bisa *melihat* kenapa QNX, bukan sekadar membaca klaim.
- **Innovation & AI Creativity (25):** framing "matikan servernya, aplikasinya tetap hidup" + diagnosis otomatis (host tool mengklasifikasi kegagalan: server mati vs client macet vs reconnect lambat, dan menyarankan penyebab) adalah sudut yang tidak dipakai entry mana pun — mereka membuktikan "jalan", kita membuktikan "tetap hidup saat dibunuh".
- **Kelayakan 14 hari dari zero embedded:** sisi QNX sengaja minimal (2 binary C kecil, pola resource-manager + client dari contoh resmi QNX, bukan driver/safety system). Mayoritas kerja ada di kekuatan tim (Python host tool + dashboard TypeScript/web + narasi + Mode Bukti). Risiko teknis terkonsentrasi di 1 milestone hari 1–3 (hello-world QEMU); kalau itu gagal >3 hari, kill rule berlaku.

**1 momen wow:** Di video demo (dan di dashboard live), presenter menekan tombol **"KILL SERVER"** — panel server berubah merah, alarm berbunyi visual — **tapi client tetap hijau dan terus berdetak**, lalu server restart sendiri dan client reconnect dalam **X ms (angka asli dari run QEMU, tampil besar di layar)**. Satu kalimat di layar: *"Servernya mati. Aplikasinya tidak."* Juri yang bukan embedded engineer pun langsung mengerti kenapa microkernel QNX penting — tanpa perlu membaca satu baris C pun.

**Ide bank-ide yang dipakai (status BELUM pernah dipakai — dicek di `bank-ide/ide.md`):**
1. **Mode Bukti** — `[belum]` → **DIPAKAI di QNX Lifeline Lab.** Setiap klaim di README/deskripsi/video disertai bukti yang bisa diklik juri: angka reconnect (ms) + log QEMU + output `pidin` sebelum/sesudah kill + screenshot dashboard. Tidak ada klaim tanpa jejak verifikasi. Ini jawaban langsung atas pola gagal 3 entry lama (Sela/Deck/CareRoute: rata-rata 7,4 karena satu jalur diklaim tapi tidak terbukti).
2. **Serang kriteria yang tetangga atas lemah** — `[belum]` → **DIPAKAI di QNX Lifeline Lab.** Benchmark menunjukkan semua 5 entry kuat lemah di Design/UX dan keterbacaan demo; entry ini dibangun untuk menang tepat di situ (dashboard 10-detik + momen kill-server).
3. (Pendukung, juga `[belum]` — dipakai ringan, bukan utama) **Dokumentasi yang rapi dan menarik** — README terstruktur dengan screenshot, diagram arsitektur 1 gambar, dan alasan desain; nilai tambah di Design + kualitas demo.

> Catatan status: ketiga ide di atas berstatus `[belum]` di bank-ide saat desain ini ditulis. Setelah hasil QNX keluar, perbarui statusnya di `bank-ide/ide.md` + tambah minimal 2 ide baru dan pelajaran ke `larangan.md` (alur wajib agent-brain).

**Yang TIDAK dipakai dari bank-ide (sengaja):** semua ide berstatus `[sudah dipakai]` (Storytelling, Easter egg, Mode demo satu klik, Format presentasi tak biasa, Sebelum vs sesudah, dll.) tidak dipakai ulang — aturan bank-ide mewajibkan ide yang belum pernah dipakai.

---

## FASE 4 — Rencana eksekusi inti-dulu (desain; kode belum ditulis)

Prinsip: inti dulu sampai sempurna, baru tambahan. Lebih baik 3 hal sangat rapi daripada 10 hal setengah jadi. Setiap elemen harus menambah nilai rubrik, kalau tidak — hapus.

### Hari 1–3 — Fondasi atau kill (paling berisiko, dikerjakan pertama)
- [ ] Akun myQNX + lisensi QNX Everywhere (gratis, non-komersial) + download SDP 8.0. (Butuh Mad hanya kalau ada langkah identitas/OTP — jangan serahkan langkah teknis ke Mad.)
- [ ] Pasang QEMU di VM Linux; cross-compile hello-world C dengan `qcc`; boot QEMU; program jalan dan tercetak outputnya. **Kill rule: kalau langkah ini >3 hari, kill entry dan lapor jujur ke Mad.**
- [ ] Catat persis: versi QNX/SDP, build, versi QEMU, target (x86_64/aarch64 — pakai yang berhasil), toolchain + versi `qcc`. Ini akan jadi build+run instructions.
- [ ] Bukti hari 1–3 disimpan sejak awal (log boot, screenshot): pelajaran Deck — simpan bukti kerja sejak hari pertama, bukan di akhir.

### Hari 4–7 — Inti QNX (2 binary kecil) + host tool v1
- [ ] Binary 1 (server): resource manager C minimal yang mendaftarkan `/dev/lifeline`, menjawab heartbeat via message passing. Pola dari contoh resmi QNX — jangan menemukan sendiri.
- [ ] Binary 2 (client): client C minimal yang kirim heartbeat berkala, mendeteksi server mati, reconnect otomatis, mencatat waktu reconnect (ms) + jumlah pesan hilang (target: 0).
- [ ] Host tool Python v1: menjalankan QEMU, membaca output/log, mem-parsing status server/client + angka reconnect, mencetak laporan teks (Mode Bukti v1: angka + log).
- [ ] Uji fault injection manual: bunuh server (`slay`/kill), verifikasi client hidup + reconnect + angka ms tercatat. Ulangi minimal 5x, catat semua angka (jangan hanya run terbaik).
- [ ] Belum ada dashboard dulu — inti QNX harus jalan dan terukur sebelum satu piksel UI dibuat.

### Hari 8–14 — Dashboard, bukti, video, review 2 putaran
- [ ] Dashboard host (TypeScript/web, kekuatan tim): graf IPC live, status server/client, tombol KILL SERVER + RESTART, angka reconnect besar di layar, timeline insiden 3 baris (Log Storyteller mini — hanya untuk event kill/reconnect, bukan fitur terpisah).
- [ ] README Mode Bukti: arsitektur 1 diagram, cara reproduce langkah-demi-langkah, tabel angka 5 run kill/reconnect, link ke log/screenshot, lisensi open-source di repo.
- [ ] Video demo <3 menit, PUBLIC YouTube, bahasa Inggris: 10 detik pertama masalah + momen kill-server; rekaman layar live (bukan stills — pelajaran CareRoute: video dari screenshot melemahkan demo); suara perempuan (preferensi Mad untuk video demo) bila ada voiceover.
- [ ] Codelab/tutorial singkat sebagai tembakan bonus $3.500 (Best Codelab/Tutorial) — hanya kalau inti sudah ≥8/10; jangan korbankan inti demi bonus.
- [ ] Fase 5 review diri 2 putaran (di bawah). Submit HANYA jika semua kriteria ≥8/10 DAN checklist kerapihan lulus semua — dan hanya setelah Mad bilang gas.

### Yang SENGAJA tidak dibangun (scope cut)
- Port automation (milik qnx-porter), telemetry collector mentah (milik rtcollector-qnx), driver/low-level, aplikasi otomotif/medis sungguhan, dashboard metrik umum. Satu inti (kill → survive → reconnect) dieksekusi sempurna.

---

## FASE 5 — Review diri (wajib, minimal 2 putaran — dilakukan saat entry jadi)

- Jalankan dan lihat langsung (boot QEMU, buka dashboard, tekan KILL SERVER, screenshot) — jangan menilai dari kode saja (larangan: menilai dari kode tanpa melihat hasil).
- Nilai 1–10 untuk TIAP kriteria rubrik (Implementation / Design / Impact / Innovation), jujur dan keras; 9–10 hanya jika yakin juri QNX akan setuju.
- Tulis 3 kelemahan terbesar, perbaiki 2 poin terlemah, ulangi putaran 2.
- **Gate submit: semua kriteria minimal 8/10 DAN checklist kerapihan lulus semua.** Checklist: spasi/alignment konsisten, tanpa teks terpotong, kontras terbaca, maks 2 font, palet terbatas, semua tombol/link bekerja, tanpa error console, responsif HP+desktop, ada state kosong/loading/error yang rapi, alur utama dipahami orang baru tanpa penjelasan, masalah+manfaat terlihat dalam 10 detik pertama, demo menunjukkan hasil terbaik, semua aturan submit terpenuhi.
- Sebelum submit tanya: "Apakah juri akan memilih ini dibanding 20 entri lain?" Jika tidak yakin, perbaiki lagi. Jangan submit versi pertama yang jalan (larangan).
- Jangan mengarang klaim: angka reconnect, jumlah run, dan versi toolchain harus angka asli dari run QEMU. Kalau satu jalur tidak jalan, tulis jujur apa yang tidak jalan (pelajaran Sela: jalur yang "menolak dengan jujur" tetap dihitung tidak bekerja — jadi perbaiki atau hapus klaimnya, jangan dipertahankan).
- Setelah hasil keluar: bandingkan skor diri vs peringkat asli, tambah kesalahan berulang ke `larangan.md`, tambah minimal 2 ide baru ke bank-ide, tulis analisis juara baru bila ada.

---

## Status file ini
Desain selesai 2 Des 2026. Belum ada pendaftaran, submission, kode entry, atau login. Langkah berikutnya butuh keputusan Mad (gas) sebelum eksekusi hari 1–3 dimulai.
