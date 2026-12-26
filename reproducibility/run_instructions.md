# Reproduksi A15

Ekstrak paket sepenuhnya. Dari folder yang berisi requirements.txt, pakai Python 3.12. Contoh PowerShell berikut membuat lingkungan terpisah.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproducibility/run_all.py
```

Runner menjalankan sembilan notebook berurutan, menulis ulang hasil, memeriksa semua keputusan dan membuat Demo_A15.html. Eksekusi dapat memerlukan beberapa menit. Lihat eksekusi.txt untuk waktu per notebook dari run yang disertakan. Pastikan ada ruang disk dan memori. Jangan gunakan flag -O karena akan menonaktifkan pemeriksaan assert.

- Untuk audit tanpa fit, jalankan `python reproducibility/run_all.py --verify` dengan interpreter lingkungan tersebut.
- Untuk menjalankan hanya notebook terakhir setelah 01–08, pakai `python reproducibility/run_all.py --last`.
- Untuk menjalankan manual, pilih kernel Python dari lingkungan di atas dan jalankan semua sel notebook berurutan. Notebook 09 memerlukan artefak 01–08. Menjalankan ulang sel “Ubah ID” hanya membaca model. Untuk merakit demo setelah eksekusi manual jalankan `python reproducibility/demo.py`.
- Pembuatan ulang PDF bersifat opsional. Skrip `python reproducibility/laporan.py` memakai ReportLab 4.4.9 dan font Calibri serta Consolas di Windows. Gunakan lingkungan pelaporan tersendiri dengan ReportLab terpasang. Tata letak alternatif menggunakan font dari Matplotlib dan perlu diperiksa ulang. PDF merujuk pada hasil run ini. Bila data atau peringkat berubah, perbarui juga interpretasi naratif.
- Jangan memuat model joblib dari sumber yang tidak tepercaya. Pemeriksaan hash di sini mencocokkan artefak paket. Teks SMS dapat berisi link atau karakter yang dibaca sebagai rumus oleh aplikasi tabel. Gunakan pembaca CSV sebagai teks dan jangan buka tautan dalam SMS.

## Bukti per tahap

| Tahap | Berkas yang bisa dihitung ulang |
|---|---|
| 01–03 | data/raw, data/processed, results/tables, experiments/baseline/uts_validation_predictions.csv |
| 04–06 | experiments/baseline/f0_predictions.csv, experiments/feature_experiments/predictions.csv dan feature_ranking.csv |
| 07 | experiments/hyperparameter_tuning/fold_ids.csv, fold_metrics.csv, grid.csv, best.json |
| 08 | experiments/model_comparison/validation_predictions.csv dan ranking.csv, models/model_config.json |
| 09 | data/processed/uji_berpasangan untuk tiga input, results/uji_berpasangan untuk seluruh hasil |

Di results/uji_berpasangan, prediksi.csv berisi 30.096 baris dan 10 keputusan per baris termasuk kontrol serta arsip UTS. skor_f2.csv merinci skor tiga kandidat. Kolom angka merupakan bagian dari leksikal sehingga tidak boleh dijumlahkan lagi. jejak_*.csv memuat contoh lengkap. Gunakan fungsi telusuri di src/jejak.py melalui notebook untuk ID test lain. Tabel biaya_bobot_free.csv menghitung perubahan biaya sesudah fit dengan semua bobot lain tetap.

Kode audit membaca kembali file CSV dan memeriksa prediksi model tersimpan. CSV dicocokkan menurut ID dan kondisi. Perbedaan pembulatan kecil dapat terjadi antara mesin atau versi pustaka. Hash model biner bisa berubah saat serialisasi meskipun prediksi sama.
