# Car Fault Diagnosis Assistant

Hybrid LLM + Rule-based diagnostic assistant for car faults. Accepts free-text symptom descriptions and returns probable issues, severity, safety guidance and recommended actions.

## Features

- Symptom keyword extraction
- Curated faults knowledge base (JSON)
- Rule-based matching and safety aggregation
- LLM-powered human-readable explanations (Mistral-7B quantized, runs locally)
- Streamlit demo UI
- Dockerized for easy deployment

## Quick start

### Option 1: Docker (Recommended)

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd car-diagnosis-ai
   ```

2. Install and set up Ollama on your host machine:
   
   Download and install Ollama from: https://ollama.ai
   
   Pull the Mistral-7B model:
   ```bash
   ollama pull mistral:7b
   ```
   
   Make sure Ollama is running (it should start automatically after installation).

3. (Optional) Set up environment variables:
   Copy `.env.example` to `.env` and modify if needed:
   ```bash
   cp .env.example .env
   ```

4. Start the services with Docker Compose:
   ```bash
   docker-compose up -d
   ```

5. Access the services:
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Streamlit UI: http://localhost:8501

To stop the services:
```bash
docker-compose down
```

### Option 2: Local Development

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd car-diagnosis-ai
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install and set up Ollama:
   
   Download and install Ollama from: https://ollama.ai
   
   Pull the Mistral-7B model:
   ```bash
   ollama pull mistral:7b
   ```
   
   Or use a different quantized version:
   ```bash
   ollama pull mistral:7b-instruct  # If available
   ```
   
   Make sure Ollama is running (it should start automatically after installation).

4. Set up environment variables:
   Copy `.env.example` to `.env` and modify if needed:
   ```bash
   cp .env.example .env
   ```

5. Run the API server:
   ```bash
   uvicorn app.main:app --reload
   ```

6. (Optional) Run the Streamlit UI:
   ```bash
   streamlit run ui/streamlit_app.py
   ```