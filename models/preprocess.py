import pandas as pd
from pathlib import Path
from sklearn.preprocessing import MinMaxScaler

# =====================================================
# PATH PROJECT
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw" / "emisi-data.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "cleaned_emisi.csv"

print("=" * 50)
print("TRANSPARANSI EMISI - PREPROCESSING")
print("=" * 50)
print("Input :", INPUT_FILE)
print("Output:", OUTPUT_FILE)

# =====================================================
# LOAD DATASET
# =====================================================

try:
    df = pd.read_csv(INPUT_FILE, encoding="utf-8")
except:
    try:
        df = pd.read_csv(INPUT_FILE, encoding="latin1")
    except:
        df = pd.read_csv(INPUT_FILE, encoding="cp1252")

print("Dataset berhasil dibaca")
print(f"Jumlah data: {len(df)}")

# =====================================================
# RENAME KOLOM
# =====================================================

rename_columns = {
    "No": "id",
    "Tahun": "tahun",
    "Wilayah": "wilayah",
    "Provinsi": "provinsi",
    "Jumlah Kendaraan (unit)": "jumlah_kendaraan",
    "Jumlah Industri Aktif (unit)": "jumlah_industri",
    "Suhu Rata-rata (°C)": "suhu",
    "Kelembaban (%)": "kelembaban",
    "PM2.5 (µg/m³)": "pm25",
    "CO2 Equiv. Emisi Transportasi (Ton/Tahun)": "co2",
    "Tipe Wilayah": "tipe_wilayah"
}

df.rename(columns=rename_columns, inplace=True)

print("\nKolom:")
print(df.columns.tolist())

# =====================================================
# HAPUS SPASI BERLEBIH
# =====================================================

for col in df.columns:
    if df[col].dtype == "object":
        df[col] = df[col].astype(str).str.strip()

# =====================================================
# CEK MISSING VALUE
# =====================================================

print("\nMissing Value:")
print(df.isnull().sum())

# =====================================================
# HANDLE MISSING VALUE NUMERIK
# =====================================================

numeric_cols = [
    "jumlah_kendaraan",
    "jumlah_industri",
    "suhu",
    "kelembaban",
    "pm25",
    "co2"
]

for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())

# =====================================================
# STATUS UDARA
# =====================================================

def generate_status(pm25, co2):

    if pm25 > 35 or co2 > 5000:
        return "Critical"

    elif pm25 >= 20 or co2 >= 1000:
        return "Warning"

    else:
        return "Safe"

df["status_udara"] = df.apply(
    lambda row: generate_status(
        row["pm25"],
        row["co2"]
    ),
    axis=1
)

# =====================================================
# AEIS SCORE
# =====================================================

aeis_features = [
    "pm25",
    "co2",
    "jumlah_kendaraan",
    "jumlah_industri"
]

scaler = MinMaxScaler()

scaled = scaler.fit_transform(df[aeis_features])

scaled_df = pd.DataFrame(
    scaled,
    columns=aeis_features
)

risk_score = (
    scaled_df["pm25"] * 0.40 +
    scaled_df["co2"] * 0.30 +
    scaled_df["jumlah_kendaraan"] * 0.20 +
    scaled_df["jumlah_industri"] * 0.10
)

df["aeis_score"] = (
    100 - (risk_score * 100)
).round(0)

df["aeis_score"] = df["aeis_score"].clip(
    lower=0,
    upper=100
)

# =====================================================
# AEIS CATEGORY
# =====================================================

def aeis_category(score):

    if score >= 80:
        return "Excellent"

    elif score >= 60:
        return "Good"

    elif score >= 40:
        return "Warning"

    else:
        return "Critical"

df["aeis_category"] = df["aeis_score"].apply(
    aeis_category
)

# =====================================================
# HASIL
# =====================================================

print("\nDistribusi Status Udara:")
print(df["status_udara"].value_counts())

print("\nDistribusi AEIS:")
print(df["aeis_category"].value_counts())

# =====================================================
# SIMPAN
# =====================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 50)
print("PREPROCESSING BERHASIL")
print("=" * 50)
print(f"File tersimpan:")
print(OUTPUT_FILE)