from pathlib import Path
from backend.parsers.python_parser import PythonParser
from backend.parsers.file_loader import FileLoader
from backend.parsers.chunker import CodeChunker
from backend.embeddings.embedding_model import EmbeddingModel
from backend.embeddings.vector_store import VectorStore


class IndexingService:

    def __init__(self):
        self.parser = PythonParser()
        self.file_loader = FileLoader()
        self.chunker = CodeChunker()
        self.embedder = EmbeddingModel()
        self.store = VectorStore()

    def index_repository(self, repo_path):
        documents = []
        repo_path_obj = Path(repo_path)

        # Define directories to exclude
        exclude_dirs = {'.git', '__pycache__', 'venv', '.venv', 'node_modules', 'build', 'dist', '.idea', '.vscode', '.github'}

        # Traverse all files recursively, avoiding excluded directories
        all_files = []
        for path in repo_path_obj.rglob('*'):
            if path.is_file():
                # Check if any parent directory of the file is in exclude_dirs
                parts = path.relative_to(repo_path_obj).parts
                if not any(part in exclude_dirs for part in parts):
                    all_files.append(path)

        print(f"Scanning {len(all_files)} files in repository...")
        indexed_files = []

        for file in all_files:
            try:
                suffix = file.suffix.lower()
                docs = []
                if suffix == '.py':
                    docs = self.parser.parse_file(str(file))
                elif suffix in self.file_loader.SUPPORTED_EXTENSIONS:
                    docs = self.file_loader.parse_file(str(file))

                if docs:
                    chunks = self.chunker.chunk_documents(docs)
                    documents.extend(chunks)
                    indexed_files.append(str(file.relative_to(repo_path_obj)))
            except Exception as e:
                print(f"Skipped {file}: {e}")

        if not documents:
            print("No indexable files found.")
            return self.store, []

        embeddings = self.embedder.embed_documents(documents)
        self.store.add_documents(documents, embeddings)
        print(f"\nIndexed {len(documents)} chunks from {len(indexed_files)} files.")
        return self.store, indexed_files