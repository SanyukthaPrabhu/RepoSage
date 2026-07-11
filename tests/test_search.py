from backend.parsers.python_parser import PythonParser
from backend.parsers.chunker import CodeChunker

from backend.embeddings.embedding_model import EmbeddingModel
from backend.embeddings.vector_store import VectorStore
from backend.embeddings.search_engine import SearchEngine

# -------------------------
# Parse repository
# -------------------------

parser = PythonParser()

documents = parser.parse_file("tests/sample.py")

# -------------------------
# Chunk
# -------------------------

chunker = CodeChunker()

chunks = chunker.chunk_documents(documents)

# -------------------------
# Embeddings
# -------------------------

model = EmbeddingModel()

embeddings = model.embed_documents(chunks)

# -------------------------
# Vector Store
# -------------------------

store = VectorStore()

store.add_documents(chunks, embeddings)

# -------------------------
# Search Engine
# -------------------------

search_engine = SearchEngine(store)

query = "perform mathematical operations"

results = search_engine.search(query)

print("\nResults\n")

for result in results:

    doc = result["document"]

    print("=" * 60)

    print(f"Distance : {result['distance']:.4f}")
    print(f"Name     : {doc.name}")
    print(f"Type     : {doc.doc_type}")

    print(doc.content)