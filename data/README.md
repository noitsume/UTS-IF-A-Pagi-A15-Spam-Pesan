# Data SuperSMS

- raw/super_sms_dataset.csv dan raw/pembagian_awal.csv identik dengan berkas UTS. ID dimulai dari nol. Pembagian awal dibaca dari CSV UTS yang disertakan, tanpa pengacakan ulang.
- external/uts berisi artefak historis. Baca [asal berkas](external/README.md) dan [audit data](../docs/dataset_description.md).
- processed/pembagian_data.csv menyimpan pembagian final. Tiga tabel lain melacak ID yang keluar. Folder processed/uji_berpasangan memuat [asli](processed/uji_berpasangan/asli.csv), [rendah](processed/uji_berpasangan/rendah.csv) dan [berat](processed/uji_berpasangan/berat.csv) dengan label dan ID yang sama.
- Semua versi test memakai teks pascapembersihan sebagai kondisi asli. Sumber mentah dapat dilihat kembali melalui posisi id_baris. Jangan mengikuti tautan atau nomor kontak dalam SMS.
