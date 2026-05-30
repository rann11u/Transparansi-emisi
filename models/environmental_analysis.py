import pandas as pd
from pathlib import Path
import json

# =====================================================
# PATH
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "cleaned_emisi.csv"
)

OUTPUT_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "environmental_insight.json"
)

# =====================================================
# LOAD DATA
# =====================================================

df = pd.read_csv(DATA_FILE)

print("=" * 50)
print("ENVIRONMENTAL ANALYSIS")
print("=" * 50)

# =====================================================
# SUMMARY NASIONAL
# =====================================================

avg_pm25 = round(df["pm25"].mean(), 2)

avg_co2 = round(df["co2"].mean(), 2)

province_status = (
    df.groupby("provinsi")["status_udara"]
    .agg(lambda x: x.mode()[0])
)

critical_regions = int(
    (province_status == "Critical").sum()
)

warning_regions = int(
    (province_status == "Warning").sum()
)

safe_regions = int(
    (province_status == "Safe").sum()
)

# =====================================================
# CEK TIPE WILAYAH
# =====================================================

print("\nDistribusi Tipe Wilayah:")
print(df["tipe_wilayah"].value_counts())

# =====================================================
# URBAN VS RURAL
# =====================================================

urban_df = df[
    df["tipe_wilayah"]
    .astype(str)
    .str.lower()
    .isin([
        "urban",
        "perkotaan",
        "kota"
    ])
]

rural_df = df[
    df["tipe_wilayah"]
    .astype(str)
    .str.lower()
    .isin([
        "rural",
        "non-urban",
        "pedesaan",
        "desa"
    ])
]

urban_pm25 = (
    round(urban_df["pm25"].mean(), 2)
    if not urban_df.empty
    else 0
)

rural_pm25 = (
    round(rural_df["pm25"].mean(), 2)
    if not rural_df.empty
    else 0
)

urban_co2 = (
    round(urban_df["co2"].mean(), 2)
    if not urban_df.empty
    else 0
)

rural_co2 = (
    round(rural_df["co2"].mean(), 2)
    if not rural_df.empty
    else 0
)

# =====================================================
# TOP RISK REGIONS
# =====================================================

top_risk = (
    df.groupby(
        ["wilayah", "provinsi"]
    )
    .agg({
        "aeis_score": "mean",
        "status_udara": lambda x: x.mode()[0]
    })
    .reset_index()
    .sort_values(
        by="aeis_score",
        ascending=True
    )
    .head(5)
)

top_risk["aeis_score"] = (
    top_risk["aeis_score"]
    .round(2)
)

top_risk_regions = (
    top_risk.to_dict(
        orient="records"
    )
)

# =====================================================
# EMISSION TREND
# =====================================================

trend = (
    df.groupby("tahun")
    .agg({
        "pm25": "mean",
        "co2": "mean",
        "aeis_score": "mean"
    })
    .reset_index()
)

trend = trend.round(2)

trend_data = (
    trend.to_dict(
        orient="records"
    )
)

# =====================================================
# FEATURE CORRELATION
# =====================================================

correlation = (
    df[
        [
            "jumlah_kendaraan",
            "jumlah_industri",
            "pm25",
            "co2"
        ]
    ]
    .corr()
    .round(2)
)

correlation_data = (
    correlation.to_dict()
)

# =====================================
# ENVIRONMENTAL HEALTH SCORE
# =====================================

pm25_score = max(
    0,
    100 - (avg_pm25 * 2)
)

co2_score = max(
    0,
    100 - (avg_co2 / 100)
)

critical_ratio = (
    critical_regions /
    len(df)
) * 100

risk_score = max(
    0,
    100 - critical_ratio
)

environmental_health_score = round(

    (
        pm25_score +
        co2_score +
        risk_score
    ) / 3,

    2
)

# =====================================
# VEHICLE MONITORING
# =====================================

vehicle_monitoring = (

    df.groupby(
        [
            "wilayah",
            "provinsi"
        ]
    )

    .agg({

        "jumlah_kendaraan":"mean",

        "jumlah_industri":"mean"
    })

    .reset_index()

    .sort_values(
        by="jumlah_kendaraan",
        ascending=False
    )

    .head(10)
)

vehicle_monitoring[
    "activity_status"
] = vehicle_monitoring[
    "jumlah_kendaraan"
].apply(

    lambda x:
    "High"
    if x >= 10000000

    else "Medium"
    if x >= 5000000

    else "Low"
)

vehicle_data = (
    vehicle_monitoring
    .to_dict(
        orient="records"
    )
)

# =====================================================
# BUILD INSIGHT
# =====================================================

insight = {

    "environmental_health_score": environmental_health_score,

    "avg_pm25": avg_pm25,

    "avg_co2": avg_co2,

    "critical_regions": critical_regions,

    "warning_regions": warning_regions,

    "safe_regions": safe_regions,

    "urban_pm25": urban_pm25,

    "rural_pm25": rural_pm25,

    "urban_co2": urban_co2,

    "rural_co2": rural_co2,

    "top_risk_regions": top_risk_regions,

    "trend": trend_data,

    "correlation": correlation_data,

    "vehicle_monitoring": vehicle_data

}

# =====================================================
# SAVE JSON
# =====================================================

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        insight,
        f,
        indent=4,
        ensure_ascii=False
    )


# =====================================================
# PRINT
# =====================================================

print("\nRata-rata PM2.5 :", avg_pm25)
print("Rata-rata CO2   :", avg_co2)

print("\nStatus Udara:")
print("Critical :", critical_regions)
print("Warning  :", warning_regions)
print("Safe     :", safe_regions)

print("\nUrban PM25 :", urban_pm25)
print("Rural PM25 :", rural_pm25)

print("\nUrban CO2 :", urban_co2)
print("Rural CO2 :", rural_co2)

print("\nInsight berhasil disimpan:")
print(OUTPUT_FILE)