# A15 • Dari SMS ke keputusan

**IF2116 Machine Learning · IF A Pagi · Universitas Mikroskil**

Buka [laporan 14 halaman](reports/final_report/A15_Dari_SMS_ke_Keputusan.pdf), [notebook untuk presentasi](notebooks/09_final_model_evaluation.ipynb) atau [demo offline](results/uji_berpasangan/Demo_A15.html). Untuk demo, buka file HTML secara lokal setelah mengekstrak ZIP. Tidak perlu server atau instalasi.

**Keputusan akhir adalah Linear SVM F2, C = 0,25.** Macro-F1 validasi asli 0,990398. Aturan ini memilih satu model setelah tuning. Selisih di test asli dengan regresi logistik hanya satu kesalahan. Hasil samaran menjelaskan ketahanan kandidat yang sudah dikunci.

## Urutan presentasi

1. Bandingkan dua [contoh diskon UTS](experiments/baseline/uts_examples.csv). Statusnya input manual. Buka [audit data](docs/dataset_description.md) dan tunjukkan fungsi fit di [models.py](src/models.py).
2. Tunjukkan [pemilihan fitur](experiments/feature_experiments/feature_ranking.csv), [CV untuk parameter](experiments/hyperparameter_tuning/grid.csv), kemudian [peringkat validasi](experiments/model_comparison/ranking.csv). Rerata CV LightGBM tertinggi. Tujuan CV di sini memilih parameter di dalam tiap model.
3. Coba ID **2005** dan **1534** di demo. Keduanya memuat kata free. Di notebook 09 bagian 3–4, periksa [biaya bobot free](results/uji_berpasangan/biaya_bobot_free.csv), [fitur aktif](results/uji_berpasangan/jejak_kontribusi.csv), [jalur pohon](results/uji_berpasangan/jejak_jalur.csv) dan [daun pertama](results/uji_berpasangan/daun_pertama.csv).
4. Ulangi perhitungan untuk seluruh test asli. SVM benar pada 6.172 ham dan 3.809 spam. Akurasi = 9.981 / 10.032 = 99,4916%. Macro-F1 = (F1 spam + F1 ham) / 2 = 0,994618.
5. Tampilkan ketiga bentuk ID 2005 dan **1305**. Bedakan FN (spam lolos) dan FP (ham diblokir). Tunjukkan contoh ketika hanya satu model benar. Tutup dengan [pipeline lengkap](results/figures/05_pipeline.png). Lihat [catatan tanya jawab](docs/project_overview.md).

## Berapa biaya kesalahannya?

**Tabel 1. FP / FN per kondisi untuk ID yang sama.** Tiga kandidat memakai F2. SVM UTS adalah pembanding historis dengan parameter, kosakata dan data train semula.

| Model | Asli | Rendah | Berat |
|---|---:|---:|---:|
| Arsip SVM UTS | 24 / 31 | 12 / 64 | 11 / 230 |
| Linear SVM | 15 / 36 | 52 / 17 | 115 / 22 |
| Regresi logistik | 17 / 35 | 42 / 20 | 97 / 32 |
| LightGBM | 26 / 37 | 84 / 21 | 169 / 20 |

Regresi logistik menghasilkan total salah terendah pada dua samaran. Pada tingkat berat, LightGBM meloloskan 12 spam lebih sedikit sekaligus salah memblokir 72 ham lebih banyak daripada regresi logistik. Uji ini memakai satu seed. Ketahanan umum belum terbukti. Test telah dieksplorasi pada iterasi lama.

[Seluruh prediksi](results/uji_berpasangan/prediksi.csv) · [Seluruh metrik](results/uji_berpasangan/hasil_semua.csv) · [Dampak leksikal](results/uji_berpasangan/delta_F2_minus_F1.csv) · [Selisih antarmodel](results/uji_berpasangan/selisih.csv) · [118 kasus satu kandidat benar](results/uji_berpasangan/hanya_satu_benar.csv)

## Verifikasi dan batas paket

[Protokol](docs/problem_formulation.md) · [Menjalankan dari awal](reproducibility/run_instructions.md) · [Log eksekusi](reproducibility/eksekusi.txt) · [Referensi](docs/references.md) · [Cabang UAS](https://github.com/noitsume/UTS-IF-A-Pagi-A15-Spam-Pesan/tree/UAS)

Paket lokal berdiri sendiri. Notebook 01–08 mengikuti alur cabang UAS pada 4562373. Notebook 09 menyatukan tiga kondisi dan jejak per ID. Studi lama digit, tukar huruf, titik dan campuran memiliki generator dan seed berbeda. Jangan mencampur rata-ratanya dengan angka di sini. Pertahankan materi historis di repo asal.

Julian Caesar Eben Ezer Simorangkir (231111575) · Howard Farrel Hura (231111644) · Kevin Luther Kiyosaki Gultom (231111131).

[Bukti eksekusi dan batas audit](reproducibility/bukti_rerun.md) · [Daftar hash berkas](MANIFEST_SHA256.csv)
