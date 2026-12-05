"""Guards against drift: every cited paragraph must still exist and contain the figures we use.
Skipped when the PDFs are not present locally."""
import pathlib

import pytest

from rbi_assistant.chunking import chunk_document
from rbi_assistant.ingest import read_file
from rbi_assistant.rules import SOURCES

DIR = pathlib.Path("data/circulars")
EXPECT = {
    "housing_ltv": ["30 lakh", "90 percent", "75 lakh", "80 percent", "75 per cent"],
    "gold_ltv": ["2.5 lakh", "85 per cent", "80 per cent", "75 per cent"],
    "microfinance_outflow": ["50 per cent"],
    "microfinance_definition": ["3,00,000"],
    "shares_ltv": ["100 crore", "50 per"],
    "ipo_ceiling": ["1 crore"],
}


@pytest.mark.parametrize("key", sorted(SOURCES))
def test_source_paragraph_contains_figures(key):
    src = SOURCES[key]
    pdf = DIR / f"{src['doc']}.pdf"
    if not pdf.exists():
        pytest.skip("circular PDFs not present")
    chunks = {c.section: c.text for c in chunk_document(src["doc"], read_file(pdf))}
    text = " ".join(chunks[src["section"]].split())
    for token in EXPECT[key]:
        assert token in text, f"{key}: '{token}' not found in {src['doc']} {src['section']}"
