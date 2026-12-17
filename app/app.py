import streamlit as st
import joblib
import pandas as pd
from pathlib import Path

# Sayfa ayarları
st.set_page_config(
    page_title="NovaPerakende Kâr Tahmini",
    page_icon="📊",
    layout="centered"
)

# Model ve özellik listesini yükle
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"

model = joblib.load(MODEL_DIR / "model.joblib")
ozellikler = joblib.load(MODEL_DIR / "ozellikler.joblib")

# Başlık
st.title("📊 NovaPerakende Şehir Kâr Tahmin Uygulaması")
st.write("Şehir, nüfus, tatil oranı ve satış parametrelerini girerek tahmini **toplam kârı** hesaplayın.")

st.subheader("Şehir ve Satış Bilgileri")

col1, col2 = st.columns(2)

with col1:
    bolge = st.selectbox(
        "Bölge",
        ["Marmara", "Ege", "Akdeniz", "İç Anadolu", "Karadeniz", "Doğu Anadolu", "Güneydoğu"]
    )
    nufus = st.number_input("Nüfus", min_value=1000, max_value=25000000, value=500000, step=50000)
    tatil_siparis_orani = st.slider("Tatil Sipariş Oranı (%)", min_value=0.0, max_value=100.0, value=10.0, step=0.5)

with col2:
    toplam_siparis_sayisi = st.number_input("Toplam Sipariş Sayısı", min_value=1, max_value=1000000, value=230, step=10)
    ortalama_sepet_tutari = st.number_input("Ortalama Sepet Tutarı (TL)", min_value=10.0, max_value=100000.0, value=1350.0, step=50.0)

if st.button("Tahmini Kârı Hesapla", type="primary"):
    # Girdi verisini hazırla
    girdi = pd.DataFrame([{
        "bolge": bolge,
        "nufus": nufus,
        "toplam_siparis_sayisi": toplam_siparis_sayisi,
        "tatil_siparis_orani": tatil_siparis_orani,
        "ortalama_sepet_tutari": ortalama_sepet_tutari
    }])

    # One-hot encoding uygula ve eğitimdeki sütun sırasıyla hizala
    girdi_encoded = pd.get_dummies(girdi, columns=["bolge"], drop_first=False)
    girdi_encoded = girdi_encoded.reindex(columns=ozellikler, fill_value=0)

    tahmin = model.predict(girdi_encoded)[0]
    st.success(f"💰 Tahmini Toplam Kâr: **{tahmin:,.2f} TL**")
