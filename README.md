# Pagewise — PDF Text Workspace

A Streamlit application for extracting selectable text from PDF documents, reviewing page-level coverage, splitting content into overlapping word chunks, and exporting the results.

> **Author:** Paree Sojitra  
> **Stack:** Python · Streamlit · PyPDF

## Preview of the workflow

1. Upload a PDF document.
2. Extract text from each page.
3. Review the combined text and page statistics.
4. Choose a chunk size and overlap.
5. Inspect individual chunks.
6. Export extracted text as TXT or chunk records as JSON.

## Features

- PDF upload with basic validation and readable error messages.
- Page-by-page text extraction using `pypdf`.
- Document metrics: page count, pages containing text, word count, and chunk count.
- Adjustable word-based chunk size and overlap.
- Chunk explorer with a focused single-chunk preview.
- Page coverage table and word-count chart.
- TXT and structured JSON downloads.
- Clear notice when a PDF has no selectable text.

## Project layout

```text
Document_Chunk_Lab/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Run locally

### 1. Create and enter the project environment

```bash
py -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start Streamlit

```bash
streamlit run app.py
```

Streamlit will print a local URL in the terminal. Open that URL in your browser.

## Deploy on Streamlit Community Cloud

1. Push `app.py`, `requirements.txt`, and `README.md` to a GitHub repository.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Select **Create app** and connect the repository.
4. Choose the correct branch and set the main file path to `app.py`.
5. Deploy.

No secrets or API keys are required by this version.

## Chunking settings

The sidebar controls two values:

- **Words per chunk:** the maximum number of words in each chunk.
- **Shared words:** the number of trailing words repeated at the start of the next chunk.

For example, with a chunk size of 250 and an overlap of 40, the next chunk begins 40 words before the previous chunk ends. Overlap helps preserve nearby context when text is processed in separate pieces.

## Technical notes and limitations

- `pypdf` extracts text that is already embedded in a PDF. It does not perform OCR.
- Scanned/image-only PDFs need an OCR step before they can be processed here.
- Page statistics include pages with no selectable text so missing text is visible.
- Chunking is word-based; it does not split by sentence, paragraph, token count, or semantic meaning.

## Dependencies

See `requirements.txt` for the minimal runtime dependencies.

## Source and attribution

This project was prepared as a personalized redesign and refactoring of a PDF text extraction/chunking starter implementation. The original public reference repository is [pdf_chunking_GenAI](https://github.com/dishalukhi123/pdf_chunking_GenAI). If this project is submitted as coursework, follow your instructor's rules for acknowledging starter code and explaining which parts you modified.
