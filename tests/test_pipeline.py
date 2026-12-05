from rbi_assistant.chunking import chunk_document
from evals.retrieval_eval import hit_rate


def test_chunking_labels_paragraphs():
    chunks = chunk_document("d", "1. A\nfoo\n2. B\nbar")
    assert [c.section for c in chunks] == ["para 1", "para 2"]


def test_chunking_carries_chapter_and_subheading_and_ignores_toc_and_page_numbers():
    text = ("Chapter-I - Preliminary ........ 3\n"
            "Chapter-III - Prudential Regulation\n"
            "D. Loan to Value (LTV) Ratio for housing loans\n"
            "1. No HFC shall grant loans above 90 percent.\n"
            "(1) up to 30 lakh\n"
            "32\n"
            "(2) above 30 lakh\n"
            "2. Next rule.\n")
    c = chunk_document("hfc", text)
    assert [x.section for x in c] == ["para 1", "para 2"]
    assert c[0].title == "Chapter III - Prudential Regulation > D. Loan to Value (LTV) Ratio for housing loans"
    assert c[0].text.startswith("[Chapter III") and "above 30 lakh" in c[0].text and "\n32\n" not in c[0].text


def test_sublist_restart_does_not_open_new_paragraph():
    c = chunk_document("d", "5. Intro\n1. item one\n2. item two\n6. Next")
    assert [x.section for x in c] == ["para 5", "para 6"]


def test_retrieval_finds_ltv_section(store):
    top = store.search("maximum loan to value for housing loan", k=2)
    assert any(h.doc_id == "sample_housing_policy" and h.section == "para 2" for h in top)


def test_retrieval_eval_harness(store):
    qs = [{"question": "loan to value limit property value", "expected_doc": "sample_housing_policy",
           "expected_section": "para 2"}]
    assert hit_rate(store, qs, k=3) == 1.0
