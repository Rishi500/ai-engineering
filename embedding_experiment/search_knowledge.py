from openai import APIError

from document_qa import answer_with_document
from embedding_store import (
    EMBEDDING_MODEL,
    build_embeddings,
    find_matching_file,
    get_knowledge_files,
)


MIN_MATCH_SCORE = 0.2


def main() -> None:
    files = get_knowledge_files()
    print("📚 These are the files in the knowledge folder:")
    for path in files:
        print(f"  • {path.name}")

    print(f"\n🧠 Creating embeddings with {EMBEDDING_MODEL}...")
    embeddings_by_filename = build_embeddings(files)
    print("✅ The document embeddings are ready.")
    vector_size = len(next(iter(embeddings_by_filename.values())))
    print(f"📏 Each document vector has {vector_size} dimensions.")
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
            continue

        print(f"\n📄 I found a likely source: {filename}.")
        print("🤖 I'll answer using that document only.\n")
        try:
            answer = answer_with_document(question, filename)
        except (APIError, OSError, RuntimeError) as error:
            print(f"⚠️ I couldn't answer from the document: {error}\n")
            continue
        print(f"✨ Answer:\n{answer}\n")


if __name__ == "__main__":
    main()
