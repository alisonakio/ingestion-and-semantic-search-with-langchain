import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_postgres import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter

from search import _require, get_embeddings

load_dotenv()

PDF_PATH = os.getenv("PDF_PATH") or str(Path(__file__).resolve().parent.parent / "document.pdf")


def ingest_pdf():
    docs = PyPDFLoader(PDF_PATH).load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = [c for c in splitter.split_documents(docs) if c.page_content.strip()]
    if not chunks:
        raise RuntimeError(f"Nenhum texto extraído de {PDF_PATH} (PDF escaneado/sem texto?).")

    # pre_delete_collection: reexecutar a ingestão substitui os dados (não duplica).
    PGVector.from_documents(
        chunks,
        get_embeddings(),
        collection_name=_require("PG_VECTOR_COLLECTION_NAME"),
        connection=_require("DATABASE_URL"),
        use_jsonb=True,
        pre_delete_collection=True,
    )
    print(f"{len(docs)} páginas -> {len(chunks)} chunks gravados no banco.")


if __name__ == "__main__":
    ingest_pdf()
