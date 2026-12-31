import pytest

from app import create_app
from train_model import FEATURES, train

STUDENT = {
    "gender": "female",
    "parental level of education": "bachelor's degree",
    "lunch": "standard",
    "test preparation course": "none",
    "reading score": 72,
    "writing score": 74,
}


@pytest.fixture(scope="module")
def trained():
    return train()


@pytest.fixture
def client(trained):
    return create_app(*trained).test_client()


def test_best_model_clearly_beats_the_mean(trained):
    _, metrics = trained
    baseline = metrics["cross_validation"]["Mean baseline"]
    assert metrics["test"]["rmse"] < baseline["rmse"] / 2


def test_race_is_not_a_feature():
    assert "race/ethnicity" not in FEATURES


def test_prediction(client):
    body = client.post("/predict", json=STUDENT).get_json()
    assert 50 < body["predicted_math_score"] < 90
    assert 0 < body["typical_error"] < 10


@pytest.mark.parametrize("score", [0, 100])
def test_prediction_stays_on_the_scale(client, score):
    body = client.post("/predict", json={**STUDENT, "reading score": score, "writing score": score}).get_json()
    assert 0 <= body["predicted_math_score"] <= 100


@pytest.mark.parametrize(
    "field, value",
    [("reading score", 101), ("writing score", "abc"), ("reading score", None), ("lunch", "pizza"), ("gender", "")],
)
def test_invalid_fields_are_named(client, field, value):
    response = client.post("/predict", json={**STUDENT, field: value})
    assert response.status_code == 400
    assert list(response.get_json()["errors"]) == [field]


def test_malformed_body(client):
    assert client.post("/predict", data="nope").status_code == 400
