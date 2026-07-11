from backend.embeddings.embedding_model import EmbeddingModel


class SearchEngine:

    """
    Performs semantic search over
    the vector database.
    """

    def __init__(self, vector_store):

        self.vector_store = vector_store

        self.embedding_model = EmbeddingModel()

    def search(self, query: str, top_k=5):

        query_embedding = self.embedding_model.embed_text(query)

        return self.vector_store.search(
            query_embedding,
            k=top_k
        )