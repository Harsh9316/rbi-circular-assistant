"""Retrieval eval: hit-rate@k and MRR against evals/questions.json.
Each question lists one or more acceptable (doc, section) answers, because RBI directions often
repeat or cross-reference the same rule in several documents.
    python -m evals.retrieval_eval [questions.json] [k]"""
import json
import sys

from rbi_assistant import config
from rbi_assistant.store import ChromaStore


def evaluate(store, questions, k=config.TOP_K, verbose=False):
    hits, rr = 0, 0.0
    for q in questions:
        found = store.search(q["question"], k)
        ok = {(e["doc"], e["section"]) for e in q["expected"]}
        rank = next((i for i, h in enumerate(found, 1) if (h.doc_id, h.section) in ok), None)
        if rank:
            hits += 1
            rr += 1.0 / rank
        elif verbose:
            print("MISS:", q["question"])
            print("   wanted:", sorted(ok))
            print("   got   :", [(h.doc_id, h.section, h.score) for h in found])
    n = len(questions)
    return {"n": n, "hit_rate": hits / n, "mrr": rr / n, "k": k}


def hit_rate(store, questions, k=config.TOP_K):
    """Backward-compatible helper used by the offline tests."""
    qs = [{"question": q["question"],
           "expected": q.get("expected") or [{"doc": q["expected_doc"], "section": q["expected_section"]}]}
          for q in questions]
    return evaluate(store, qs, k)["hit_rate"]


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "evals/questions.json"
    k = int(sys.argv[2]) if len(sys.argv) > 2 else config.TOP_K
    r = evaluate(ChromaStore(config.CHROMA_PATH), json.load(open(path)), k, verbose=True)
    print(f"hit@{r['k']}: {r['hit_rate']:.2f}  MRR: {r['mrr']:.2f}  over {r['n']} questions")
