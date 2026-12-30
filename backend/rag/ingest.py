from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.rag.pinecone_client import (
    get_index,
    NAMESPACE,
    PROJECT_ROOT
)


# ==========================================
# CONFIGURATION
# ==========================================

PDF_PATH = (
    PROJECT_ROOT
    / "backend"
    / "docs"
    / "Store Customer Support Policies & FAQ.pdf"
)

PDF_TITLE = "Store Customer Support Policies & FAQ"
PDF_SOURCE = "Store Customer Support Policies & FAQ.pdf"

CHUNK_SIZE = 550
CHUNK_OVERLAP = 70

BATCH_SIZE = 50

DOCUMENT_PREFIX = "store-policy-"


# ==========================================
# CREATE TEXT SPLITTER
# ==========================================

def create_splitter():

    return RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
        length_function=len,
        is_separator_regex=False
    )


# ==========================================
# EXTRACT PDF TEXT
# ==========================================

def extract_pdf_pages(pdf_path: Path):

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    reader = PdfReader(str(pdf_path))

    pages = []

    for page_number, page in enumerate(
        reader.pages,
        start=1
    ):

        text = page.extract_text() or ""

        text = text.replace("\x00", " ").strip()

        if not text:
            continue

        pages.append({
            "page_number": page_number,
            "text": text
        })

    if not pages:
        raise ValueError(
            "No readable text was extracted from the PDF."
        )

    return pages


# ==========================================
# SPLIT PAGES AND CREATE DOCUMENTS
# ==========================================

def create_documents(pages):

    splitter = create_splitter()

    documents = []

    for page in pages:

        chunks = splitter.split_text(page["text"])

        for chunk_number, chunk in enumerate(
            chunks,
            start=1
        ):

            document = {
                "_id": (
                    f"{DOCUMENT_PREFIX}"
                    f"p{page['page_number']:04d}"
                    f"-c{chunk_number:04d}"
                ),

                "chunk_text": chunk,

                "title": PDF_TITLE,

                "page_number": page["page_number"],

                "chunk_number": chunk_number,

                "source": PDF_SOURCE
            }

            documents.append(document)

    return documents


# ==========================================
# UPLOAD DOCUMENTS TO PINECONE
# ==========================================

def upload_documents(index, documents):

    if not documents:
        raise ValueError(
            "No documents available for upload."
        )

    total = len(documents)

    print(f"Total chunks to upload: {total}")

    for start in range(0, total, BATCH_SIZE):

        batch = documents[start:start + BATCH_SIZE]

        response = index.documents.upsert(
            namespace=NAMESPACE,
            documents=batch
        )

        batch_number = (start // BATCH_SIZE) + 1

        uploaded_count = getattr(
            response,
            "upserted_count",
            len(batch)
        )

        print(
            f"Batch {batch_number}: "
            f"{uploaded_count}/{len(batch)} uploaded"
        )


# ==========================================
# COMPLETE INGESTION PIPELINE
# ==========================================

def ingest_pdf():

    print("\nStarting PDF ingestion...")

    # 1. Connect to Pinecone
    index = get_index()

    print("Connected to Pinecone.")

    # 2. Extract PDF pages
    print("\nExtracting PDF text...")

    pages = extract_pdf_pages(PDF_PATH)

    print(f"Extracted {len(pages)} pages.")

    # 3. Create chunks and documents
    print("\nCreating document chunks...")

    documents = create_documents(pages)

    print(f"Created {len(documents)} chunks.")

    # 4. Upload documents
    print("\nUploading documents...")

    upload_documents(index, documents)

    print("\nPDF ingestion completed successfully!")


if __name__ == "__main__":
    ingest_pdf()