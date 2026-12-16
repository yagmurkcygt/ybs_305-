from pathlib import Path
import duckdb

aday_yollar = [
    Path("ybs_305-/nova_dbt/dev.duckdb"),
    Path("nova_dbt/dev.duckdb"),
]

db_yolu = next((p for p in aday_yollar if p.exists()), None)

if db_yolu is None:
    print("HATA: dev.duckdb dosyası bulunamadı. Mevcut klasör:", Path.cwd())
else:
    print("Bağlanılan veritabanı:", db_yolu)
    con = duckdb.connect(database=str(db_yolu), read_only=True)
    df = con.execute("SELECT * FROM fct_sehir_performans").df()
    print("Satır ve sütun sayısı:", df.shape)
    print("\nSütunlar ve boş olmayan değer sayıları:")
    print(df.notnull().sum())
    print("\nİlk 5 satır:")
    print(df.head())
    con.close()
