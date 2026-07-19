import streamlit as pd
import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd

# ==========================================
# DATASET SIMULASI WILAYAH BANDUNG RAYA
# ==========================================
# Ini adalah data koordinat dan atribut desa untuk simulasi peta Anda
data_desa = {
    'Nama Desa/Kelurahan': [
        'Coblong', 'Tamansari', 'Ciumbuleuit', 'Dago', 
        'Isola', 'Cipaganti', 'Lebak Siliwangi', 'Sadang Serang'
    ],
    'Latitude': [-6.8848, -6.8975, -6.8732, -6.8650, -6.8580, -6.8920, -6.8880, -6.8900],
    'Longitude': [107.6138, 107.6100, 107.6050, 107.6200, 107.5950, 107.6030, 107.6100, 107.6250],
    'Status Jargas': [
        'Terlayani', 'Blank Spot', 'Blank Spot', 'Terlayani', 
        'Blank Spot', 'Terlayani', 'Terlayani', 'Blank Spot'
    ],
    'Jumlah RT Miskin': [12, 45, 38, 8, 50, 15, 5, 29],
    'Hasil Prediksi ML': [
        'Bukan', 'Prioritas PLTS', 'Prioritas PLTS', 'Bukan', 
        'Prioritas PLTS', 'Bukan', 'Bukan', 'Prioritas PLTS'
    ]
}

df = pd.DataFrame(data_desa)

# Simulasi koordinat pipa gas aktif (Garis Biru)
pipa_gas = [
    [[-6.8848, 107.6138], [-6.8975, 107.6100]],
    [[-6.8920, 107.6030], [-6.8880, 107.6100]]
]

# ==========================================
# PENGATURAN LAYOUT STREAMLIT
# ==========================================
st.set_page_config(layout="wide")
st.title("⚡ Peta Interaktif Transisi Energi Bandung Raya")
st.markdown("---")

# Membagi halaman menjadi 2 kolom (Kiri: Peta, Kanan: Ringkasan Eksekutif & Legenda)
kolom_peta, kolom_info = st.columns([2, 1])

with kolom_peta:
    st.subheader("Peta Spasial Interaktif")
    
    # Inisialisasi Peta Folium (Fokus di Kota Bandung)
    m = folium.Map(location=[-6.8848, 107.6138], zoom_start=13, control_scale=True)
    
    # Komponen North Arrow (Arah Panah Utara) sederhana menggunakan HTML
    north_arrow_html = '''
    <div style="position: fixed; bottom: 50px; left: 10px; width: 40px; height: 40px; 
    background-color: white; border: 2px solid grey; z-index:9999; font-size:20px; 
    text-align: center; line-height: 40px; font-weight: bold; border-radius: 5px;">
    ↑ <span style="font-size: 10px; display: block; margin-top: -15px;">N</span>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(north_arrow_html))

    # 1. LAYER: Pipa Gas Aktif & Buffer 500m
    fg_jargas = folium.FeatureGroup(name="Jaringan Pipa Gas & Buffer", show=True)
    
    for line in pipa_gas:
        # Garis Pipa Gas (Warna Biru)
        folium.PolyLine(line, color="blue", weight=4, opacity=0.8).add_to(fg_jargas)
        # Buffer 500m (Poligon Transparan dengan garis putus-putus)
        folium.PolyLine(line, color="navy", weight=20, opacity=0.15).add_to(fg_jargas)
        
    fg_jargas.add_to(m)

    # 2. LAYER: Hasil Analisis Wilayah (Blank Spot & ML Prioritas)
    fg_wilayah = folium.FeatureGroup(name="Analisis Wilayah (Desa)", show=True)
    
    for idx, row in df.iterrows():
        # Penentuan Warna Berdasarkan Aturan Soal
        if row['Status Jargas'] == 'Blank Spot':
            warna_isi = 'red'  # Blank Spot = Merah
        else:
            warna_isi = 'blue'
            
        if row['Hasil Prediksi ML'] == 'Prioritas PLTS':
            warna_tepi = 'green'  # Prioritas PLTS = Hijau
        else:
            warna_tepi = 'gray'   # Tidak Prioritas = Abu-abu
            
        # Format teks pop-up saat poligon/titik diklik
        teks_popup = f"""
        <div style='font-family: Arial; font-size: 12px; width: 200px;'>
            <b>Desa/Kelurahan:</b> {row['Nama Desa/Kelurahan']}<br>
            <b>Status Jargas:</b> {row['Status Jargas']}<br>
            <b>Jumlah RT Miskin:</b> {row['Jumlah RT Miskin']}<br>
            <b>Rekomendasi ML:</b> {row['Hasil Prediksi ML']}
        </div>
        """
        
        # Menggambar wilayah (disimulasikan dengan lingkaran luas/wilayah terdampak)
        folium.CircleMarker(
            location=[row['Latitude'], row['Longitude']],
            radius=25,
            color=warna_tepi,       # Warna Tepi (Hasil Prediksi ML)
            fill=True,
            fill_color=warna_isi,  # Warna Isi (Status Jargas)
            fill_opacity=0.6,
            popup=folium.Popup(teks_popup, max_width=250)
        ).add_to(fg_wilayah)

    fg_wilayah.add_to(m)

    # Menambahkan Layer Control (Checkbox di pojok kanan atas)
    folium.LayerControl(position='topright').add_to(m)

    # Menampilkan Peta ke Web Streamlit
    st_folium(m, width=800, height=550)

with kolom_info:
    # 3. PENAMBAHAN KONTEKS: Ringkasan Eksekutif
    st.subheader("📝 Ringkasan Eksekutif")
    st.write(
        "Peta interaktif ini dirancang untuk membantu Bappeda dan Dinas ESDM dalam memetakan "
        "wilayah transisi energi di Bandung Raya. Fokus utama analisis adalah mengidentifikasi "
        "kawasan *blank spot* yang belum terjangkau oleh Jaringan Gas (Jargas) nasional, sekaligus "
        "menentukan prioritas wilayah pemasangan Pembangkit Listrik Tenaga Surya (PLTS) Komunal."
    )
    st.write(
        "Melalui integrasi model Machine Learning (Random Forest), wilayah pemukiman berpendapatan rendah "
        "yang berada di luar radius layanan energi fosil diklasifikasikan secara otomatis. Hasil ini "
        "diharapkan mampu meminimalisir salah sasaran dalam alokasi anggaran infrastruktur energi bersih ke depan."
    )
    
    # Legenda Peta
    st.markdown("---")
    st.subheader("📍 Legenda Peta")
    st.markdown("""
    *   🔵 **Garis Biru:** Pipa Gas Aktif  
    *   ⚪ **Poligon Transparan:** Buffer Area Jargas (500 meter)  
    *   🔴 **Isi Merah:** Wilayah *Blank Spot* (Tanpa Jargas)  
    *   🟢 **Garis Tepi Hijau:** Prioritas Utama Pemasangan PLTS Komunal  
    *   ⚫ **Garis Tepi Abu-abu:** Wilayah Tidak Prioritas PLTS  
    """)