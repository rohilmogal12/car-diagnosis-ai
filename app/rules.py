from typing import List, Dict
from .db import load_faults

FAULTS = load_faults()

def match_faults(keywords: List[str]) -> List[Dict]:
    """
    Return list of matches with a simple scoring based on keyword overlap.
    """
    matches = []
    kset = set(keywords)
    for f in FAULTS:
        fk = set([kw.lower() for kw in f.get("symptom_keywords", [])])
        overlap = len(kset & fk)
        # score: overlap / number of fault keywords
        score = overlap / (len(fk) if len(fk) > 0 else 1)
        if overlap > 0:
            entry = f.copy()
            entry["match_score"] = round(score, 3)
            matches.append(entry)
    matches.sort(key=lambda x: x["match_score"], reverse=True)
    return matches

def aggregate_severity(matches: List[Dict]) -> str:
    sev_order = {"Low":1, "Moderate":2, "High":3}
    if not matches:
        return "Unknown"
    highest = max(matches, key=lambda x: sev_order.get(x.get("severity","Low"), 1))
    return highest.get("severity", "Unknown")

def aggregate_safety(matches: List[Dict]) -> str:
    if not matches:
        return "Unknown"
    # if any says "Not safe" then not safe
    for m in matches:
        if m.get("safe_to_drive","").lower().startswith("not"):
            return "Not safe"
    return "Safe"
