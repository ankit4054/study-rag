"""Chunk-size experiment.
Usage:  python evaluate.py your_file.pdf
Runs every question at every chunk size and saves results.csv.
Then open the CSV in Excel and fill the 'score' column (1 = correct, 0.5 = partly, 0 = wrong).
"""
import csv
import sys
import time

import rag

# ---- EDIT THESE ----------------------------------------------------------
QUESTIONS = [
    "What is SageMaker used for in this document?",
    "What is a pipeline in this document?",
    "What is a model in this document?",
    "what is case 2 in this document?",
    "What is the difference between a model and a pipeline in this document?",
    "What is a feature store?",
    
   
    # add 8 more questions whose answers YOU can verify in the PDF
]
CHUNK_SIZES = [400, 800, 1700]
OVERLAP = 150
K = 6
# --------------------------------------------------------------------------

pdf_path = sys.argv[1]
with open(pdf_path, "rb") as f:
    pages = rag.extract_pages(f)

rows = []
for size in CHUNK_SIZES:
    collection, counts = rag.build_index({pdf_path: pages}, size, OVERLAP)
    n_chunks = sum(counts.values())
    print(f"\nChunk size {size}: {n_chunks} chunks")
    for q in QUESTIONS:
        passages = rag.retrieve(collection, q, K)
        try:
            ans = rag.answer(q, passages)
        except Exception as e:  # e.g. rate limit
            ans = f"ERROR: {e}"
        pages_used = sorted({p for _, _, p in passages})
        print(f"  - {q[:50]}...")
        rows.append({
            "chunk_size": size, "overlap": OVERLAP, "k": K,
            "question": q, "answer": ans,
            "source_pages": pages_used, "score": "",
        })
        time.sleep(2)  # be gentle with the free API rate limit

with open("results.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

print("\nDone. Open results.csv and fill the 'score' column.")