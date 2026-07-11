from backend.parsers.python_parser import PythonParser
from backend.parsers.chunker import CodeChunker

from backend.embeddings.embedding_model import EmbeddingModel
from backend.embeddings.vector_store import VectorStore

from backend.services.rag_service import RAGService

print("Building Repository Index...")

parser = PythonParser()
docs = parser.parse_file("tests/sample.py")

chunker = CodeChunker()
chunks = chunker.chunk_documents(docs)

embedder = EmbeddingModel()
vectors = embedder.embed_documents(chunks)

store = VectorStore()
store.add_documents(chunks, vectors)

rag = RAGService(store)

print("RepoSage Ready!")

while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
        break

    answer = rag.ask(question)

    print("\nRepoSage:\n")

    print(answer)