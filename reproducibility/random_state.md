# Sumber pengacakan

Data dibagi sesuai pembagian_awal.csv dari UTS. Seed pelatihan dan StratifiedGroupKFold adalah 42. LightGBM memakai empat thread, deterministic dan force_col_wise. Nilai seed untuk random.Random generator setiap SMS adalah 42 × 1.000.000 + id_baris. Urutan pemilihan kata pada tingkat rendah termasuk di dalam tingkat berat. Detail terdapat di [konfigurasi](experiment_config.json) dan [generator](../src/uji_berpasangan.py). Hanya satu realisasi per ID dan tingkat. Seed tidak memperluas bukti ke semua pola samaran.
