# tata-watch2 — FunDo Health mod dengan tampilan jam

Proyek ini memakai APK dasar sebagai input, lalu secara otomatis:

1. mendecode APK menggunakan Apktool;
2. menyisipkan `TextClock` di layar utama aplikasi;
3. membangun ulang APK;
4. melakukan zipalign dan signing;
5. mengunggah APK hasil build sebagai GitHub Actions artifact.

## Cara build

1. Buka tab **Actions** di GitHub.
2. Pilih workflow **Build modified APK** lalu klik **Run workflow**.
3. Isi `apk_url` dengan URL langsung ke APK dasar yang valid, atau unggah APK dasar sebagai artifact bernama `base-apk` pada workflow sebelumnya.
4. Unduh artifact `tata-watch2-debug` setelah workflow selesai.

Jangan commit APK komersial/proprietary atau file lebih besar dari batas GitHub ke repository. Pastikan Anda memiliki hak untuk memodifikasi dan mendistribusikan APK dasar.

## Catatan penting

APK lampiran awal tidak dapat diproses karena arsip ZIP internalnya rusak pada `resources.arsc`/offset entry. Workflow ini sengaja memvalidasi input dan akan berhenti dengan pesan yang jelas bila APK yang dipakai juga rusak.

APK hasil build ditandatangani dengan debug keystore GitHub Actions. Untuk rilis pribadi, gunakan keystore milik Anda melalui GitHub Secrets (`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEY_ALIAS`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD`).
