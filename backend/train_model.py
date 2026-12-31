"""
Compare models with cross-validation, then test the winner once on held-out data.

    python train_model.py      writes model.joblib and metrics.json
"""

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import RepeatedKFold, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).resolve().parent
TARGET = "math score"
SCORES = ["reading score", "writing score"]
# race/ethnicity is in the dataset but is deliberately not used. See the README.
CATEGORIES = ["gender", "parental level of education", "lunch", "test preparation course"]
FEATURES = CATEGORIES + SCORES

MODELS = {
    "Mean baseline": DummyRegressor(),
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=42, n_jobs=-1),
}
SCORING = {"r2": "r2", "rmse": "neg_root_mean_squared_error", "mae": "neg_mean_absolute_error"}


def build_pipeline(model):
    # Preprocessing lives inside the pipeline, so it is fitted on training folds only.
    prepare = make_column_transformer(
        (OneHotEncoder(handle_unknown="error"), CATEGORIES),
        (StandardScaler(), SCORES),
    )
    return make_pipeline(prepare, model)


def train(data_path=HERE / "student_data.csv"):
    df = pd.read_csv(data_path)
    X_train, X_test, y_train, y_test = train_test_split(df[FEATURES], df[TARGET], test_size=0.2, random_state=42)

    folds = RepeatedKFold(n_splits=5, n_repeats=3, random_state=42)
    comparison = {}
    for name, model in MODELS.items():
        result = cross_validate(build_pipeline(model), X_train, y_train, cv=folds, scoring=SCORING)
        comparison[name] = {m: round(float(abs(result[f"test_{m}"].mean())), 3) for m in SCORING}

    best_name = min(comparison, key=lambda n: comparison[n]["rmse"])
    best = build_pipeline(MODELS[best_name]).fit(X_train, y_train)
    predicted = best.predict(X_test)
    metrics = {
        "best_model": best_name,
        "cross_validation": comparison,
        "test": {
            "r2": round(float(r2_score(y_test, predicted)), 3),
            "rmse": round(float(root_mean_squared_error(y_test, predicted)), 3),
            "mae": round(float(mean_absolute_error(y_test, predicted)), 3),
            "students": len(y_test),
        },
        "options": {c: sorted(df[c].unique().tolist()) for c in CATEGORIES},
    }
    return best, metrics


if __name__ == "__main__":
    model, report = train()
    joblib.dump(model, HERE / "model.joblib")
    (HERE / "metrics.json").write_text(json.dumps(report, indent=2))

    print(f"{'Cross-validation':<20}{'R2':>8}{'RMSE':>8}{'MAE':>8}")
    for name, m in report["cross_validation"].items():
        print(f"{name:<20}{m['r2']:>8.3f}{m['rmse']:>8.2f}{m['mae']:>8.2f}")
    t = report["test"]
    print(f"\n{report['best_model']} on {t['students']} held-out students: R2 {t['r2']}, RMSE {t['rmse']}, MAE {t['mae']}")
