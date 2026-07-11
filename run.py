from backend.data_collection.ingest import RepositoryIngestionService

repositories = [
    "pallets/flask",
    "fastapi/fastapi",
    "langchain-ai/langchain"
]

service = RepositoryIngestionService()

for repo in repositories:
    service.ingest_repository(repo)