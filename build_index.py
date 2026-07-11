from backend.services.indexing_service import IndexingService

indexer = IndexingService()

store, _ = indexer.index_repository(
    "repositories/langchain"
)

store.save(

    "data/indexes/langchain.faiss",

    "data/indexes/langchain.pkl"

)