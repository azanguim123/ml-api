# ML API

[![CI](https://github.com/azanguim123/ml-api/actions/workflows/ci.yml/badge.svg)](https://github.com/azanguim123/ml-api/actions/workflows/ci.yml)

A REST API built with FastAPI that serves a **German sentiment analysis** model
([`oliverguhr/german-sentiment-bert`](https://huggingface.co/oliverguhr/german-sentiment-bert), BERT fine-tuned on German reviews and social media: `positive` / `negative` / `neutral`).

This is a hands-on learning project that walks through a full DevOps
deployment workflow, step by step:
**Docker → Kubernetes → Terraform → Cloud (AWS/Azure).**

## Status

🚧 Work in progress. German BERT model served from Docker, tested in CI (unit tests + container smoke test) - moving on to docker-compose with PostgreSQL.

## Tech stack

- **Python 3.12**
- **FastAPI** / **Uvicorn** / **Pydantic** — API, server, validation
- **Hugging Face Transformers** + **PyTorch (CPU)** — German BERT sentiment model
- **Docker** — model downloaded at build time, container runs offline as a non-root user
- **pytest** + **GitHub Actions** — unit tests with a fake model, then image build and live smoke test
- _Coming next:_ docker-compose, PostgreSQL, Kubernetes, Terraform, AWS/Azure

## Endpoints

|Method|Path            |Description                                                 |
|------|----------------|------------------------------------------------------------|
|GET   |`/health`       |Status, model name and whether the model is already loaded  |
|POST  |`/predict`      |Sentiment of one text                                       |
|POST  |`/predict/batch`|Sentiment of up to 32 texts in one model call               |
|GET   |`/docs`         |Auto-generated interactive API documentation                |

### Example

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Das Essen war wirklich hervorragend!"}'
```

```json
{ "label": "positive", "score": 0.9985 }
```

Real results from the batch endpoint:

| Text | Label | Score |
|---|---|---|
| Der Kundenservice war eine Katastrophe. | negative | 0.956 |
| Das Paket kam am Dienstag an. | neutral | 0.999 |
| Ich bin total begeistert von diesem Laptop! | positive | 0.993 |

> The model is trained on **German** text: other languages are mostly classified as `neutral`.
> The model is loaded on the first request (~30 s on CPU the first time it is downloaded); in Docker it is already in the image.

## Run locally

Requirements: Python 3.11+ and ~1 GB of disk space for PyTorch and the model. Docker (or [Colima](https://github.com/abiosoft/colima) on macOS) for the container.

```bash
# Clone the repo
git clone https://github.com/azanguim123/ml-api.git
cd ml-api

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies (CPU-only PyTorch first, much smaller)
pip install --extra-index-url https://download.pytorch.org/whl/cpu torch
pip install -r requirements.txt

# Run the API
python -m uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
Interactive docs: `http://127.0.0.1:8000/docs`.


## Run with Docker

```bash
docker build -t ml-api:v2 .   # downloads the model into the image
docker run -d -p 8000:8000 --name ml-api-container ml-api:v2
```

The API will be available at `http://127.0.0.1:8000`.

## Tests

The tests replace the model with a fake, so they run in about a second without downloading anything:

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Project structure

```
ml-api/
├── app/
│   ├── main.py          # FastAPI app and endpoints
│   └── model.py         # Lazy-loaded Hugging Face pipeline
├── tests/               # API tests (fake model)
├── download_model.py    # Pre-downloads the model (Docker build)
├── Dockerfile
├── requirements.txt     # Runtime dependencies
├── requirements-dev.txt # Test dependencies
└── .github/workflows/   # CI: tests, image build, container smoke test
```

## Roadmap

- [x] Step 1 — FastAPI app with `/health` and `/predict`
- [x] Step 2 — Sentiment model: scikit-learn prototype, then German BERT (Hugging Face)
- [x] Step 3 — Dockerize the API (model baked into the image, non-root user, CI smoke test)
- [ ] Step 4 — `docker-compose` with PostgreSQL
- [ ] Step 5 — Deploy on Kubernetes (kind/minikube + Helm)
- [ ] Step 6 — Infrastructure as Code with Terraform
- [ ] Step 7 — Deploy to AWS (or Azure) with CI/CD