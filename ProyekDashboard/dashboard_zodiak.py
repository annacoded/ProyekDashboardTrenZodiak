# =============================================================================
# DASHBOARD STREAMLIT - TREN PENCARIAN ZODIAK DI INDONESIA (2020–2025)
# =============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# =============================================================================
# 0. KONFIGURASI HALAMAN & LOAD DATA
# =============================================================================
st.set_page_config(
    page_title="Tren Zodiak Indonesia",
    layout="wide",
    page_icon="🔮"
)

@st.cache_data
def load_data(file_name):
    df_wide = pd.read_excel(file_name, header=2)
    df_long = pd.melt(df_wide, id_vars=['Bulan'], var_name='Zodiak', value_name='Minat')
    df = df_long.rename(columns={'Bulan': 'Tanggal'})
    df['Tanggal'] = pd.to_datetime(df['Tanggal'])
    df['Tahun'] = df['Tanggal'].dt.year
    df['Bulan'] = df['Tanggal'].dt.strftime('%m - %B')
    
    # =======================================================
    #  METRIK BARU #2 ---
    # 1. Urutkan data agar kalkulasi MA benar
    df = df.sort_values(by=['Zodiak', 'Tanggal'])
    
    # 2. Hitung Rata-rata Bergerak (Moving Average) 3 bulan
    #    Kita .groupby('Zodiak') agar kalkulasi MA-nya terpisah antar zodiak
    df['Minat_MA_3Bulan'] = df.groupby('Zodiak')['Minat'].rolling(window=3, min_periods=1).mean().reset_index(level=0, drop=True)
    # =======================================================
    
    return df

NAMA_FILE_ANDA = 'data_12_zodiak.xlsx'
df = load_data(NAMA_FILE_ANDA)

# =============================================================================
# 1. JUDUL 
# =============================================================================
st.markdown("<h1 style='text-align: center; color: #7B68EE;'>🔮 Analisis Tren Pencarian Zodiak di Indonesia (2020–2025)</h1>", unsafe_allow_html=True)
st.markdown("""
<p style='text-align:center; font-size:18px;'>
Apakah masyarakat Indonesia masih percaya pada ramalan bintang?   
Melalui data <b>Google Trends</b>, kita bisa melihat kapan zodiak paling ramai dicari —   
dan zodiak mana yang paling populer selama lima tahun terakhir. ✨
</p>
""", unsafe_allow_html=True)

st.markdown("---")

# =============================================================================
# 2. LATAR BELAKANG & TUJUAN
# =============================================================================
st.subheader("🧠 Latar Belakang")
st.info("""
Zodiak bukan sekadar ramalan — tapi bagian dari budaya digital Indonesia.   
Setiap tahun, terutama di awal tahun, masyarakat kembali mencari tahu tentang bintang mereka.   
Visualisasi ini dibuat untuk melihat bagaimana minat masyarakat berubah sepanjang waktu.
""")

st.subheader("🎯 Pertanyaan Analitis")
st.markdown("""
1️⃣ Zodiak mana yang paling populer selama 2020–2025?   
2️⃣ Bagaimana perubahan tren pencarian setiap zodiak dari tahun ke tahun?   
3️⃣ Apakah ada pola musiman pada pencarian zodiak?
""")

st.markdown("---")

# =============================================================================
# 3. FILTER INTERAKTIF
# =============================================================================
st.sidebar.header("⚙️ Filter Interaktif")

min_date = df['Tanggal'].min().date()
max_date = df['Tanggal'].max().date()

date_range = st.sidebar.date_input(
    "Pilih Rentang Tanggal",
    (min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

all_zodiacs = df['Zodiak'].unique()
selected_zodiacs = st.sidebar.multiselect(
    "Pilih Zodiak",
    options=all_zodiacs,
    default=list(all_zodiacs[:4]) # Default menampilkan 4 zodiak pertama
)

start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1])
df_filtered = df[
    (df['Tanggal'] >= start_date) &
    (df['Tanggal'] <= end_date) &
    (df['Zodiak'].isin(selected_zodiacs))
]

