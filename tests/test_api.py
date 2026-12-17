"""API tests with a fake model: no transformers / torch download needed."""
import pytest
from fastapi.testclient import TestClient

from app.main import MAX_BATCH, app, get_model


class FakeModel:
    def __init__(self):
        self.calls = []

    def predict_batch(self, texts):
        self.calls.append(texts)
        return [{"label": "negative" if "schlecht" in t else "positive", "score": 0.9} for t in texts]


class BrokenModel:
    def predict_batch(self, texts):
        raise OSError("model files not found")


@pytest.fixture
def fake():
    model = FakeModel()
    app.dependency_overrides[get_model] = lambda: model
    yield model
    app.dependency_overrides.clear()


client = TestClient(app)


def test_health_does_not_load_model():
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["model"] == "oliverguhr/german-sentiment-bert"
    assert body["model_loaded"] is False


def test_predict(fake):
    response = client.post("/predict", json={"text": "Der Service war schlecht."})
    assert response.status_code == 200
    assert response.json() == {"label": "negative", "score": 0.9}
    assert fake.calls == [["Der Service war schlecht."]]


def test_predict_batch_keeps_order(fake):
    response = client.post("/predict/batch", json={"texts": ["super", "schlecht", "toll"]})
    assert [r["label"] for r in response.json()] == ["positive", "negative", "positive"]
    assert len(fake.calls) == 1  # one model call for the whole batch


@pytest.mark.parametrize("payload", [{"text": ""}, {"text": "   "}, {}])
def test_predict_rejects_empty_text(fake, payload):
    assert client.post("/predict", json=payload).status_code == 422


def test_batch_size_is_limited(fake):
    response = client.post("/predict/batch", json={"texts": ["gut"] * (MAX_BATCH + 1)})
    assert response.status_code == 422


def test_model_failure_returns_503():
    app.dependency_overrides[get_model] = BrokenModel
    try:
        response = client.post("/predict", json={"text": "Hallo"})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 503
    assert "model files not found" in response.json()["detail"]
