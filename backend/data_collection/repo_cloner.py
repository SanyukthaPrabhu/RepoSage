from pathlib import Path
from git import Repo


class RepositoryCloner:
    """
    Handles cloning GitHub repositories.
    """

    def __init__(self, base_path="data/repositories"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def clone_repository(self, clone_url: str, repo_name: str):
        """
        Clone a GitHub repository.

        Parameters
        ----------
        clone_url : str
            HTTPS clone URL

        repo_name : str
            Repository name
        """

        destination = self.base_path / repo_name

        if destination.exists():
            print(f"Repository already exists at {destination}")
            return destination

        print(f"Cloning {repo_name}...")

        Repo.clone_from(
            clone_url,
            destination
        )

        print("Clone completed!")

        return destination