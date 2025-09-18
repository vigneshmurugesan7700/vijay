import re
from typing import List


BULLET_PATTERN = re.compile(r"^\s*(?:\d+\.|\d+\)|[ivxlcdm]+\.|[a-zA-Z]\.|\-|\u2022|\*)\s+", re.IGNORECASE)


def split_into_clauses(text: str) -> List[str]:
    if not text:
        return []
    lines = [ln.rstrip() for ln in text.splitlines()]
    clauses: List[str] = []
    buffer: List[str] = []

    def flush():
        if buffer:
            joined = " ".join(part.strip() for part in buffer if part.strip())
            if joined:
                clauses.append(joined)
            buffer.clear()

    for ln in lines:
        if BULLET_PATTERN.match(ln):
            flush()
            buffer.append(ln)
        else:
            # Sentence-ish break on semicolons/periods for long lines
            buffer.append(ln)
    flush()

    # Further split long clauses by sentence boundaries heuristics
    result: List[str] = []
    for cl in clauses:
        parts = re.split(r"(?<=[.;:])\s+(?=[A-Z(])", cl)
        for p in parts:
            pp = p.strip()
            if pp:
                result.append(pp)
    return result