# =============================================================================
# 4. VISUALISASI
# =============================================================================
st.header("📊 Visualisasi Data")

if df_filtered.empty:
    st.warning("⚠️ Tidak ada data yang sesuai dengan filter kamu. Coba ubah pilihan zodiak atau tanggal.")
else:
    # --- Bar Chart: Zodiak Paling Populer (Metrik Baru #1) ---
    st.subheader("🔥 Zodiak Paling Populer di Indonesia")
    st.markdown("Zodiak apa yang paling sering dicari masyarakat Indonesia?")
    
    # Metrik Baru #1 (Rata-Rata Minat)
    df_avg_minat = df_filtered.groupby('Zodiak')['Minat'].mean().reset_index().sort_values(by='Minat', ascending=False)
    
    fig_bar = px.bar(
        df_avg_minat,
        x='Zodiak', y='Minat',
        color='Zodiak',
        title="✨ Rata-Rata Minat Berdasarkan Zodiak",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    # =======================================================
    # --- 2: Line Chart DENGAN METRIK BARU #2 ---
    # =======================================================
    st.subheader("📈 Perjalanan Tren Pencarian Zodiak dari Waktu ke Waktu")
    st.markdown("Bagaimana perubahan minat masyarakat terhadap zodiak dari tahun ke tahun?")
    
    # Buat chart dasar (data mentah 'Minat')
    fig_line = px.line(
        df_filtered,
        x='Tanggal', y='Minat', color='Zodiak',
        
        title="📆 Tren Pencarian Zodiak (Garis Putus-putus = Tren Halus 3 Bulan)",
        color_discrete_sequence=px.colors.qualitative.Vivid
    )
    # Buat garis data asli agak transparan
    fig_line.update_traces(opacity=0.7) 

    # Tambahkan garis Rata-rata Bergerak (MA) (Metrik Baru #2)
    # Kita buat garisnya putus-putus (dash)
    fig_line.add_traces(
        px.line(
            df_filtered,
            x='Tanggal', y='Minat_MA_3Bulan', color='Zodiak',
        ).update_traces(line=dict(dash='dash')).data
    )
    
    # Highlight area anomali (Mei 2020)
    fig_line.add_vrect(
    x0="2020-05-01", x1="2020-05-31",
    fillcolor="red", opacity=0.15,
    annotation_text="Anomali Mei 2020",
    annotation_position="top left"
    )

    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("""
    > ⚠️ **Catatan Anomali:** Terlihat lonjakan yang tidak biasa di **Mei 2020**.   
    > Lonjakan ini (rata-rata 83,9) diduga berkaitan dengan meningkatnya aktivitas daring selama awal pandemi,   
    > di mana masyarakat banyak mencari hiburan bertema kepribadian dan zodiak.
    """)

    # --- Heatmap: Pola Musiman ---
    st.subheader("🌈 Pola Musiman Pencarian Zodiak per Bulan")
    st.markdown("Kapan tiap zodiak mencapai puncak popularitasnya?")
    df_heatmap_data = df_filtered.groupby(['Bulan', 'Zodiak'])['Minat'].mean().reset_index()
    df_pivot = df_heatmap_data.pivot_table(index='Zodiak', columns='Bulan', values='Minat')
    fig_heatmap = px.imshow(
        df_pivot,
        title="🌟 Pola Musiman (Zodiak vs Bulan)",
        aspect="auto",
        color_continuous_scale='RdPu'
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

# =============================================================================
# 5. INSIGHT & REKOMENDASI
# =============================================================================
st.markdown("---")
st.header("💡 Insight & Rekomendasi")

st.success("""
### 🔍 **Fenomena “Ramalan Tahun Baru” Masih Sangat Kuat**
Tren pencarian untuk semua zodiak meningkat tajam setiap bulan **Januari**, terutama pada awal tahun baru.   
Pola ini konsisten selama 2020–2025, menunjukkan bahwa masyarakat Indonesia memiliki kebiasaan mencari
ramalan atau prediksi zodiak saat pergantian tahun.

**➡️ Rekomendasi:** Media lifestyle, influencer, dan brand digital dapat merancang kampanye bertema   
"Ramalan Zodiak Tahun Ini" atau "Prediksi Cinta 2025" di bulan Januari–Februari untuk menarik engagement.

---

### 🌟 **Pisces, Aquarius, dan Scorpio Paling Populer**
Ketiga zodiak ini menempati posisi **tiga besar pencarian tertinggi** di Google Trends Indonesia.   
Pisces dan Aquarius konsisten mendominasi di seluruh periode analisis, sedangkan Scorpio kerap naik   
di pertengahan tahun.   
Pola ini bisa berkaitan dengan tren konten astrologi di media sosial yang banyak membahas sisi emosional, sensitif, dan misterius — karakter yang diasosiasikan dengan tiga zodiak ini.

**➡️ Rekomendasi:** Kreator konten dapat membuat kampanye musiman bertema tiga zodiak populer ini.   
Misalnya konten “Top 3 Zodiak Paling Viral di 2025” atau “Prediksi Karier untuk Pisces, Aquarius, dan Scorpio.”

---

### 📅 **Pola Musiman Berdasarkan Bulan Lahir**
Dari heatmap, terlihat bahwa setiap zodiak mencapai puncak pencarian pada bulan kelahirannya masing-masing:
Aquarius (Januari-Februari), Pisces (Februari–Maret), Gemini (Mei–Juni), dan Leo (Juli–Agustus).   
Hal ini menunjukkan bahwa pengguna cenderung mencari zodiak mereka sendiri menjelang ulang tahun.

**➡️ Rekomendasi:** Gunakan *personalized marketing* seperti “It’s Pisces Season!” atau “Bulan Kamu, Bulan Keberuntunganmu!”   
Strategi ini efektif untuk meningkatkan interaksi dan loyalitas audiens.
""")


# =============================================================================
# 5B. TOP 3 ZODIAK PALING POPULER (VISUAL MINI)
# =============================================================================
st.markdown("### 🏆 Top 3 Zodiak dengan Rata-rata Minat Tertinggi")

# Hitung rata-rata keseluruhan 
df_top3 = df.groupby('Zodiak')['Minat'].mean().reset_index().sort_values(by='Minat', ascending=False).head(3)

# Tampilkan dalam bentuk kartu (st.metric)
col1, col2, col3 = st.columns(3)
col1.metric(label=f"🥇 {df_top3.iloc[0]['Zodiak']}", value=round(df_top3.iloc[0]['Minat'], 1))
col2.metric(label=f"🥈 {df_top3.iloc[1]['Zodiak']}", value=round(df_top3.iloc[1]['Minat'], 1))
col3.metric(label=f"🥉 {df_top3.iloc[2]['Zodiak']}", value=round(df_top3.iloc[2]['Minat'], 1))

# =======================================================
# --- PERBAIKAN 3: INDENTASI ERROR DIPERBAIKI ---
# =======================================================
# Visual tambahan: bar chart kecil sebagai pembanding
fig_top3 = px.bar(
    df_top3,
    x='Zodiak',
    y='Minat',
    title="🌟 Perbandingan Rata-Rata Minat Top 3 Zodiak",
    color='Zodiak',
    color_discrete_sequence=px.colors.qualitative.Pastel
)
st.plotly_chart(fig_top3, use_container_width=True)


# =============================================================================
# 6. FOOTER
# =============================================================================
st.markdown("---")
st.caption("""
📍 **Sumber Data:** Google Trends (data diambil dari file `data_12_zodiak.xlsx`)   
🧹 **Proses Cleaning:** Unpivot data, ubah format tanggal, penanganan nilai kosong, dan normalisasi teks.   
🕒 Terakhir diperbarui: Oktober 2025
""")