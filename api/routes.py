import json
import joblib
import pandas as pd

from pathlib import Path
from flask import Blueprint
from flask import jsonify
from flask import request
from flask import render_template
from ai.gemini_service import ask_gemini

main = Blueprint(
    "main",
    __name__
)

# =====================================================
# PATH
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INSIGHT_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "environmental_insight.json"
)

GEMINI_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "gemini_insight.txt"
)

DATASET_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "cleaned_emisi.csv"
)

MODEL_FILE = (
    BASE_DIR /
    "models" /
    "emisi_model.pkl"
)

model = joblib.load(MODEL_FILE)

# =====================================================
# HOME PAGE
# =====================================================

@main.route("/")
def home():
    return render_template("index.html")

# =====================================================
# ENVIRONMENT DATA
# =====================================================

@main.route("/api/environment")
def environment():

    with open(
        INSIGHT_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    return jsonify(data)

# =====================================================
# GEMINI INSIGHT
# =====================================================

@main.route("/api/insight")
def insight():

    with open(
        GEMINI_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        content = f.read()

    return jsonify({
        "insight": content
    })

# =====================================================
# DATASET
# =====================================================

@main.route("/api/dataset")
def dataset():

    df = pd.read_csv(DATASET_FILE)

    return jsonify(
        df.to_dict(
            orient="records"
        )
    )

# =====================================================
# Predik
# =====================================================

@main.route(
    "/api/predict",
    methods=["POST"]
)
def predict():

    try:

        data = request.json

        features = [[

            float(
                data["jumlah_kendaraan"]
            ),

            float(
                data["jumlah_industri"]
            ),

            float(
                data["suhu"]
            ),

            float(
                data["kelembaban"]
            ),

            float(
                data["pm25"]
            ),

            float(
                data["co2"]
            )
        ]]

        prediction = model.predict(
            features
        )[0]

        return jsonify({

            "prediction":
            prediction

        })

    except Exception as e:

        return jsonify({

            "error":
            str(e)

        }), 400

@main.route("/api/provinces")
def provinces():

    df = pd.read_csv(DATASET_FILE)

    province_data = (
        df.groupby("provinsi")
        .agg({
            "pm25": "mean",
            "co2": "mean",
            "aeis_score": "mean"
        })
        .reset_index()
    )

    province_data["pm25"] = (
        province_data["pm25"]
        .round(2)
    )

    province_data["co2"] = (
        province_data["co2"]
        .round(2)
    )

    province_data["aeis_score"] = (
        province_data["aeis_score"]
        .round(2)
    )

    def get_status(score):

        if score >= 80:
            return "Safe"

        if score >= 60:
            return "Warning"

        return "Critical"

    province_data["status"] = (
        province_data["aeis_score"]
        .apply(get_status)
    )

    return jsonify(
        province_data.to_dict(
            orient="records"
        )
    )

@main.route(
    "/api/chat",
    methods=["POST"]
)
def chat_ai():

    data = request.json

    question = data.get(
        "question"
    )

    response = ask_gemini(
        question
    )

    return jsonify({

        "response":
        response

    })