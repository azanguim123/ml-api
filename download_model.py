"""Download the model into the Hugging Face cache (run at Docker build time).

The container can then start without network access (HF_HUB_OFFLINE=1).
"""
from app.model import MODEL_NAME, predict_sentiment

if __name__ == "__main__":
    print(f"Downloading {MODEL_NAME} ...")
    print("Smoke test:", predict_sentiment("Das ist ein großartiger Tag!"))
