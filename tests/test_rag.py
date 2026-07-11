from backend.parsers.python_parser import PythonParser
from backend.parsers.chunker import CodeChunker

from backend.embeddings.embedding_model import EmbeddingModel
from backend.embeddings.vector_store import VectorStore

from backend.services.rag_service import RAGService

# Parse
parser = PythonParser()
docs = parser.parse_file("tests/sample.py")

# Chunk
chunker = CodeChunker()
chunks = chunker.chunk_documents(docs)

# Embeddings
embedder = EmbeddingModel()
vectors = embedder.embed_documents(chunks)

# Store
store = VectorStore()
store.add_documents(chunks, vectors)

# RAG
rag = RAGService(store)

question = "How does addition work?"

answer = rag.ask(question)

print(answer)