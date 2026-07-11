from pathlib import Path

from backend.parsers.python_parser import PythonParser
from backend.parsers.chunker import CodeChunker
from backend.embeddings.embedding_model import EmbeddingModel
from backend.embeddings.vector_store import VectorStore


class IndexingService:

    def __init__(self):

        self.parser = PythonParser()

        self.chunker = CodeChunker()

        self.embedder = EmbeddingModel()

        self.store = VectorStore()

    def index_repository(self, repo_path):

        documents = []

        python_files = list(
            Path(repo_path).rglob("*.py")
        )

        print(f"Found {len(python_files)} Python files")

        for file in python_files:

            try:

                docs = self.parser.parse_file(str(file))

                chunks = self.chunker.chunk_documents(docs)

                documents.extend(chunks)

            except Exception as e:

                print(f"Skipped {file}: {e}")

        embeddings = self.embedder.embed_documents(documents)

        self.store.add_documents(
            documents,
            embeddings
        )

        print(f"\nIndexed {len(documents)} chunks.")

        return self.store