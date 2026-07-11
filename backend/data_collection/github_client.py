from github import Github
from backend.config.settings import GITHUB_TOKEN


class GitHubClient:
    """
    Handles all interactions with the GitHub API.
    """

    def __init__(self):
        if not GITHUB_TOKEN:
            raise ValueError(
                "GitHub token not found. Please add it to the .env file."
            )

        self.github = Github(GITHUB_TOKEN)

    def get_repository(self, repo_name: str):
        """
        Fetch a repository object.
        Example:
            pallets/flask
            microsoft/vscode
        """
        return self.github.get_repo(repo_name)

    def get_issues(self, repo_name: str):
        repo = self.get_repository(repo_name)

        return repo.get_issues(state="all")

    def get_commits(self, repo_name: str):
        repo = self.get_repository(repo_name)

        return repo.get_commits()