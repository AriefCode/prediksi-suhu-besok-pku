"""
Aplikasi Prakiraan Suhu Rata-rata Harian Kota Pekanbaru
M. Arief / 2455301093 / 3 TI C - Project Pembelajaran Mesin

Cara kerja singkat:
1. Model final dan urutan fitur dimuat sekali (di-cache).
2. User mengisi cuaca hari ini.
3. Input dicek dulu (validasi). Kalau tidak masuk akal, ditolak.
4. Input disusun jadi 19 fitur dengan urutan yang sama seperti waktu training.
5. Model menebak suhu rata-rata besok, lalu hasilnya ditampilkan.
"""
import json
from datetime import date
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

FOLDER = Path(__file__).parent
NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]

st.set_page_config(page_title="Prakiraan Suhu Pekanbaru", page_icon="🌡️", layout="wide")


# ---------- memuat model dan data (sekali saja, lalu disimpan di cache) ----------
@st.cache_resource
def muat_model():
    model = joblib.load(FOLDER / "model_suhu.joblib")
    fitur = json.loads((FOLDER / "fitur.json").read_text())
    return model, fitur


@st.cache_data
def muat_data():
    info = json.loads((FOLDER / "metrik.json").read_text())
    uji = pd.read_csv(FOLDER / "data" / "data_uji_prediksi.csv", parse_dates=["date"], index_col="date")
    bersih = pd.read_csv(FOLDER / "data" / "pekanbaru_bersih.csv", parse_dates=["date"], index_col="date")
    return info, uji, bersih


def grafik_garis(data):
    """Grafik garis suhu dengan sumbu-y mulai dari sekitar nilai data (bukan dari 0)."""
    panjang = data.reset_index(names="tanggal").melt("tanggal", var_name="seri", value_name="suhu")
    return alt.Chart(panjang).mark_line(strokeWidth=1.6).encode(
        x=alt.X("tanggal:T", title="Tanggal"),
        y=alt.Y("suhu:Q", title="Suhu (°C)", scale=alt.Scale(zero=False)),
        color=alt.Color("seri:N", title=None, legend=alt.Legend(orient="bottom")),
        tooltip=[alt.Tooltip("tanggal:T", format="%d/%m/%Y"), "seri:N", alt.Tooltip("suhu:Q", format=".2f")],
    ).interactive(bind_y=False)


def angka(x, desimal=1):
    """Format angka gaya Indonesia: 27.45 -> '27,5'."""
    return f"{x:.{desimal}f}".replace(".", ",")


# ---------- logika prediksi (sama dengan fungsi prediksi_suhu_besok di notebook) ----------
def susun_fitur(fitur, Tn, Tx, Tavg, RH_avg, ff_avg, Tavg_kemarin, Tavg_2hari_lalu, bulan):
    data = pd.DataFrame(0.0, index=[0], columns=fitur)
    data.loc[0, ["Tn", "Tx", "Tavg", "RH_avg", "ff_avg", "Tavg_kemarin", "Tavg_2hari_lalu"]] = [
        Tn, Tx, Tavg, RH_avg, ff_avg, Tavg_kemarin, Tavg_2hari_lalu]
    data.loc[0, "rentang_suhu"] = Tx - Tn
    if bulan > 1:                      # Januari = semua kolom bulan bernilai 0
        data.loc[0, f"bulan_{bulan}"] = 1
    return data


def prediksi(model, fitur, **cuaca):
    return float(model.predict(susun_fitur(fitur, **cuaca))[0])


def cek_input(rentang, Tn, Tx, Tavg, RH_avg, ff_avg, Tavg_kemarin, Tavg_2hari_lalu):
    """Kembalikan daftar pesan kesalahan. Kosong = input aman."""
    salah = []
    if not (Tn <= Tavg <= Tx):
        salah.append("Suhu harus berurutan: Tn (minimum) ≤ Tavg (rata-rata) ≤ Tx (maksimum).")
    isian = {"Tn": Tn, "Tx": Tx, "Tavg": Tavg, "RH_avg": RH_avg, "ff_avg": ff_avg,
             "Tavg kemarin": Tavg_kemarin, "Tavg 2 hari lalu": Tavg_2hari_lalu}
    for nama, nilai in isian.items():
        kolom = "Tavg" if nama.startswith("Tavg") else nama
        lo, hi = rentang[kolom]
        if not (lo <= nilai <= hi):
            salah.append(f"{nama} = {angka(nilai)} di luar rentang data historis Pekanbaru "
                         f"({angka(lo)} sampai {angka(hi)}).")
    return salah


