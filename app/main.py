from typing import List

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.model import MODEL_NAME, SentimentModel, is_loaded

app = FastAPI(
    title="ML API",
    description="German sentiment analysis API serving a pretrained BERT model (Hugging Face).",
    version="0.2.0",
)

MAX_BATCH = 32


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, examples=["Das Essen war wirklich hervorragend!"])


class BatchRequest(BaseModel):
    texts: List[str] = Field(..., min_length=1, max_length=MAX_BATCH)


class PredictResponse(BaseModel):
    label: str = Field(..., description="positive, negative or neutral")
    score: float = Field(..., ge=0, le=1)


def get_model() -> SentimentModel:
    return SentimentModel()


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_NAME, "model_loaded": is_loaded()}


def _run(model: SentimentModel, texts: List[str]) -> List[dict]:
    if any(not t.strip() for t in texts):
        raise HTTPException(status_code=422, detail="Texts must not be empty.")
    try:
        return model.predict_batch(texts)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Model unavailable: {exc}") from exc


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest, model: SentimentModel = Depends(get_model)):
    return _run(model, [request.text])[0]


@app.post("/predict/batch", response_model=List[PredictResponse])
def predict_batch(request: BatchRequest, model: SentimentModel = Depends(get_model)):
    return _run(model, request.texts)
