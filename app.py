import json
from pathlib import Path

import streamlit as st
from pypdf import PdfReader


# ----------------------------- Page setup -----------------------------
st.set_page_config(
    page_title="Pagewise | PDF Workspace",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f5f7fb; }
    [data-testid="stSidebar"] { background: #111827; }
    [data-testid="stSidebar"] * { color: #eef2ff !important; }
    .hero {
        padding: 1.55rem 1.8rem; border-radius: 22px;
        background: linear-gradient(115deg, #172554 0%, #1e3a8a 58%, #2563eb 100%);
        color: white; margin-bottom: 1.25rem;
    }
    .hero h1 { font-family: 'Manrope', sans-serif; font-size: 2rem; margin: 0 0 .35rem 0; color: white; }
    .hero p { margin: 0; color: #dbeafe; font-size: .98rem; }
    .eyebrow { text-transform: uppercase; letter-spacing: .13em; font-size: .72rem; font-weight: 700; color: #93c5fd; }
    .section-label { font-family: 'Manrope', sans-serif; font-weight: 800; color: #172554; font-size: 1.15rem; }
    .hint { color: #64748b; font-size: .88rem; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e5eaf3; padding: 13px 16px;
        border-radius: 15px; box-shadow: 0 3px 12px rgba(15,23,42,.035);
    }
    div[data-testid="stMetricLabel"] { color: #64748b; }
    div[data-testid="stMetricValue"] { color: #172554; font-family: 'Manrope', sans-serif; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { background: white; border-radius: 10px 10px 0 0; padding: 10px 16px; }
    .upload-note {
        border: 1px dashed #93a4bd; background: #ffffff; padding: 1rem 1.2rem;
        border-radius: 14px; color: #475569;
    }
    .chunk-tag { color: #1d4ed8; font-weight: 700; font-size: .8rem; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------- PDF utilities -----------------------------
def read_pdf(pdf_file):
    """Return page-level text and metadata for a PDF."""
    reader = PdfReader(pdf_file)
    page_items = []

    for index, page in enumerate(reader.pages, start=1):
        content = (page.extract_text() or "").strip()
        page_items.append(
            {
                "page_number": index,
                "text": content,
                "characters": len(content),
                "words": len(content.split()),
            }
        )

    return page_items, len(reader.pages)


def make_chunks(source_text, size, overlap_words):
    """Create word-window chunks while retaining the requested overlap."""
    if size < 1:
        raise ValueError("Chunk size must be at least 1.")
    if overlap_words < 0 or overlap_words >= size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    tokens = source_text.split()
    output = []
    cursor = 0

    while cursor < len(tokens):
        boundary = min(cursor + size, len(tokens))
        output.append(" ".join(tokens[cursor:boundary]))
        if boundary == len(tokens):
            break
        cursor = boundary - overlap_words

    return output


def package_chunks(chunks, filename):
    """Attach a stable sequence number and source filename to each chunk."""
    return [
        {
            "chunk_id": f"chunk_{number:03d}",
            "source_file": filename,
            "word_count": len(value.split()),
            "content": value,
        }
        for number, value in enumerate(chunks, start=1)
    ]


def format_page_summary(page_items):
    return [
        {
            "Page": item["page_number"],
            "Words": item["words"],
            "Characters": item["characters"],
            "Status": "Text found" if item["text"] else "No selectable text",
        }
        for item in page_items
    ]


# ----------------------------- Sidebar -----------------------------
with st.sidebar:
    st.markdown("## 📚 Pagewise")
    st.caption("PDF text workspace")
    st.divider()
    st.markdown("### Chunk configuration")
    chunk_size = st.slider("Words per chunk", 50, 1200, 250, step=25)
    overlap = st.slider("Shared words", 0, min(200, chunk_size - 1), min(40, chunk_size - 1), step=5)
    st.caption("Shared words carry context from one chunk into the next.")
    st.divider()
    st.markdown("### Workflow")
    st.markdown("1. Add a PDF\n2. Review extracted text\n3. Inspect chunk boundaries\n4. Export your results")
    st.divider()
    st.caption("Built by Paree Sojitra")


# ----------------------------- Main workspace -----------------------------
st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">DOCUMENT PROCESSING WORKSPACE</div>
        <h1>Turn lengthy PDFs into useful text blocks.</h1>
        <p>Extract selectable text, control chunk boundaries, review page coverage, and export clean results.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([1.5, 1], vertical_alignment="center")
with left:
    st.markdown("### Add your document")
    uploaded_pdf = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        help="Text-based PDFs work best. Scanned documents need OCR first.",
        label_visibility="collapsed",
    )
with right:
    st.markdown(
        '<div class="upload-note"><b>Supported input</b><br>PDF documents with selectable text.<br><span class="hint">Your document is processed during this app session.</span></div>',
        unsafe_allow_html=True,
    )

if uploaded_pdf is None:
    st.write("")
    st.markdown("### Your workspace is ready")
    st.info("Upload a PDF to see its text, page statistics, and generated chunks here.")
    st.markdown(
        """
        | Stage | What happens |
        |---|---|
        | Extract | Read text from each PDF page |
        | Prepare | Combine page text for processing |
        | Split | Create overlapping word-based chunks |
        | Export | Download TXT and JSON outputs |
        """
    )
    st.stop()

try:
    page_items, total_pages = read_pdf(uploaded_pdf)
    usable_pages = [page for page in page_items if page["text"]]
    document_text = "\n\n".join(page["text"] for page in usable_pages)

    if not document_text.strip():
        st.warning(
            "No selectable text was found in this PDF. It may contain scanned pages; "
            "run OCR on the document before uploading it again."
        )
        st.stop()

    chunks = make_chunks(document_text, int(chunk_size), int(overlap))
    chunk_records = package_chunks(chunks, uploaded_pdf.name)
    word_total = len(document_text.split())
    character_total = len(document_text)

    st.markdown(f"**Current document:** `{uploaded_pdf.name}`")
    metric_cols = st.columns(4)
    metric_cols[0].metric("PDF pages", total_pages)
    metric_cols[1].metric("Pages with text", len(usable_pages))
    metric_cols[2].metric("Extracted words", f"{word_total:,}")
    metric_cols[3].metric("Chunks ready", len(chunk_records))

    text_tab, chunks_tab, pages_tab, export_tab = st.tabs(
        ["📄 Text preview", "🧩 Chunk explorer", "📊 Page analysis", "⬇️ Export"]
    )

    with text_tab:
        st.markdown('<div class="section-label">Extracted document text</div>', unsafe_allow_html=True)
        st.caption(f"{character_total:,} characters · {word_total:,} words")
        st.text_area(
            "Text content",
            value=document_text,
            height=390,
            label_visibility="collapsed",
        )
        st.download_button(
            "Download extracted text",
            data=document_text,
            file_name=f"{Path(uploaded_pdf.name).stem}_text.txt",
            mime="text/plain",
            use_container_width=False,
        )

    with chunks_tab:
        st.markdown('<div class="section-label">Chunk explorer</div>', unsafe_allow_html=True)
        st.caption(
            f"{len(chunk_records)} chunks · {chunk_size} words maximum · {overlap} shared words"
        )
        selected_chunk = st.selectbox(
            "Choose a chunk to inspect",
            options=list(range(len(chunk_records))),
            index=min(st.session_state.get("chunk_choice", 0), len(chunk_records) - 1),
            key="chunk_choice",
            format_func=lambda index: (
                f"{chunk_records[index]['chunk_id']}  ·  "
                f"{chunk_records[index]['word_count']} words"
            ),
        )
        current = chunk_records[selected_chunk]
        st.markdown(
            f"<span class='chunk-tag'>{current['chunk_id'].upper()}</span>",
            unsafe_allow_html=True,
        )
        st.text_area(
            "Selected chunk content",
            value=current["content"],
            height=280,
            label_visibility="collapsed",
        )
        nav_left, nav_right = st.columns(2)
        with nav_left:
            if st.button("← Previous", disabled=selected_chunk == 0, use_container_width=True):
                st.session_state["chunk_choice"] = selected_chunk - 1
                st.rerun()
        with nav_right:
            if st.button("Next →", disabled=selected_chunk == len(chunk_records) - 1, use_container_width=True):
                st.session_state["chunk_choice"] = selected_chunk + 1
                st.rerun()
        st.caption("Tip: adjust the chunk settings in the sidebar and re-upload the file to apply new boundaries.")

    with pages_tab:
        st.markdown('<div class="section-label">Page-by-page coverage</div>', unsafe_allow_html=True)
        st.caption("A quick view of which pages contributed selectable text.")
        st.dataframe(
            format_page_summary(page_items),
            use_container_width=True,
            hide_index=True,
        )
        st.bar_chart(
            {f"Page {item['page_number']}": item["words"] for item in page_items},
            height=230,
        )

    with export_tab:
        st.markdown('<div class="section-label">Export your results</div>', unsafe_allow_html=True)
        st.write("Choose the format that fits your next step.")
        json_payload = json.dumps(chunk_records, indent=2, ensure_ascii=False)
        a, b = st.columns(2)
        with a:
            st.download_button(
                "⬇️ Download TXT",
                data=document_text,
                file_name=f"{Path(uploaded_pdf.name).stem}_extracted.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with b:
            st.download_button(
                "⬇️ Download JSON",
                data=json_payload,
                file_name=f"{Path(uploaded_pdf.name).stem}_chunks.json",
                mime="application/json",
                use_container_width=True,
            )
        st.caption("The JSON export includes a chunk ID, source filename, word count, and chunk content.")

except Exception as exc:
    st.error(f"The PDF could not be processed: {exc}")
    st.caption("Check that the file is a valid PDF and try again.")

st.divider()
st.caption("Pagewise · PDF text extraction and chunking · Streamlit + PyPDF")
