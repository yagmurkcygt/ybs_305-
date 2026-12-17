from pathlib import Path
import duckdb
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict

aday_yollar = [
    Path("ybs_305-/nova_dbt/dev.duckdb"),
    Path("nova_dbt/dev.duckdb"),
]
db_yolu = next((p for p in aday_yollar if p.exists()), None)

con = duckdb.connect(database=str(db_yolu), read_only=True)
df = con.execute("SELECT * FROM fct_sehir_performans").df()
con.close()

hedef = "toplam_kar"
ozellik_adaylari = [
    "bolge",
    "nufus",
    "toplam_siparis_sayisi",
    "tatil_gunu_siparis_sayisi",
    "tekil_musteri_sayisi",
    "ortalama_sepet_tutari",
]


X = pd.get_dummies(df[ozellik_adaylari], columns=["bolge"], drop_first=False)
y = df[hedef]

kf = KFold(n_splits=5, shuffle=True, random_state=42)

modeller = {
    "Linear Regression": LinearRegression(),
    "Random Forest Regressor": RandomForestRegressor(n_estimators=100, random_state=42),
}

for ad, model in modeller.items():
    tahminler = cross_val_predict(model, X, y, cv=kf)
    mae = mean_absolute_error(y, tahminler)
    r2 = r2_score(y, tahminler)
    print(f"\n=== {ad} (5-Fold CV) ===")
    print(f"MAE: {mae:,.2f} | R2: {r2:.4f}")
    import joblib

# En iyi modeli (genelde Random Forest veya R2'si yüksek olan) tüm veriyle eğit ve kaydet
secilen_model = RandomForestRegressor(n_estimators=100, random_state=42)
secilen_model.fit(X, y)

# Modeli ve kullandığı sütun isimlerini kaydet
kayit_klasoru = Path("model")
joblib.dump(secilen_model, kayit_klasoru / "model.joblib")
joblib.dump(list(X.columns), kayit_klasoru / "ozellikler.joblib")
print("\nModel ve ozellikler model/ klasorune kaydedildi!")