# ---------- tampilan ----------
model, fitur = muat_model()
info, uji, bersih = muat_data()
rentang = {k: (float(bersih[k].min()), float(bersih[k].max())) for k in ["Tn", "Tx", "Tavg", "RH_avg", "ff_avg"]}
metrik = pd.DataFrame(info["metrik"]).set_index("model")
nama_final = info["model_final"]
mae_final = float(metrik.loc[nama_final, "MAE"])
mae_baseline = float(metrik.loc["Baseline", "MAE"])

st.title("🌡️ Prakiraan Suhu Rata-rata Besok, Kota Pekanbaru")
st.caption(f"Model: **{nama_final}** · rata-rata meleset di data uji 2019-2020: "
           f"**±{angka(mae_final, 2)} °C** (baseline: ±{angka(mae_baseline, 2)} °C) · "
           "Data: Climate Data Daily IDN (Kaggle), Stasiun Sultan Syarif Kasim II, 2010-2020")

tab_prediksi, tab_historis, tab_evaluasi, tab_tentang = st.tabs(
    ["Prediksi", "Coba data historis", "Evaluasi model", "Tentang"])

# ===== TAB 1: PREDIKSI =====
with tab_prediksi:
    st.subheader("Masukkan cuaca hari ini")
    contoh = bersih.median()
    with st.form("form_prediksi"):
        tanggal = st.date_input("Tanggal hari ini", value=date.today(), format="DD/MM/YYYY")
        k1, k2, k3 = st.columns(3)
        Tn = k1.number_input("Suhu minimum, Tn (°C)", value=round(float(contoh["Tn"]), 1), step=0.1, format="%.1f")
        Tavg = k2.number_input("Suhu rata-rata, Tavg (°C)", value=round(float(contoh["Tavg"]), 1), step=0.1, format="%.1f")
        Tx = k3.number_input("Suhu maksimum, Tx (°C)", value=round(float(contoh["Tx"]), 1), step=0.1, format="%.1f")
        k4, k5 = st.columns(2)
        RH_avg = k4.number_input("Kelembapan rata-rata, RH_avg (%)", value=round(float(contoh["RH_avg"])), step=1)
        ff_avg = k5.number_input("Kecepatan angin rata-rata, ff_avg (m/s)", value=round(float(contoh["ff_avg"]), 1), step=0.5, format="%.1f")
        k6, k7 = st.columns(2)
        kemarin = k6.number_input("Tavg kemarin (°C)", value=round(float(contoh["Tavg"]), 1), step=0.1, format="%.1f")
        dua_hari = k7.number_input("Tavg 2 hari lalu (°C)", value=round(float(contoh["Tavg"]), 1), step=0.1, format="%.1f")
        tombol = st.form_submit_button("Prediksi suhu besok", type="primary")

    if tombol:
        cuaca = dict(Tn=Tn, Tx=Tx, Tavg=Tavg, RH_avg=RH_avg, ff_avg=ff_avg,
                     Tavg_kemarin=kemarin, Tavg_2hari_lalu=dua_hari)
        salah = cek_input(rentang, **cuaca)
        if salah:
            st.error("Input belum bisa diproses:\n\n" + "\n".join(f"- {s}" for s in salah))
        else:
            hasil = prediksi(model, fitur, bulan=tanggal.month, **cuaca)
            besok = pd.Timestamp(tanggal) + pd.Timedelta(days=1)
            m1, m2 = st.columns(2)
            m1.metric(f"Prakiraan Tavg besok ({besok:%d/%m/%Y})", f"{angka(hasil, 2)} °C",
                      delta=f"{hasil - Tavg:+.2f} °C dari hari ini".replace(".", ","), delta_color="off")
            m2.metric("Tebakan baseline (besok = hari ini)", f"{angka(Tavg, 2)} °C")
            st.info(f"Kisaran wajar: {angka(hasil - mae_final, 1)} sampai {angka(hasil + mae_final, 1)} °C "
                    f"(± rata-rata meleset model di data uji). Bulan yang dipakai model: {NAMA_BULAN[tanggal.month - 1]}.")

