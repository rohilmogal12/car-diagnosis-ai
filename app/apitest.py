
from dotenv import load_dotenv
import os
import requests
load_dotenv()

ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
ollama_model = os.getenv('OLLAMA_MODEL', 'mistral:7b')

print(f"OLLAMA_BASE_URL: {ollama_url}")
print(f"OLLAMA_MODEL: {ollama_model}")

try:
    response = requests.get(f"{ollama_url}/api/tags", timeout=5)
    if response.status_code == 200:
        models = response.json().get("models", [])
        model_names = [m.get("name", "") for m in models]
        print(f"Ollama is running. Available models: {model_names}")
        if ollama_model in model_names:
            print(f"✓ Model '{ollama_model}' is available")
        else:
            print(f"✗ Model '{ollama_model}' not found. Pull it with: ollama pull {ollama_model}")
    else:
        print(f"Ollama returned status code: {response.status_code}")
except Exception as e:
    print(f"✗ Cannot connect to Ollama: {e}")