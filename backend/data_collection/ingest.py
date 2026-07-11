from backend.database.db import SessionLocal
from backend.database.crud import create_or_update_repository, create_or_update_issue, create_or_update_commit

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

            # Fetch & Save Issues (capped at 100)
            try:
                print("Fetching repository issues...")
                issues = self.github_client.get_issues(repo_name)
                issue_count = 0
                for issue in issues:
                    # GitHub API returns pull requests as issues too, filter them out
                    if not issue.pull_request:
                        create_or_update_issue(db, issue, saved_repo.id)
                        issue_count += 1
                        if issue_count >= 100:
                            break
                print(f"Ingested {issue_count} issues.")
            except Exception as ex:
                print(f"Warning: Could not ingest issues: {ex}")

            # Fetch & Save Commits (capped at 100)
            try:
                print("Fetching repository commits...")
                commits = self.github_client.get_commits(repo_name)
                commit_count = 0
                for commit in commits:
                    create_or_update_commit(db, commit, saved_repo.id)
                    commit_count += 1
                    if commit_count >= 100:
                        break
                print(f"Ingested {commit_count} commits.")
            except Exception as ex:
                print(f"Warning: Could not ingest commits: {ex}")

            print(f"✅ Finished: {repo.name}")

            return saved_repo

        finally:
            db.close()