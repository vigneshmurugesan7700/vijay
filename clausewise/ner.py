from typing import List, Dict, Any

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

LEGAL_KEYWORDS = {
    "obligation": ["shall", "must", "required", "obligated", "agree to", "undertakes"],
    "legal_term": ["indemnify", "warranty", "governing law", "force majeure", "confidentiality", "non-disclosure", "termination", "jurisdiction"],
}


def _contains_any(text: str, keywords: List[str]) -> bool:
    low = text.lower()
    return any(kw in low for kw in keywords)


def extract_entities(text: str) -> Dict[str, Any]:
    """Extract entities using spaCy with simple legal heuristics.
    Returns a dict with keys: parties, dates, money, obligations, legal_terms, raw_ents.
    """
    if not text:
        return {"parties": [], "dates": [], "money": [], "obligations": [], "legal_terms": [], "raw_ents": []}

    parties: List[str] = []
    dates: List[str] = []
    money: List[str] = []
    raw_ents: List[Dict[str, str]] = []

    if nlp is not None:
        doc = nlp(text)
        for ent in doc.ents:
            label = ent.label_
            if label in {"ORG", "PERSON"}:
                parties.append(ent.text)
            elif label in {"DATE"}:
                dates.append(ent.text)
            elif label in {"MONEY"}:
                money.append(ent.text)
            raw_ents.append({"text": ent.text, "label": label})
    else:
        # minimal regex-like fallbacks
        import re
        money += re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?", text)
        dates += re.findall(r"\b(?:\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2}|January|February|March|April|May|June|July|August|September|October|November|December)\b[\w\s,\-]*", text)

    # Heuristic obligations and legal terms
    obligations: List[str] = []
    legal_terms: List[str] = []
    for line in text.splitlines():
        if _contains_any(line, LEGAL_KEYWORDS["obligation"]):
            obligations.append(line.strip())
        if _contains_any(line, LEGAL_KEYWORDS["legal_term"]):
            legal_terms.append(line.strip())

    return {
        "parties": sorted(set(parties)),
        "dates": sorted(set(dates)),
        "money": sorted(set(money)),
        "obligations": obligations,
        "legal_terms": legal_terms,
        "raw_ents": raw_ents,
    }
