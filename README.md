# Prakiraan Suhu Rata-rata Harian Kota Pekanbaru

Individual Project Pembelajaran Mesin, M. Arief (2455301093), 3 TI C, Politeknik Caltex Riau.

Aplikasi web Streamlit untuk memprakirakan suhu rata-rata (Tavg) **besok** di Kota Pekanbaru
dari data cuaca hari ini. Model dilatih dengan data Stasiun Meteorologi Sultan Syarif Kasim II
(station_id 96109) tahun 2010-2018 dan diuji pada tahun 2019-2020.

- Aplikasi: `https://LINK-APLIKASI.streamlit.app` (ganti setelah deploy)
- Dataset: [Climate Data Daily IDN (Kaggle)](https://www.kaggle.com/datasets/greegtitan/indonesia-climate)

## Isi folder

```
suhu-pekanbaru/
├── app.py                          aplikasi Streamlit (4 tab)
├── requirements.txt                daftar library (versi disamakan dengan Colab)
├── README.md
├── MArief_ProjectML_Final.ipynb    notebook lengkap: data prep, modelling, evaluasi, tuning, ekspor
├── model_suhu.joblib               model final           ┐
├── fitur.json                      urutan 19 kolom fitur │ dibuat oleh notebook
├── metrik.json                     hasil evaluasi        │ (bagian 11, file hasil_ekspor.zip)
└── data/                                                 │
    ├── pekanbaru_mentah.csv        data asli stasiun     │
    ├── pekanbaru_bersih.csv        data setelah cleaning │
    └── data_uji_prediksi.csv       data uji + prediksi   ┘
```

## Fitur aplikasi

| Tab | Isi |
| --- | --- |
| Prediksi | Isi cuaca hari ini, input dicek dulu (Tn ≤ Tavg ≤ Tx dan rentang wajar), lalu keluar prakiraan suhu besok beserta perbandingan dengan baseline |
| Coba data historis | Pilih tanggal 2019-2020, model menebak suhu besoknya, lalu dibandingkan dengan suhu asli |
| Evaluasi model | Tabel MAE/RMSE/R² semua model dan grafik suhu asli vs prediksi |
| Tentang | Dataset, fitur, model, dan batasan |

## Langkah dari nol sampai online

1. **Jalankan notebook di Google Colab.** Buka `MArief_ProjectML_Final.ipynb`, pilih *Runtime > Run all*.
   Di akhir, file `hasil_ekspor.zip` otomatis terunduh. Catat juga baris "Versi Python di Colab".
2. **Lengkapi folder ini.** Ekstrak `hasil_ekspor.zip` ke dalam folder `suhu-pekanbaru`.
   Kalau ditanya, pilih *timpa/replace* (terutama `requirements.txt`).
3. **Upload ke GitHub.** Buat repository publik baru, misalnya `suhu-pekanbaru`. Klik *uploading an existing file*,
   lalu seret **isi** folder ini (bukan foldernya) ke halaman upload, termasuk folder `data`. Klik *Commit changes*.
4. **Deploy.** Buka [share.streamlit.io](https://share.streamlit.io), login pakai GitHub, buat app baru:
   pilih repository tadi, branch `main`, file `app.py`. Di *Advanced settings*, pilih versi Python
   yang sama dengan Colab (atau yang paling dekat). Klik *Deploy* dan tunggu beberapa menit.
5. **Cek.** Buka link aplikasi, coba keempat tab, termasuk input yang salah (misalnya Tn lebih besar dari Tavg).
   Ganti `LINK-APLIKASI` di README ini dengan link aslinya.

## Menjalankan di komputer sendiri (opsional)

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Batasan

- Data hanya sampai 2020 dan hanya dari satu stasiun.
- Input cuaca masih diisi manual.
- Hasil analisis untuk tugas kuliah, bukan pengganti prakiraan resmi BMKG.
- Aplikasi di Streamlit Community Cloud akan "tidur" kalau 12 jam tidak dibuka. Buka link-nya lalu klik tombol untuk membangunkan.
