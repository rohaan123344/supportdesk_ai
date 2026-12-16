
from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)

PROJECT_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = PROJECT_DIR / "knowledge"
CHROMA_DIR = PROJECT_DIR / "data" / "chroma"

MODEL_NAME = "all-MiniLM-L6-v2"

embedding_function = SentenceTransformerEmbeddingFunction(
    model_name=MODEL_NAME
)

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="supportdesk_knowledge",
    embedding_function=embedding_function
)


def split_text(text, chunk_size=700, overlap=100):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(text[start:end])

        start += chunk_size - overlap

    return chunks


def index_documents():

    documents = []
    metadatas = []
    ids = []

    for file_path in KNOWLEDGE_DIR.glob("*.md"):

        text = file_path.read_text(
            encoding="utf-8"
        )

        chunks = split_text(text)

        for number, chunk in enumerate(chunks):

            documents.append(chunk)

            metadatas.append({
                "source": file_path.name,
                "chunk": number
            })

            ids.append(
                f"{file_path.stem}_{number}"
            )

    if not documents:
        raise ValueError(
            "No Markdown knowledge documents found."
        )

    collection.upsert(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    return len(documents)


def search_knowledge(question, top_k=4):

    if collection.count() == 0:
        index_documents()

    results = collection.query(
        query_texts=[question],
        n_results=min(top_k, collection.count())
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    sources = []

    for metadata in metadatas:

        source = metadata["source"]

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(documents)

    return {
        "context": context,
        "sources": sources
    }


if __name__ == "__main__":

    total = index_documents()

    print("Knowledge base indexed successfully!")
    print("Total chunks:", total)

    result = search_knowledge(
        "What happens if my product arrives damaged?"
    )

    print("\nRetrieved information:")
    print(result["context"])

    print("\nSources:")
    print(result["sources"])
