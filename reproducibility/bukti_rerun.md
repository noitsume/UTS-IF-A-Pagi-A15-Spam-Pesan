# Bukti eksekusi A15

## Lingkup

- Pemeriksaan GitHub baca-saja menemukan cabang UAS di repo UTS pada commit 4562373708fd52883605d5ba5ba843fd4e5bc5a9. Dua induknya adalah UTS 82140d9 dan main repo terpisah 582d1a4. Uji berpasangan pada saat pengecekan merupakan pekerjaan lokal. Paket ini belum dipublikasikan.
- Run pertama di salinan terpisah hanya memakai data mentah, pembagian awal, arsip model UTS, konfigurasi, kode dan notebook. Hasil UAS tidak disalin untuk menjadi input. Arsip SVM UTS dimuat sebagai acuan historis, tanpa fit ulang. Sel yang melatih kandidat baru ada di 04, 06, 07, 08. Notebook 05 menghitung ulang nilai kandidat F0 dari prediksi 04. Notebook 09 mengevaluasi model yang dikunci.
- Eksekusi utuh dengan `python reproducibility/run_all.py` selesai dengan kode keluar 0. Waktu termasuk pemeriksaan ulang dan ekspor demo 416,6 detik pada mesin ini. Waktu per notebook ada di [eksekusi.txt](eksekusi.txt). Ada 36 sel kode tereksekusi tanpa keluaran error pada sembilan notebook.
- Semua gambar memakai Matplotlib. Tabel dan angka dalam PDF serta demo merujuk ke keluaran notebook. Angka rinci yang ditulis dalam narasi PDF menjelaskan run ini. Jika protokol berubah, tinjau kembali narasi sebelum memakai versi baru.

## Hal yang dapat diperiksa

1. Seluruh 67.010 ID terlacak. Pembagian awal yang diwarisi dari UTS berisi 46.845 train, 10.017 validasi dan 10.032 test setelah pembersihan. Karantina pola mengurangi 544 train dan 62 validasi. Pemeriksaan pascanormalisasi mengurangi 3 train lagi. Semua 10.032 ID test UTS tetap dinilai. Tidak ada persilangan kelompok atau teks hasil normalisasi antarbagiannya pada pemeriksaan ini.
2. Kode memeriksa 27 hasil pelatihan CV, pilihan fitur, parameter dan peringkat dari hasil validasi. Pengecekan yang dulu mengharapkan nama pemenang tertentu di fungsi infer diganti dengan pencocokan terhadap hasil 07 dan 08. Pemeriksaan di pembuat laporan hanya mencegah narasi lama digunakan jika hasil pemilihan sudah berubah.
3. Model akhir, prediksi validasi, ID dan prediksi fold, ketiga input berpasangan dan prediksi per ID sesuai berkas lokal sebelum rerun. Berkas model akhir SVM dan berkas prediksi test masing-masing identik secara biner dengan berkas acuan. Tiga bundel kontrol memiliki hash biner berbeda. JSON menuliskan C sebagai 4 alih-alih 4.0 pada regresi logistik. Nilainya sama. Kamus dan pemroses, koefisien, intersep, pohon, parameter numerik serta prediksi sudah dibandingkan dan cocok.
4. Pemeriksa menghasilkan kembali input dari ID dan teks sumber. Seluruh 300.960 prediksi cocok, termasuk 30.096 keputusan arsip UTS dan 270.864 keputusan ketiga model pada F0–F2. Ini bukan jumlah SMS independen.
5. Pemeriksa juga menghitung ulang 50 baris metrik. Tiga puluh baris utama memakai seluruh ID. Dua puluh baris sensitivitas memakai SMS yang berubah saja pada dua kondisi samaran. Untuk F2, 90.288 skor direkonstruksi melalui koefisien atau nilai daun. Semua keputusan sesuai predict. Pemeriksaan himpunan ID mencakup 118 kasus ketika hanya satu kandidat F2 benar.
6. Demo offline memeriksa aritmetika skor dan matriks saat dimuat. Uji browser mencakup pencarian ID 2005, 1534 dan 1305, kasus khusus 27052 dan pergantian F2/F1 pada tingkat berat.

## Batas bukti

Eksekusi ulang menguji apakah data dan kode menghasilkan keputusan yang dilaporkan. Test pernah dipakai dalam iterasi terdahulu. Pemeriksaan ini tidak membuktikan semua pilihan pada masa lalu bebas pengaruh test, bahwa makna tiap salinan tetap sama, atau bahwa kinerja akan sama pada pesan baru. Contoh di layar dipilih untuk menjelaskan hasil. Metrik tidak disaring berdasarkan contoh itu.

MANIFEST_SHA256.csv di akar paket mencatat hash berkas sebelum distribusi. Menjalankan ulang notebook atau membuat PDF dapat mengubah berkas keluaran. Bandingkan prediksi per ID dan metrik, bukan hanya hash PDF atau serialisasi model.
