"""Sentence order experiment by Nataq Ali, Python 3.9+.
Run alongside product-answer-evaluation.ipynb. No network or packages required.
Source: https://huggingface.co/datasets/nataqaliseo/shopify-variant-answer-checks
"""
import json
import re
from pathlib import Path

notebook = json.loads(Path(__file__).with_name("product-answer-evaluation.ipynb").read_text(encoding="utf-8"))
source = "".join(notebook["cells"][1]["source"])
rows, _ = json.JSONDecoder().raw_decode(source.split("rows = ", 1)[1])

def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

first = last = ties = total = 0
for key, passage, question, answer, evidence in rows:
    if not evidence:
        continue
    sentences = re.split(r"(?<=\.)\s+", passage.strip())
    scores = [len(words(s) & words(question)) for s in sentences]
    top = [s for s, value in zip(sentences, scores) if value == max(scores)]
    a, b = evidence in top[0], evidence in top[-1]
    print(key, scores, a, b)
    first += a
    last += b
    ties += len(top) > 1
    total += 1
print("eligible, ties, first hits, last hits:", total, ties, first, last)
