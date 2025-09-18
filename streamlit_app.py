import streamlit as st
from clausewise.parsers import extract_text
from clausewise.simplifier import simplify_clause
from clausewise.ner import extract_entities
from clausewise.clause_extractor import split_into_clauses
from clausewise.classifier import classify

st.set_page_config(page_title="ClauseWise", layout="wide")

if "uploaded_text" not in st.session_state:
    st.session_state.uploaded_text = ""
if "clauses" not in st.session_state:
    st.session_state.clauses = []

st.title("ClauseWise: Legal Document Analysis")

with st.sidebar:
    st.header("Upload Document")
    uploaded = st.file_uploader("Upload .pdf, .docx, or .txt", type=["pdf", "docx", "txt"])
    if uploaded is not None:
        import tempfile, os
        suffix = "." + uploaded.name.split(".")[-1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getbuffer())
            tmp_path = tmp.name
        try:
            text = extract_text(tmp_path)
            st.session_state.uploaded_text = text
            st.session_state.clauses = split_into_clauses(text)
            st.success("Document loaded and parsed.")
        except Exception as e:
            st.error(f"Failed to parse document: {e}")
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass

    st.markdown("---")
    st.download_button("Download extracted text", data=st.session_state.uploaded_text, file_name="extracted.txt")

# Tabs
upload_tab, simplify_tab, ner_tab, breakdown_tab, classify_tab = st.tabs([
    "Upload Document",
    "Clause Simplifier",
    "Entity Extractor",
    "Clause Breakdown",
    "Document Classifier",
])

with upload_tab:
    st.subheader("Document Text")
    st.text_area("Extracted Text", value=st.session_state.uploaded_text, height=400)

with simplify_tab:
    st.subheader("Simplify a Clause")
    clause = st.text_area("Enter a legal clause", value=(st.session_state.clauses[0] if st.session_state.clauses else ""), height=200)
    if st.button("Simplify"):
        with st.spinner("Simplifying..."):
            simplified = simplify_clause(clause)
        st.markdown("**Simplified:**")
        st.write(simplified)

with ner_tab:
    st.subheader("Extract Entities")
    scope = st.radio("Analyze", ["Full Document", "Single Clause"], horizontal=True)
    text = st.session_state.uploaded_text if scope == "Full Document" else (st.session_state.clauses[0] if st.session_state.clauses else "")
    if st.button("Run NER"):
        with st.spinner("Extracting entities..."):
            ents = extract_entities(text)
        st.json(ents)

with breakdown_tab:
    st.subheader("Clauses")
    if not st.session_state.clauses:
        st.info("No clauses detected yet. Upload a document first.")
    else:
        for i, cl in enumerate(st.session_state.clauses[:200]):
            with st.expander(f"Clause {i+1}"):
                st.write(cl)
                if st.button(f"Simplify Clause {i+1}"):
                    with st.spinner("Simplifying..."):
                        simplified = simplify_clause(cl)
                    st.write(simplified)

with classify_tab:
    st.subheader("Document Type Classification")
    candidates = st.text_input("Candidate labels (comma-separated)", value="NDA, Lease, Employment Contract, Service Agreement")
    labels = [c.strip() for c in candidates.split(",") if c.strip()]
    if st.button("Classify"):
        with st.spinner("Classifying..."):
            label = classify(st.session_state.uploaded_text, labels)
        st.success(f"Predicted: {label}")
