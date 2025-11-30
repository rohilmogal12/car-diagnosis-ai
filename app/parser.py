import re
from typing import List
from spacy.lang.en import English

# Light-weight spaCy pipeline: only tokenizer/lemmatizer if installed
nlp = English()
nlp.add_pipe("sentencizer")

# Very conservative keyword extractor + phrase matching
BASE_KEYWORDS = [
    "noise","squeal","squeaking","grinding","smell","burning", "vibration","shake","leak",
    "overheat","stall","no start","clicking","dim lights","battery light","steam", "smoke",
    "pulling","wobble","shudder"
]

def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())

def extract_keywords(text: str) -> List[str]:
    text_n = normalize_text(text)
    found = []
    for kw in BASE_KEYWORDS:
        if kw in text_n:
            found.append(kw)
    # also extract noun phrases (fallback)
    doc = nlp(text)
    for sent in doc.sents:
        for token in sent.text.split():
            token = token.strip().lower()
            if len(token) > 2 and token not in found:
                # keep short list
                if token in text_n:
                    found.append(token)
    return list(dict.fromkeys(found))