# ===== TAB 2: DATA HISTORIS =====
with tab_historis:
    st.subheader("Uji model di hari yang suhu aslinya sudah diketahui")
    st.write("Pilih tanggal di data uji (2019-2020). Data cuaca hari itu diambil dari dataset, "
             "lalu model menebak suhu besoknya. Hasilnya dibandingkan dengan suhu asli.")
    pilih = st.select_slider("Tanggal (hari ini)", options=list(uji.index.date),
                             value=uji.index.date[0], format_func=lambda d: d.strftime("%d/%m/%Y"))
    baris = uji.loc[pd.Timestamp(pilih)]
    cuaca = {k: float(baris[k]) for k in ["Tn", "Tx", "Tavg", "RH_avg", "ff_avg", "Tavg_kemarin", "Tavg_2hari_lalu"]}
    tebakan = prediksi(model, fitur, bulan=pilih.month, **cuaca)
    asli = float(baris["Tavg_besok"])

    h1, h2, h3 = st.columns(3)
    h1.metric("Suhu asli besok", f"{angka(asli)} °C")
    h2.metric(f"Tebakan {nama_final}", f"{angka(tebakan, 2)} °C",
              delta=f"meleset {abs(tebakan - asli):.2f} °C".replace(".", ","), delta_color="off", delta_arrow="off")
    h3.metric("Tebakan baseline", f"{angka(cuaca['Tavg'])} °C",
              delta=f"meleset {abs(cuaca['Tavg'] - asli):.2f} °C".replace(".", ","), delta_color="off", delta_arrow="off")

    with st.expander("Data cuaca yang dipakai"):
        st.dataframe(pd.DataFrame([cuaca]).round(1), hide_index=True)

    awal = pd.Timestamp(pilih) - pd.Timedelta(days=15)
    akhir = pd.Timestamp(pilih) + pd.Timedelta(days=15)
    potong = uji.loc[awal:akhir, ["Tavg_besok", "pred_model", "pred_baseline"]].rename(
        columns={"Tavg_besok": "Asli", "pred_model": nama_final, "pred_baseline": "Baseline"})
    st.caption("Suhu besok: asli vs tebakan, 15 hari sebelum dan sesudah tanggal yang dipilih")
    st.altair_chart(grafik_garis(potong), width="stretch")

# ===== TAB 3: EVALUASI =====
with tab_evaluasi:
    st.subheader("Hasil evaluasi di data uji (2019-2020)")
    jumlah_latih = f"{info['jumlah_data_latih']:,}".replace(",", ".")
    st.write(f"Model dilatih dengan {jumlah_latih} hari data 2010-2018, lalu diuji pada "
             f"{info['jumlah_data_uji']} hari data 2019-2020 yang belum pernah dilihat model.")
    e1, e2 = st.columns([3, 2])
    e1.dataframe(metrik.round(3), width="stretch")
    batang = alt.Chart(metrik.reset_index()).mark_bar().encode(
        x=alt.X("MAE:Q", title="MAE (°C), makin pendek makin bagus"),
        y=alt.Y("model:N", title=None, sort=None, axis=alt.Axis(labelLimit=220)),
        color=alt.condition(alt.datum.model == nama_final, alt.value("#c0392b"), alt.value("#9aa5b1")),
        tooltip=["model", alt.Tooltip("MAE:Q", format=".3f")])
    e2.altair_chart(batang, width="stretch")
    st.markdown("**Cara baca:** MAE = rata-rata meleset dalam °C. RMSE = mirip MAE, tapi meleset besar "
                "dihukum lebih berat. R² = seberapa besar naik-turun suhu yang bisa dijelaskan model "
                "(1 = sempurna, 0 = sama saja dengan menebak rata-rata).")
    st.caption("Suhu besok sepanjang data uji: asli vs tebakan model final (bisa di-zoom dan digeser)")
    st.altair_chart(grafik_garis(uji[["Tavg_besok", "pred_model"]].rename(
        columns={"Tavg_besok": "Asli", "pred_model": nama_final})), width="stretch")

# ===== TAB 4: TENTANG =====
with tab_tentang:
    st.subheader("Tentang aplikasi")
    st.markdown(f"""
Aplikasi ini bagian dari **Individual Project Pembelajaran Mesin**, M. Arief (2455301093), 3 TI C,
Politeknik Caltex Riau.

- **Masalah:** memprakirakan suhu rata-rata (Tavg) hari berikutnya di Kota Pekanbaru.
- **Data:** Climate Data Daily IDN di Kaggle (diunggah oleh greegtitan), Stasiun Meteorologi
  Sultan Syarif Kasim II (station_id 96109), 1 Januari 2010 sampai 31 Desember 2020.
- **Fitur (19):** Tn, Tx, Tavg, RH_avg, ff_avg hari ini, Tavg kemarin, Tavg 2 hari lalu,
  rentang suhu (Tx - Tn), dan bulan (one-hot, 11 kolom).
- **Model yang dibandingkan:** baseline (besok = hari ini), Linear Regression, Random Forest,
  dan Random Forest hasil tuning. Model final: **{nama_final}**.

**Batasan**
- Data hanya sampai tahun 2020 dan hanya dari satu stasiun.
- Input cuaca masih diisi manual, belum mengambil data cuaca otomatis.
- Ini hasil analisis data untuk tugas kuliah, **bukan pengganti prakiraan resmi BMKG**.
""")
