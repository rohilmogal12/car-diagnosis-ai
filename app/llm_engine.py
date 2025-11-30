import os
import requests
from typing import List, Dict
from dotenv import load_dotenv
load_dotenv()

# Ollama configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral:7b")

# Cache for connection status to avoid checking on every request
_ollama_connection_checked = False
_ollama_available = False

def check_ollama_connection(force_check=False):
    """Check if Ollama is running and accessible. Caches result to avoid repeated checks."""
    global _ollama_connection_checked, _ollama_available
    
    if _ollama_connection_checked and not force_check:
        return _ollama_available
    
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            if OLLAMA_MODEL in model_names:
                if not _ollama_connection_checked:
                    print(f"Ollama is running and model '{OLLAMA_MODEL}' is available")
                _ollama_available = True
                _ollama_connection_checked = True
                return True
            else:
                if not _ollama_connection_checked:
                    print(f"Warning: Model '{OLLAMA_MODEL}' not found in Ollama. Available models: {model_names}")
                    print(f"Please pull the model with: ollama pull {OLLAMA_MODEL}")
                _ollama_available = False
                _ollama_connection_checked = True
                return False
        _ollama_available = False
        _ollama_connection_checked = True
        return False
    except requests.exceptions.RequestException as e:
        if not _ollama_connection_checked:
            print(f"Warning: Cannot connect to Ollama at {OLLAMA_BASE_URL}")
            print(f"Make sure Ollama is running. Error: {str(e)}")
        _ollama_available = False
        _ollama_connection_checked = True
        return False

PROMPT_TEMPLATE = """
You are an experienced automotive diagnostic assistant. 
Inputs:
- user_text: {user_text}
- matched_issues: {matched_issues}

Task:
1) Using matched_issues, produce a clear explanation for a car owner describing:
   - what the likely issues are (list),
   - the reasons those issues match the described symptoms,
   - severity and safety guidance in plain language,
   - recommended immediate actions (list max 5 short steps),
   - example check questions to ask a mechanic (2-3).

2) Output the result as JSON with fields:
llm_explanation (string),
recommended_actions (list of strings),
mechanic_questions (list of strings)

Important: do not hallucinate new facts about parts or part prices. Use only the 'matched_issues' content for specifics; if matched_issues is empty, give general safety advice and suggest seeking a mechanic.
"""

def call_llm(user_text: str, matched_issues: List[Dict]) -> Dict:
    global _ollama_connection_checked
    prompt = PROMPT_TEMPLATE.format(user_text=user_text, matched_issues=matched_issues)
    
    # Check Ollama connection
    if not check_ollama_connection():
        return {
            "llm_explanation": "LLM not configured. Matched issues provided from DB; please ensure Ollama is running and the model is pulled. Set OLLAMA_MODEL in .env if using a different model name.",
            "recommended_actions": [],
            "mechanic_questions": []
        }
    
    try:
        # Call Ollama API
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": [
                    {"role": "system", "content": "You are an experienced automotive diagnostic assistant."},
                    {"role": "user", "content": prompt}
                ],
                "options": {
                    "temperature": 0.2,
                    "num_predict": 500
                },
                "stream": False
            },
            timeout=120  # Ollama can take a while for first response
        )
        
        if response.status_code != 200:
            return {
                "llm_explanation": f"Error calling Ollama API: {response.status_code} - {response.text}",
                "recommended_actions": [],
                "mechanic_questions": []
            }
        
        result = response.json()
        text = result.get("message", {}).get("content", "").strip()
        
    except requests.exceptions.Timeout:
        # Reset connection cache on timeout to force re-check next time
        _ollama_connection_checked = False
        return {
            "llm_explanation": "Error: Ollama request timed out. The model may be taking too long to respond.",
            "recommended_actions": [],
            "mechanic_questions": []
        }
    except Exception as e:
        # Reset connection cache on error to force re-check next time
        _ollama_connection_checked = False
        return {
            "llm_explanation": f"Error calling Ollama: {str(e)}. Please check your Ollama configuration.",
            "recommended_actions": [],
            "mechanic_questions": []
        }
    # Try to parse JSON in response; tolerant
    import json, re
    json_text = None
    try:
        # find first { ... } block
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            json_text = m.group(0)
            data = json.loads(json_text)
            return data
    except Exception:
        pass
    # fallback plain text
    return {
        "llm_explanation": text,
        "recommended_actions": [],
        "mechanic_questions": []
    }
