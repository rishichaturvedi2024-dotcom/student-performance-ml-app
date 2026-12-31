"""Prediction API. Train first with: python train_model.py"""

import json
import os

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

from train_model import CATEGORIES, FEATURES, HERE, SCORES


def find_errors(data, options) -> dict[str, str]:
    """Return a message per invalid field, or an empty dict."""
    if not isinstance(data, dict):
        return {"body": "Send a JSON object"}
    errors = {}
    for name in CATEGORIES:
        if data.get(name) not in options[name]:
            errors[name] = "Choose one of: " + ", ".join(options[name])
    for name in SCORES:
        value = data.get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
            errors[name] = "Enter a number from 0 to 100"
    return errors


def create_app(model=None, metrics=None):
    if model is None:
        if not (HERE / "model.joblib").exists():
            raise SystemExit("No trained model found. Run: python train_model.py")
        model = joblib.load(HERE / "model.joblib")
        metrics = json.loads((HERE / "metrics.json").read_text())

    app = Flask(__name__)
    CORS(app, origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","))

    @app.get("/")
    def home():
        return jsonify(status="ok")

    @app.get("/metrics")
    def get_metrics():
        return jsonify(metrics)

    @app.post("/predict")
    def predict():
        data = request.get_json(silent=True)
        if errors := find_errors(data, metrics["options"]):
            return jsonify(errors=errors), 400
        score = float(model.predict(pd.DataFrame([data])[FEATURES])[0])
        # A linear model can run past the ends of the scale.
        return jsonify(
            predicted_math_score=round(min(max(score, 0), 100), 1),
            typical_error=metrics["test"]["mae"],
        )

    return app


if __name__ == "__main__":
    create_app().run(port=int(os.getenv("PORT", "5000")))
