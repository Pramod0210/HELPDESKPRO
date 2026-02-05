import json
import pandas as pd
from datasets import Dataset

from ragas import evaluate
from ragas.metrics import (
    context_precision,
    context_recall,
    faithfulness,
    answer_relevancy,
)
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.rag.retriever import retrieve_chunks
from src.rag.generator import generate_answer


# Load evaluation data

with open("evaluation/sample_eval_data.json") as f:
    raw_data = json.load(f)

records = []

for item in raw_data:
    question = item["question"]
    ground_truth = item["ground_truth"]

    contexts = retrieve_chunks(question)
    answer = generate_answer(question, contexts)

    records.append({
        "question": question,
        "answer": answer,
        "contexts": contexts,
        "ground_truth": ground_truth,
    })


# Convert to RAGAS dataset

df = pd.DataFrame(records)
dataset = Dataset.from_pandas(df)


# Run RAGAS evaluation

results = evaluate(
    dataset,
    metrics=[
        context_precision,
        context_recall,
        faithfulness,
        answer_relevancy,
    ],
)

print("\n RAGAS Evaluation Results")
print(results)
