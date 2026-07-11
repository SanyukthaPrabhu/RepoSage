from sentence_transformers import SentenceTransformer
import numpy as np


class EmbeddingModel:
    """
    Generates embeddings for code documents.
    """

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        print("Loading embedding model...")

        self.model = SentenceTransformer(model_name)

        print("Embedding model loaded!")

    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for one text.
        """

        return self.model.encode(
            text,
            convert_to_numpy=True
        )

    def embed_documents(self, documents):
        """
        Generate embeddings for multiple documents.
        """

        texts = [
            doc.content
            for doc in documents
        ]

        return self.model.encode(
            texts,
            convert_to_numpy=True
        )