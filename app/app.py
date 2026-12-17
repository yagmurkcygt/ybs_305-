from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

# Sayfa ayarları
st.set_page_config(page_title="NovaPerakende Kâr Tahmini", page_icon="📊", layout="centered")

st.title("📊 NovaPerakende Şehir Kâr Tahmin Uygulaması")
st.write("Şehir, tatil günü ve satış parametrelerini girerek tahmini **toplam kârı** hesaplayın.")

# Model ve sütun isimlerini yükle
MODEL_DIR = Path(__file__).resolve().parent.parent / "model"
model = joblib.load(MODEL_DIR / "model.joblib")
ozellik_sutunlari = joblib.load(MODEL_DIR / "ozellikler.joblib")

# Bölge listesini modelin öğrendiği sütunlardan otomatik çıkar
bolge_sutunlari = [c for c in ozellik_sutunlari if c.startswith("bolge_")]
bolgeler = [c.replace("bolge_", "") for c in bolge_sutunlari]

st.subheader("Şehir ve Satış Bilgileri")

col1, col2 = st.columns(2)

with col1:
    bolge = st.selectbox("Bölge", bolgeler)
    nufus = st.number_input("Nüfus", min_value=10000, max_value=20000000, value=1000000, step=50000)
    tatil_gunu_siparis_sayisi = st.number_input("Tatil Günü Sipariş Sayısı", min_value=0, value=10, step=1)

with col2:
    toplam_siparis_sayisi = st.number_input("Toplam Sipariş Sayısı", min_value=1, value=100, step=10)
    tekil_musteri_sayisi = st.number_input("Tekil Müşteri Sayısı", min_value=1, value=80, step=10)
    ortalama_sepet_tutari = st.number_input("Ortalama Sepet Tutarı (TL)", min_value=10.0, value=500.0, step=50.0)

if st.button("Tahmini Kârı Hesapla", type="primary"):
    # Kullanıcı girdilerini modelin beklediği DataFrame formatına çevir
    girdi_dict = {
        "nufus": nufus,
        "toplam_siparis_sayisi": toplam_siparis_sayisi,
        "tatil_gunu_siparis_sayisi": tatil_gunu_siparis_sayisi,
        "tekil_musteri_sayisi": tekil_musteri_sayisi,
        "ortalama_sepet_tutari": ortalama_sepet_tutari,
    }
    
    # Tüm bölge sütunlarını 0 yap, sadece seçilen bölgeyi 1 yap
    for b_col in bolge_sutunlari:
        girdi_dict[b_col] = 1 if b_col == f"bolge_{bolge}" else 0

    girdi_df = pd.DataFrame([girdi_dict])
    # Sütun sırasını eğitimdeki sırayla birebir eşleştir
    girdi_df = girdi_df[ozellik_sutunlari]

    tahmin = model.predict(girdi_df)[0]

    st.success(f"💰 Tahmini Toplam Kâr: **{tahmin:,.2f} TL**")
