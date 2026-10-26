# Vehicle Diagnosis using local LLM — Car Fault Diagnosis Assistant

A hybrid LLM + rule-based diagnostic assistant that turns free-text symptom descriptions into ranked fault diagnoses with severity, safety guidance, and repair estimates.

- Built a full-stack FastAPI + Streamlit application using a hybrid architecture — deterministic rule-based symptom matching over a curated JSON knowledge base, augmented by a locally-hosted LLM (Mistral-7B via Ollama) for natural-language explanations.
- Engineered the diagnosis pipeline end-to-end: spaCy-based keyword extraction, scored fault matching, and severity/safety aggregation, exposing a documented REST API (`/diagnose`, `/health`) with automatic OpenAPI specs.
- Prioritized safety and privacy by running the LLM fully offline on-device (no cloud calls), with graceful degradation so rule-based results still surface when the model is unavailable.
- Containerized the entire stack with a multi-stage Dockerfile and Docker Compose, including non-root execution and health checks, for one-command local deployment.
