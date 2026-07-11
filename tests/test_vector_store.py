from backend.parsers.python_parser import PythonParser
from backend.parsers.chunker import CodeChunker

from backend.embeddings.embedding_model import EmbeddingModel
from backend.embeddings.vector_store import VectorStore

# Parse
parser = PythonParser()
documents = parser.parse_file("tests/sample.py")

# Chunk
chunker = CodeChunker()
chunks = chunker.chunk_documents(documents)

# Embed
model = EmbeddingModel()
embeddings = model.embed_documents(chunks)

# Store
store = VectorStore()
store.add_documents(chunks, embeddings)

print(f"Stored {len(chunks)} chunks!")
print(store.index.ntotal)