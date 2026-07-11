from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class RepositoryIngestRequest(BaseModel):
    repo_url_or_name: str


class RepositoryResponse(BaseModel):
    id: int
    github_id: int
    name: str
    owner: str
    description: Optional[str] = None
    language: Optional[str] = None
    stars: Optional[int] = 0
    forks: Optional[int] = 0
    open_issues: Optional[int] = 0
    clone_url: str
    summary: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    repo_id: int
    question: str


class SourceDocumentSchema(BaseModel):
    name: str
    doc_type: str
    file_path: str
    start_line: int
    end_line: int
    content: str
    language: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceDocumentSchema]


class ExplainRequest(BaseModel):
    repo_id: int
    file_path: str
    symbol: Optional[str] = None


class ExplainResponse(BaseModel):
    explanation: str


class FileListResponse(BaseModel):
    files: List[str]


class PredictRequest(BaseModel):
    title: str
    body: str


class PredictResponse(BaseModel):
    label: str
    estimated_hours: float
    is_fallback: bool


class HotFileSchema(BaseModel):
    file_path: str
    bug_fixes: int


class IssueBriefSchema(BaseModel):
    id: int
    title: str
    state: str


class IssueClusterSchema(BaseModel):
    theme: str
    issues: List[IssueBriefSchema]


class AnalyticsResponse(BaseModel):
    hot_files: List[HotFileSchema]
    clusters: List[IssueClusterSchema]
    issues_count: int
    commits_count: int
