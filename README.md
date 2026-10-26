# Vehicle Diagnosis using local LLM

**Vehicle Diagnosis using local LLM** is a hybrid **LLM + rule-based** diagnostic assistant for car faults. It accepts free-text symptom descriptions and returns probable issues, severity ratings, safety guidance, repair estimates and recommended actions.

Instead of relying on a cloud LLM, the rule-based engine does the heavy lifting of matching symptoms against a curated fault knowledge base, while a **locally-run** LLM (Mistral-7B via Ollama) generates human-readable explanations — so your data never leaves your machine.

---

## Features

- **Hybrid architecture** — rule-based matching (fast, deterministic) + local LLM (natural-language explanations)
- **Symptom keyword extraction** — light-weight spaCy tokenizer with a curated symptom vocabulary
- **Curated faults knowledge base** — JSON-backed fault database (5 fault categories out of the box)
- **Safety-first aggregation** — severity and "safe to drive" rolled up across all matched issues
- **Repair estimates** — per-fault estimated repair cost ranges (EUR)
- **Local LLM (Mistral-7B)** — runs via [Ollama](https://ollama.ai), fully offline after model download
- **Streamlit demo UI** — polished, responsive diagnostic front-end
- **Dockerized** — multi-stage build, non-root container, health checks, Compose orchestration
- **REST API** — FastAPI with automatic OpenAPI docs

---

## How it works

```
 User text
    │
    ▼
┌─────────────────────┐     ┌──────────────────────┐
│  app/parser.py      │     │  data/faults.json     │
│  keyword extraction │     │  (symptom_keywords,   │
└──────────┬──────────┘     │   severity, safety,   │
           │  keywords      │   repair estimate…)   │
           ▼                └──────────┬───────────┘
┌─────────────────────┐               │
│  app/rules.py       │◄──────────────┘
│  match + aggregate  │
└──────────┬──────────┘
           │  matched issues
           ▼
┌─────────────────────┐     ┌──────────────────────┐
│  app/llm_engine.py  │────►│  Ollama (Mistral-7B)  │
│  explanation prompt │     │  runs locally         │
└──────────┬──────────┘     └──────────────────────┘
           │
           ▼
    DiagnosisResponse (JSON)
```

1. **Parse** — `extract_keywords()` normalizes the input and matches against a symptom vocabulary, falling back to token-level extraction.
2. **Match** — `match_faults()` scores each fault in `data/faults.json` by keyword overlap and returns ranked matches.
3. **Aggregate** — `aggregate_severity()` / `aggregate_safety()` roll the matched issues up into overall values.
4. **Explain** — `call_llm()` sends the matches to a locally-running Mistral-7B model for a plain-language explanation and mechanic questions. If Ollama is offline, the rule-based results still come through and the API reports a degraded state.

---

## Tech stack

| Layer     | Technology |
|-----------|------------|
| API       | FastAPI, Pydantic v2 |
| NLP       | spaCy (`lang.en`) tokenizer/sentencizer |
| LLM       | Ollama + Mistral-7B (quantized, local) |
| UI        | Streamlit |
| Data      | JSON knowledge base |
| Tests     | pytest |
| Packaging | Docker, Docker Compose |

---

## Quick start

### Option 1: Docker (Recommended)

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd car-diagnosis-ai
   ```

2. **Install and set up Ollama** on your host machine:
   - Download and install from <https://ollama.ai>
   - Pull the Mistral-7B model:
     ```bash
     ollama pull mistral:7b
     ```
   - Make sure Ollama is running (it starts automatically after install).

3. **(Optional) Configure environment:**
   ```bash
   cp .env.example .env
   ```

4. **Start the services:**
   ```bash
   docker-compose up -d
   ```

5. **Access:**
   - API: <http://localhost:8000>
   - API Docs (Swagger UI): <http://localhost:8000/docs>
   - Streamlit UI: <http://localhost:8501>

To stop the services:
```bash
docker-compose down
```

> **Note on Ollama networking:** the API container reaches Ollama via `host.docker.internal`, so a host-installed Ollama works out of the box on Windows/macOS. On Linux you may need host network mode or to point `OLLAMA_BASE_URL` at the correct address.

### Option 2: Local Development

1. **Clone and install dependencies:**
   ```bash
   git clone <repo-url>
   cd car-diagnosis-ai
   pip install -r requirements.txt
   ```

2. **Install and set up Ollama** (as in Option 1), then:
   ```bash
   ollama pull mistral:7b
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   ```

4. **Run the API server:**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **(Optional) Run the Streamlit UI:**
   ```bash
   streamlit run ui/streamlit_app.py
   ```

---

## API reference

### `POST /diagnose`

Submit a symptom description and receive a full diagnostic report.

**Request body** (`DiagnosisRequest`):

```json
{
  "text": "loud grinding sound when braking, car pulls left",
  "car_make": "Toyota",
  "car_model": "Corolla",
  "year": 2018,
  "prefer_metric": true
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | | Free-text symptom description |
| `car_make` | string | | Vehicle make |
| `car_model` | string | | Vehicle model |
| `year` | int | | Model year |
| `prefer_metric` | bool | | Reserved for metric/imperial preference (default `true`) |

**Response** (`DiagnosisResponse`):

```json
{
  "input_text": "loud grinding sound when braking, car pulls left",
  "extracted_symptoms": ["grinding", "sound", "braking"],
  "matched_issues": [
    {
      "id": "brake_wear",
      "title": "Brake pad wear / rotor damage",
      "confidence": 0.5,
      "severity": "High",
      "safe_to_drive": "Not safe",
      "recommended_actions": ["..."],
      "estimated_repair_eur": "80-400",
      "notes": "Grinding metal noises often indicate pad material worn through..."
    }
  ],
  "overall_severity": "High",
  "overall_safety": "Not safe",
  "llm_explanation": "..."
}
```

### `GET /health`

Health check that also verifies Ollama connectivity.

```json
{
  "status": "ok",
  "ollama_ready": true,
  "ollama_model": "mistral:7b",
  "message": "Ollama is ready"
}
```

Returns `"status": "degraded"` when the API is up but the LLM is unavailable (rule-based matching still works).

### `GET /`

Simple liveness endpoint.

---

## Configuration

Configuration is via environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `mistral:7b` | Model name to use for explanations |
| `API_HOST` | `http://localhost:8000` | API URL used by the Streamlit UI |

---

## Fault knowledge base

Faults are defined in [`data/faults.json`](data/faults.json). Each entry contains:

```json
{
  "id": "brake_wear",
  "title": "Brake pad wear / rotor damage",
  "symptom_keywords": ["squeal", "squeaking", "grinding", "..."],
  "possible_causes": ["Worn brake pads", "Damaged brake rotor", "..."],
  "severity": "High",
  "safe_to_drive": "Not safe",
  "repair_estimate_eur": "80-400",
  "notes": "..."
}
```

Shipped faults:

| ID | Title | Severity | Safe to drive |
|----|-------|----------|---------------|
| `brake_wear` | Brake pad wear / rotor damage | High | Not safe |
| `overheating` | Engine overheating / coolant loss | High | Not safe |
| `battery_low` | Weak battery / charging system | Moderate | Depends — may stall |
| `vibration_wheel` | Wheel imbalance / suspension | Moderate | Usually safe at low speeds |
| `smell_burning_oil` | Oil leak / burning oil | High | Not safe if smoke present |

To add a new fault, append an entry to `data/faults.json` — no code changes required.

---

## Project structure

```
car-diagnosis-ai/
├── app/
│   ├── main.py          # FastAPI app + endpoints
│   ├── parser.py        # Symptom keyword extraction (spaCy)
│   ├── rules.py         # Fault matching + severity/safety aggregation
│   ├── llm_engine.py    # Ollama integration + prompt template
│   ├── schemas.py       # Pydantic request/response models
│   ├── db.py            # Fault knowledge base loader
│   └── apitest.py       # Ollama connectivity check utility
├── data/
│   └── faults.json      # Curated fault knowledge base
├── ui/
│   └── streamlit_app.py # Streamlit demo UI
├── tests/
│   ├── test_parser.py   # Parser unit tests
│   └── test_rules       # Rule engine tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## Testing

Run the test suite with:

```bash
pytest
```

---

## Utilities

**Check Ollama connectivity** (useful before starting the API):

```bash
python app/apitest.py
```

---

## Disclaimer

Vehicle Diagnosis using local LLM is for **guidance only** and is not a substitute for professional inspection. Always consult a qualified mechanic for serious or safety-critical issues.
