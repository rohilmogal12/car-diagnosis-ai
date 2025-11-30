import json
from pathlib import Path
from typing import List, Dict

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "faults.json"

def load_faults() -> List[Dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
