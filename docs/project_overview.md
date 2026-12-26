# Cara menjelaskan dan mempertahankan hasil A15

## Pembuka

“UTS lalu kami mencoba pesan Discount 40% in every product just for today! Skornya positif, sehingga SVM memprediksi spam. Ketika tiga huruf diganti angka, skornya menjadi negatif. Ini mirip orang mengetik 5.TUP1D agar kata sulit dikenali filter gim. Dua kalimat demo saja belum memberi tahu seberapa sering itu terjadi. Karena itu kami menguji ID SuperSMS yang sama dalam tiga kondisi.”

## Apa yang benar-benar dipelajari?

- Kami menulis cara memecah kata, aturan pemulihan angka dan 10 cara mengukur gaya. Jumlah digit dalam SMS baru dihitung langsung.
- Tanpa label, data train menentukan kolom yang dipertahankan, bobot IDF per kolom dan skala setiap ciri gaya.
- Dengan label, Linear SVM dan LR mencari bobot dan bias yang menekan dua jenis kerugian berbeda. LightGBM mencari pemisahan fitur dan nilai daun. C dan batas daun dipilih lewat CV. Bobot 0,56917 untuk free di SVM diperoleh dari fit.
- Pada prediksi, seluruh angka yang dipelajari sudah tersedia. Prosesnya memang bisa berjalan seperti kode biasa. Bagian yang membutuhkan pelatihan adalah menentukan parameter dari puluhan ribu contoh, sebelum kode prediksi itu dipakai.
- Kata baru bisa tidak ada di kamus kata. Potongan karakter dan gaya pesan masih bisa dikenali. Ini juga bisa gagal saat simbol merusak potongan karakter atau saat ham terlihat penuh angka.

## Demonstrasi tanpa menebak

**ID 2005 dan 1534.** Tampilkan dua SMS asli lengkap. Tanyakan mengapa free tidak otomatis berarti spam. Kata itu muncul pada 2.746 spam dan 562 ham di train. Kontribusi SVM free pada 1534 lebih tinggi, tetapi jumlah skor 1534 negatif. Jika diminta membuktikan bobot berperan, tampilkan tabel 5a pada notebook 09. Jika diminta menerangkan LightGBM, ikuti pohon 1 pada 2005 sampai ambang karakter offer. Tunjukkan 168 spam dari 187 SMS train pada daun 9, lalu jumlahkan nilai seluruh pohon.

**ID 1305.** Tampilkan ketiga teks. Pesan biasa berubah menjadi FP pada SVM dan LR. Pada SVM berat, tiga ciri angka menyumbang +0,40822 dalam keseluruhan skor +0,15148. Bukti ini menerangkan satu skor. Pengaruh pelatihan ulang memakai fitur berbeda harus dilihat dari seluruh F1 dan F2.

**ID 57590, 27052, 35.** Di SMS asli masing-masing hanya SVM, LR, dan LightGBM yang sesuai label. ID 35 menunjukkan bahwa label sumber dapat terasa meragukan. Jangan mengubah label demi memperbaiki angka. Untuk kondisi lain pilih penyaring “tepat satu model F2 benar” di demo. Seluruh teks tersedia di CSV, termasuk contoh yang panjang. Jangan membuka tautan dari SMS.

## Pertanyaan yang dapat mengubah jawaban

**Kenapa model yang menang berganti?** CV membandingkan nilai parameter per algoritma di train. Validasi asli memilih model. Hasil pada samaran membandingkan ketahanan setelah pemilihan. Pada fitur F2, nama teratas masing-masing dapat berbeda karena SMS dan kriteria yang dinilai berbeda. Tidak ada pergantian pemenang setelah test.

**Kalau fokusnya samaran, kenapa tidak memilih LR sebagai model akhir?** Dalam desain ini pemilihan mengacu pada validasi asli. Untuk menjadikan samaran sebagai sasaran seleksi, tentukan dahulu jenis gangguan dan cara memberi bobot FP/FN pada validasi, lalu gunakan test independen yang belum digunakan untuk keputusan itu. Hasil sekarang memberi alasan untuk menyelidikinya, tanpa memilih ulang.

**Kenapa menilai ham juga?** Filter yang semakin banyak menandai pesan bisa terlihat hebat bila hanya menghitung spam lolos. Ham mengukur biaya salah blokir. Ketika samaran berat diterapkan, SVM F2 hanya meloloskan 22 spam tetapi memblokir 115 ham.

**Apakah 30.096 berarti menambah data?** Kami secara sengaja membuat dua salinan sintetik dari 10.032 ID test. Setiap ID diuji tiga kali, label tetap. Kami menghitung metrik per kondisi. Kami tidak menjumlahkannya menjadi 30.096 observasi independen.

**Kenapa tidak augmentasi train?** Kami mengukur model setelah pelatihan pada train asli. Memasukkan salinan test membocorkan isi soal. Jika ingin mempelajari augmentasi, hanya buat variasi dari SMS train setelah pembagian. Itu akan mengubah pertanyaan riset.

**Apakah hasilnya bebas cherry-picking?** Seluruh ID dan konfigurasi disertakan. Aturan generator tidak mengakses label atau prediksi. Contoh dipilih setelah evaluasi sebagai ilustrasi, semua kasus disimpan. Test pernah dilihat dalam pekerjaan sebelumnya. Rerun membuktikan konsistensi perhitungan saat ini, tanpa membuktikan bahwa semua keputusan historis bebas bias.

**Apa batas klaim?** Satu seed, dua tingkat dengan lebih dari satu perubahan sekaligus, normalisasi sebagian sejalan dengan generator, label salinan diasumsikan tetap, dan domain SuperSMS berbeda dari chat Indonesia. Hanya satu SMS memisahkan SVM dan LR pada test asli. Jangan mengklaim keunggulan universal atau signifikan secara statistik.
