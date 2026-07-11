from sqlalchemy.orm import Session
from backend.database.models import Repository, Issue, Commit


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


def update_repository_summary(db: Session, repo_id: int, summary: str):
    """
    Update the cached repository summary.
    """
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if repo:
        repo.summary = summary
        db.commit()
        db.refresh(repo)
    return repo


def create_or_update_issue(db: Session, issue_data, repository_id: int):
    """
    Create a new issue or update the existing one.
    """
    existing_issue = (
        db.query(Issue)
        .filter(Issue.github_id == issue_data.id)
        .first()
    )

    if existing_issue:
        existing_issue.title = issue_data.title
        existing_issue.body = issue_data.body
        existing_issue.state = issue_data.state
        existing_issue.comments = issue_data.comments
        existing_issue.updated_at = issue_data.updated_at
        db.commit()
        db.refresh(existing_issue)
        return existing_issue

    new_issue = Issue(
        github_id=issue_data.id,
        repository_id=repository_id,
        title=issue_data.title,
        body=issue_data.body,
        state=issue_data.state,
        comments=issue_data.comments,
        created_at=issue_data.created_at,
        updated_at=issue_data.updated_at,
    )
    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue


def create_or_update_commit(db: Session, commit_data, repository_id: int):
    """
    Create a new commit or update an existing one.
    """
    existing_commit = (
        db.query(Commit)
        .filter(Commit.sha == commit_data.sha)
        .first()
    )

    author_name = "Unknown"
    if commit_data.commit.author:
        author_name = commit_data.commit.author.name or commit_data.commit.author.email
    elif commit_data.author:
        author_name = commit_data.author.login

    if existing_commit:
        existing_commit.author = author_name
        existing_commit.message = commit_data.commit.message
        db.commit()
        db.refresh(existing_commit)
        return existing_commit

    new_commit = Commit(
        sha=commit_data.sha,
        repository_id=repository_id,
        author=author_name,
        message=commit_data.commit.message,
        commit_date=commit_data.commit.committer.date
    )
    db.add(new_commit)
    db.commit()
    db.refresh(new_commit)
    return new_commit