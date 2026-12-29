"""Check that the models load correctly here, against the numbers on their own model cards.

Four model cards print the similarity scores of a small example. This script repeats
those examples with the same loading code as scripts/06_run_models.py and compares.
A model that loads with wrong weights or wrong pooling would not reproduce its card.

Run with: uv run python -I scripts/11_check_models.py
"""

import os
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import numpy as np
from sentence_transformers import SentenceTransformer

MODELS = Path(__file__).resolve().parent.parent / "models"
TOLERANCE = 0.005

CHECKS = [
    {
        "dir": "Alibaba-NLP__gte-multilingual-base",
        "queries": ["what is the capital of China?"],
        "documents": ["how to implement quick sort in python?", "北京", "快排算法介绍"],
        "prompted": False,
        "expected": [[0.3017, 0.7504, 0.3203]],
    },
    {
        "dir": "Qwen__Qwen3-Embedding-0.6B",
        "queries": ["What is the capital of China?", "Explain gravity"],
        "documents": [
            "The capital of China is Beijing.",
            (
                "Gravity is a force that attracts two bodies towards each other. It gives weight to physical objects "
                "and is responsible for the movement of planets around the sun."
            ),
        ],
        "prompted": True,
        "expected": [[0.7646, 0.1414], [0.1355, 0.6000]],
    },
    {
        "dir": "BAAI__bge-m3",
        "queries": ["What is BGE M3?", "Defination of BM25"],
        "documents": [
            "BGE M3 is an embedding model supporting dense retrieval, lexical matching and multi-vector interaction.",
            (
                "BM25 is a bag-of-words retrieval function that ranks a set of documents based on the query terms "
                "appearing in each document"
            ),
        ],
        "prompted": False,
        "expected": [[0.6265, 0.3477], [0.3499, 0.678]],
    },
    {
        "dir": "clips__e5-small-trm-nl",
        "queries": ["hoeveel eiwitten moet een vrouw eten", "top definieer"],
        "documents": [
            (
                "Als algemene richtlijn geldt dat de gemiddelde eiwitbehoefte voor vrouwen van 19 tot 70 jaar volgens "
                "de CDC 46 gram per dag bedraagt. Maar, zoals je in deze tabel kunt zien, moet je dit verhogen als je "
                "zwanger bent of traint voor een marathon. Bekijk de onderstaande tabel om te zien hoeveel eiwitten je "
                "dagelijks zou moeten eten."
            ),
            (
                "Definitie van top voor leerlingen Engels. : 1 het hoogste punt van een berg : de top van een berg. "
                ": 2 het hoogste niveau. : 3 een bijeenkomst of reeks bijeenkomsten tussen de leiders van twee of meer "
                "regeringen."
            ),
        ],
        "prompted": True,
        "expected": [[0.7842, 0.3237], [0.3703, 0.7830]],
    },
]


def encode(model: SentenceTransformer, texts: list[str], kind: str) -> np.ndarray:
    """Embed with the prompt the model card uses for this kind of text."""
    if kind == "query":
        return model.encode_query(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
    if kind == "document":
        return model.encode_document(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
    return model.encode(
        texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False
    )


def main() -> None:
    failed = 0
    for check in CHECKS:
        model = SentenceTransformer(
            str(MODELS / check["dir"]), device="mps", local_files_only=True
        )
        kind_query = "query" if check["prompted"] else "plain"
        kind_document = "document" if check["prompted"] else "plain"
        queries = encode(model, check["queries"], kind_query)
        documents = encode(model, check["documents"], kind_document)
        measured = queries @ documents.T
        difference = float(np.abs(measured - np.array(check["expected"])).max())
        verdict = "ok" if difference <= TOLERANCE else "DIFFERENT"
        failed += verdict != "ok"
        print(f"{check['dir']}: {verdict}, largest difference {difference:.4f}")
        print(f"  card:     {check['expected']}")
        print(f"  measured: {np.round(measured, 4).tolist()}")
        del model
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
