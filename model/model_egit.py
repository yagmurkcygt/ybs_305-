import duckdb
import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error

# Dosya yolları
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "nova_dbt" / "dev.duckdb"
MODEL_DIR = Path(__file__).resolve().parent
MODEL_DIR.mkdir(exist_ok=True)

# DuckDB'den güncel veriyi çek
con = duckdb.connect(str(DB_PATH), read_only=True)
df = con.execute("SELECT * FROM fct_sehir_performans").df()
con.close()

# Eksik değer varsa temizle
df = df.dropna(subset=["toplam_kar", "nufus", "toplam_siparis_sayisi", "tatil_siparis_orani", "ortalama_sepet_tutari"])

# Hedef ve özellikler (tekil_musteri_sayisi ve ham tatil siparişi çıkarıldı, tatil_siparis_orani eklendi)
ozellikler_ham = ["bolge", "nufus", "toplam_siparis_sayisi", "tatil_siparis_orani", "ortalama_sepet_tutari"]
X = pd.get_dummies(df[ozellikler_ham], columns=["bolge"], drop_first=False)
y = df["toplam_kar"]

# İki modeli 5-Fold Cross Validation ile karşılaştır
modeller = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42)
}

en_iyi_model = None
en_iyi_skor = -999
en_iyi_isim = ""

print("=== Model Karşılaştırma (5-Fold CV R²) ===")
for isim, model in modeller.items():
    skorlar = cross_val_score(model, X, y, cv=5, scoring="r2")
    ort_skor = skorlar.mean()
    print(f"{isim}: R² = {ort_skor:.4f}")
    if ort_skor > en_iyi_skor:
        en_iyi_skor = ort_skor
        en_iyi_model = model
        en_iyi_isim = isim

# En iyi modeli tüm veriyle eğit
en_iyi_model.fit(X, y)
tahminler = en_iyi_model.predict(X)
print(f"\nSeçilen Model: {en_iyi_isim}")
print(f"Eğitim R²: {r2_score(y, tahminler):.4f}")
print(f"Eğitim MAE: {mean_absolute_error(y, tahminler):,.2f} TL")

# Modeli ve sütun isimlerini kaydet
joblib.dump(en_iyi_model, MODEL_DIR / "model.joblib")
joblib.dump(list(X.columns), MODEL_DIR / "ozellikler.joblib")
print("\nModel ve ozellikler.joblib basariyla kaydedildi!")
