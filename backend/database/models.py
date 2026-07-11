from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from backend.database.db import Base


class Repository(Base):

    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True)

    github_id = Column(Integer, unique=True)

    name = Column(String)

    owner = Column(String)

    description = Column(String)

    language = Column(String)

    stars = Column(Integer)

    forks = Column(Integer)

    open_issues = Column(Integer)

    clone_url = Column(String)

    created_at = Column(DateTime)

    updated_at = Column(DateTime)

    summary = Column(String)

    # Relationships
    issues = relationship("Issue", back_populates="repository")
    commits = relationship("Commit", back_populates="repository")

class Issue(Base):

    __tablename__ = "issues"

    id = Column(Integer, primary_key=True)

    github_id = Column(Integer, unique=True)

    repository_id = Column(
        Integer,
        ForeignKey("repositories.id")
    )

    title = Column(String)

    body = Column(String)

    state = Column(String)

    comments = Column(Integer)

    created_at = Column(DateTime)

    updated_at = Column(DateTime)
    repository = relationship(
        "Repository",
        back_populates="issues"
    )

class Commit(Base):

    __tablename__ = "commits"

    id = Column(Integer, primary_key=True)

    sha = Column(String, unique=True)

    repository_id = Column(
        Integer,
        ForeignKey("repositories.id")
    )

    author = Column(String)

    message = Column(String)

    commit_date = Column(DateTime)
    repository = relationship(
        "Repository",
        back_populates="commits"
    )


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)