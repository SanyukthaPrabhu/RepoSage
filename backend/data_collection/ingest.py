from backend.database.db import SessionLocal
from backend.database.crud import create_or_update_repository

from backend.data_collection.github_client import GitHubClient
from backend.data_collection.repo_cloner import RepositoryCloner


class RepositoryIngestionService:
    """
    Handles the complete repository ingestion pipeline.
    """

    def __init__(self):
        self.github_client = GitHubClient()
        self.cloner = RepositoryCloner()

    def ingest_repository(self, repo_name: str):
        """
        Complete ETL pipeline for a repository.
        """

        db = SessionLocal()

        try:
            print(f"\n📥 Processing: {repo_name}")

            # Fetch metadata
            repo = self.github_client.get_repository(repo_name)

            # Save metadata
            saved_repo = create_or_update_repository(db, repo)

            # Clone repository
            self.cloner.clone_repository(
                repo.clone_url,
                repo.name
            )

            print(f"✅ Finished: {repo.name}")

            return saved_repo

        finally:
            db.close()