# Pertanyaan dan protokol A15

**Pertanyaan utama** — Di antara Linear SVM, Logistic Regression dan LightGBM dengan fitur bersama, model mana yang mendapat Macro-F1 tertinggi pada validasi asli setelah tuning?

**Pertanyaan ketahanan** — Bila model tidak dilatih ulang, berapa ham salah blokir (FP) dan spam lolos (FN) pada SMS asli, samaran rendah dan samaran berat untuk ID yang sama?

## Keputusan sebelum test

1. UTS memakai regresi logistik berbasis kata dan SVM kata-karakter. Hanya SVM arsip yang dimuat sebagai acuan historis. Tiga kandidat dilatih ulang pada train UAS. Semua kandidat memperoleh masukan yang sama pada konfigurasi dan fold yang sama.
2. F0 adalah TF-IDF kata dan karakter. F1 menormalkan ejaan tertentu sebelum TF-IDF. F2 menambah sepuluh ciri leksikal sebelum normalisasi. Fitur bersama dipilih dengan rata-rata Macro-F1 ketiga kandidat pada validasi asli, seri memilih yang lebih sederhana.
3. C = 1, 0,25 atau 4 pada dua model linear, batas daun = 31, 15 atau 63 pada LightGBM. StratifiedGroupKFold memakai tiga fold pada train. Rata-rata skor fold menentukan parameter di setiap model. Seri memilih urutan awal. Semua pemroses fitur di-fit ulang per fold.
4. Fit seluruh train dan urutkan tiga model dengan fitur terpilih sesuai Macro-F1 validasi asli, FP lebih sedikit lalu nama. Tidak ada penyesuaian ambang. Kandidat dan kontrol tersimpan sebelum inferensi test. Setelah fit, hitung juga F0–F2 pada parameter pilihan bersama untuk setiap model. Perbandingan ini tidak mencari parameter optimal terpisah bagi setiap fitur.
5. Berkas model terpilih di models/final_model/final_model.joblib. Tabel contoh dan jejak keputusan rinci khusus F2. Pemilihan menggunakan dua tahap pada validasi yang sama sehingga penilaian validasi bisa optimistis.

## Aturan test

Untuk setiap ID, gunakan seed 42 × 1.000.000 + ID. Ambil kata alfabet ASCII dengan panjang minimal tiga dan setidaknya satu huruf a/e/i/o/s/t. Abaikan URL atau surel yang dikenali. Acak satu kali. Untuk k kata layak, rendah memodifikasi ceil(k/3) kata, berat ceil(2k/3). Pada setiap kata, lakukan satu penggantian a/e/i/o/s/t menjadi 4/3/1/0/5/7 serta satu duplikasi huruf lain. Versi berat juga mendapat satu simbol dari . _ - *. Versi berat mencakup kata yang dipilih di tingkat rendah. Semua kondisi mempertahankan ID dan label. Seed dan aturan ini mengikuti uji berpasangan lokal proyek. Tidak ada pemilihan seed dari skor rerun.

Baca grup semua pada metrik.csv untuk hasil utama. Grup berubah hanya analisis sensitivitas untuk ID yang teksnya berubah. Kasus layar adalah ilustrasi terpilih setelah seluruh prediksi dihitung. Keberhasilan satu kandidat tidak menghapus kegagalan yang lain. Angka dalam laporan dipisahkan per kondisi. Atribut positif adalah spam.

## Audit dan batas

Teks pascanormalisasi dan kelompok pola dicek agar tak melintasi pembagian. Prioritas pengeluaran menggunakan teks test saat pembersihan, tanpa memakai prediksi. Ini berbeda dari pemisahan buta data baru. Seluruh test sudah pernah dieksplorasi. Pengujian ini memberi hasil deskriptif dalam sampel dan protokol yang ditetapkan. Belum ada pengukuran frekuensi samaran di lapangan, uji signifikansi, maupun pemeriksaan manusia per salinan.
