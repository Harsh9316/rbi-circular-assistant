from __future__ import annotations
import argparse
import pathlib

from .chunking import chunk_document


def read_file(path: pathlib.Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8")


def ingest_dir(directory: str, store) -> int:
    n = 0
    for p in sorted(pathlib.Path(directory).glob("*")):
        if p.suffix.lower() in {".pdf", ".txt", ".md"}:
            chunks = chunk_document(p.stem, read_file(p))
            if chunks:
                store.add(chunks)
                n += len(chunks)
    return n


if __name__ == "__main__":
    from .store import ChromaStore
    from . import config
    ap = argparse.ArgumentParser(description="Ingest circulars (pdf/txt/md) into the vector store")
    ap.add_argument("directory", nargs="?", default="data/circulars")
    args = ap.parse_args()
    print(f"ingested {ingest_dir(args.directory, ChromaStore(config.CHROMA_PATH))} chunks")
