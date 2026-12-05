
import csv
import os
from pathlib import Path

from dotenv import load_dotenv
from llama_index.core import Document, Settings, VectorStoreIndex
from llama_index.core import StorageContext
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "government_schemes.csv"

TABLE_NAME = "government_scheme_vectors"

# Local embedding model: produces 384-dimensional vectors.
EMBED_MODEL = HuggingFaceEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

Settings.embed_model = EMBED_MODEL


def load_schemes():
    """Read scheme records from the existing CSV."""
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

    with CSV_PATH.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        schemes = list(reader)

    cleaned = []

    for scheme in schemes:
        row = {
            str(key).strip(): str(value or "").strip()
            for key, value in scheme.items()
            if key is not None
        }

        if row.get("scheme_name"):
            cleaned.append(row)

    if not cleaned:
        raise ValueError("No valid scheme records were found.")

    return cleaned


def create_vector_store():
    """Connect LlamaIndex to PostgreSQL and pgvector."""
    required = [
        "POSTGRES_HOST",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
    ]

    missing = [
        key for key in required if not os.getenv(key)
    ]

    if missing:
        raise ValueError(
            "Missing environment variables: "
            + ", ".join(missing)
        )

    return PGVectorStore.from_params(
        database=os.environ["POSTGRES_DB"],
        host=os.environ["POSTGRES_HOST"],
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        table_name=TABLE_NAME,
        embed_dim=384,
        perform_setup=True,
    )


def index_schemes():
    """Create the vector index from the CSV records."""
    schemes = load_schemes()
    vector_store = create_vector_store()

    documents = []

    for i, scheme in enumerate(schemes):
        content = "\n".join(
            f"{key}: {value}"
            for key, value in scheme.items()
            if value
        )

        documents.append(
            Document(
                text=content,
                id_=f"government-scheme-{i}",
                metadata={
                    "scheme_id": str(i),
                    "scheme_name": scheme["scheme_name"],
                },
            )
        )

    storage_context = StorageContext.from_defaults(
        vector_store=vector_store
    )

    index = VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        embed_model=EMBED_MODEL,
        show_progress=True,
    )

    return index


def search_schemes(query, top_k=3):
    """Retrieve relevant scheme records from pgvector."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be empty.")

    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    vector_store = create_vector_store()

    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=EMBED_MODEL,
    )

    retriever = index.as_retriever(
        similarity_top_k=top_k
    )

    nodes = retriever.retrieve(query)
    schemes = load_schemes()
    results = []

    for node in nodes:
        scheme_id = node.node.metadata.get("scheme_id")

        if scheme_id is None:
            continue

        i = int(scheme_id)

        if 0 <= i < len(schemes):
            results.append({
                "scheme": schemes[i],
                "score": float(node.score or 0.0),
            })

    return results


if __name__ == "__main__":
    print("Indexing government schemes...")
    index_schemes()
    print("Indexing completed.")
