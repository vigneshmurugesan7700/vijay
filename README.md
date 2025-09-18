# ClauseWise

ClauseWise is a Python-based legal document analysis app with:
- Clause Simplification (HuggingFace, IBM Granite fallback)
- NER (spaCy)
- Clause Extraction
- Document Type Classification
- Multi-format parsing (PDF/DOCX/TXT)
- Streamlit UI

## Quickstart

1) Create a virtual environment and install requirements:
```bash
python -m venv .venv
.\.venv\Scripts\activate  # Windows
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

2) Run the app:
```bash
streamlit run streamlit_app.py
```

## Notes
- IBM Granite model via HuggingFace: `ibm-granite/granite-vision-3.2-2b` attempted; falls back to smaller text2text models if unavailable.
- PDFs parsed with PyMuPDF (preferred) or pdfplumber.
- Classifier supports zero-shot fallback if no trained model provided.
