from sqlalchemy.orm import Session
from backend.database.models import Repository


def create_or_update_repository(db: Session, repo_data):
    """
    Create a new repository if it doesn't exist,
    otherwise update the existing repository.
    """

    existing_repo = (
        db.query(Repository)
        .filter(Repository.github_id == repo_data.id)
        .first()
    )

    if existing_repo:
        # Update existing repository
        existing_repo.name = repo_data.name
        existing_repo.owner = repo_data.owner.login
        existing_repo.description = repo_data.description
        existing_repo.language = repo_data.language
        existing_repo.stars = repo_data.stargazers_count
        existing_repo.forks = repo_data.forks_count
        existing_repo.open_issues = repo_data.open_issues_count
        existing_repo.clone_url = repo_data.clone_url
        existing_repo.updated_at = repo_data.updated_at

        db.commit()
        db.refresh(existing_repo)

        return existing_repo

    # Create new repository
    repository = Repository(
        github_id=repo_data.id,
        name=repo_data.name,
        owner=repo_data.owner.login,
        description=repo_data.description,
        language=repo_data.language,
        stars=repo_data.stargazers_count,
        forks=repo_data.forks_count,
        open_issues=repo_data.open_issues_count,
        clone_url=repo_data.clone_url,
        created_at=repo_data.created_at,
        updated_at=repo_data.updated_at,
    )

    db.add(repository)
    db.commit()
    db.refresh(repository)

    return repository