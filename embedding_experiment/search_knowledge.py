import json
import os
from pathlib import Path
from typing import Dict, List, Sequence
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np

EXPERIMENT_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = EXPERIMENT_DIR / "knowledge"
EMBEDDINGS_PATH = EXPERIMENT_DIR / "embeddings.json"
MODEL = "nomic-embed-text"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
MIN_MATCH_SCORE = 0.2

def embed_texts(texts: Sequence[str]) -> List[List[float]]:
    request = Request(
        f"{OLLAMA_HOST}/api/embed",
        data=json.dumps({"model": MODEL, "input": list(texts)}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama returned HTTP {error.code}: {detail}") from error
    except URLError as error:
        raise RuntimeError(
            f"Could not connect to Ollama at {OLLAMA_HOST}. "
            "Make sure Ollama is running."
        ) from error

    embeddings = result.get("embeddings")
    if not isinstance(embeddings, list) or len(embeddings) != len(texts):
        raise RuntimeError("Ollama returned an unexpected embeddings response.")
    if any(not isinstance(vector, list) for vector in embeddings):
        raise RuntimeError("Ollama returned an invalid embedding vector.")

    return [[float(value) for value in vector] for vector in embeddings]


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    left_vector = np.asarray(left, dtype=float)
    right_vector = np.asarray(right, dtype=float)
    if left_vector.shape != right_vector.shape:
        raise ValueError("Embedding vectors must have matching dimensions.")
    denominator = np.linalg.norm(left_vector) * np.linalg.norm(right_vector)
    if denominator == 0:
        raise ValueError("Cannot compare an empty or zero-length embedding.")
    return float(np.dot(left_vector, right_vector) / denominator)


def get_knowledge_files() -> List[Path]:
    files = sorted(KNOWLEDGE_DIR.glob("*.txt"))
    if not files:
        raise RuntimeError(f"No .txt knowledge files found in {KNOWLEDGE_DIR}.")
    return files


def build_embeddings(files: Sequence[Path]) -> Dict[str, List[float]]:
    documents = [path.read_text(encoding="utf-8") for path in files]
    vectors = embed_texts(documents)
    embeddings_by_filename = {
        path.name: vector for path, vector in zip(files, vectors)
    }
    EMBEDDINGS_PATH.write_text(
        json.dumps(embeddings_by_filename, indent=2) + "\n",
        encoding="utf-8",
    )
    return embeddings_by_filename


def find_matching_file(
    question: str, embeddings_by_filename: Dict[str, List[float]]
) -> tuple:
    question_vector = embed_texts([question])[0]
    ranked_files = sorted(
        (
            (filename, cosine_similarity(question_vector, vector))
            for filename, vector in embeddings_by_filename.items()
        ),
        key=lambda item: item[1],
        reverse=True,
    )
    return ranked_files[0]


def main() -> None:
    files = get_knowledge_files()
    print("📚 These are the files in the knowledge folder:")
    for path in files:
        print(f"  • {path.name}")

    print(f"\n🧠 Creating embeddings with {MODEL}...")
    embeddings_by_filename = build_embeddings(files)
    print(f"✅ Embeddings are ready and saved to {EMBEDDINGS_PATH}.")
    print("📏 Vector size for each document:")
    for filename, vector in embeddings_by_filename.items():
        print(f"  • {filename}: {len(vector)} dimensions")
    print("\nAsk a question to find the closest file, or type 'exit' to quit.\n")

    while True:
        question = input("💬 Your question: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("👋 Thanks for trying the embedding search!")
            break
        if not question:
            continue

        filename, similarity = find_matching_file(question, embeddings_by_filename)
        if similarity < MIN_MATCH_SCORE:
            print(
                "\n🤔 I couldn't find a probable match for that question "
                f"(best similarity: {similarity:.4f}).\n"
            )
        else:
            print(
                f"\n📄 This question is closest to {filename} "
                f"(similarity: {similarity:.4f}).\n"
            )


if __name__ == "__main__":
    main()
