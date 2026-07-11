import os
import re
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.api.dependencies import get_db
from app.api import schemas
from backend.database.crud import create_or_update_repository, update_repository_summary
from backend.database.models import Repository
from backend.data_collection.ingest import RepositoryIngestionService
from backend.services.indexing_service import IndexingService
from backend.services.rag_service import RAGService

router = APIRouter()

# Directory for index storage
INDEX_DIR = Path("data/indexes")
INDEX_DIR.mkdir(parents=True, exist_ok=True)


def parse_repo_name(url_or_name: str) -> str:
    # Match github.com/owner/repo or github.com:owner/repo
    match = re.search(r"github\.com[:/]([^/]+)/([^/\?]+)", url_or_name)
    if match:
        owner, repo = match.groups()
        if repo.endswith(".git"):
            repo = repo[:-4]
        return f"{owner}/{repo}"
    return url_or_name.strip()


@router.post("/repositories/ingest", response_model=schemas.RepositoryResponse)
def ingest_repository(request: schemas.RepositoryIngestRequest, db: Session = Depends(get_db)):
    repo_name = parse_repo_name(request.repo_url_or_name)

    try:
        # 1. Ingest metadata & Clone repo
        ingest_service = RepositoryIngestionService()
        saved_repo = ingest_service.ingest_repository(repo_name)

        # 2. Index repository
        indexer = IndexingService()
        repo_path = Path("data/repositories") / saved_repo.name

        store, indexed_files = indexer.index_repository(str(repo_path))

        # 3. Save FAISS index and metadata pickle
        index_path = INDEX_DIR / f"{saved_repo.id}.faiss"
        metadata_path = INDEX_DIR / f"{saved_repo.id}.pkl"
        store.save(str(index_path), str(metadata_path))

        # 4. Generate & Cache repository summary
        rag = RAGService(store)
        summary = rag.generate_repository_summary()

        updated_repo = update_repository_summary(db, saved_repo.id, summary)

        # 5. Train Predictive ML Models
        try:
            from backend.services.ml_service import MLService
            ml_service = MLService()
            ml_service.train_models(db, saved_repo.id)
        except Exception as ml_err:
            print(f"Warning: ML model training failed: {ml_err}")

        return updated_repo

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ingestion and indexing failed: {str(e)}")


@router.get("/repositories", response_model=List[schemas.RepositoryResponse])
def list_repositories(db: Session = Depends(get_db)):
    return db.query(Repository).all()


@router.get("/repositories/{repo_id}", response_model=schemas.RepositoryResponse)
def get_repository(repo_id: int, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    return repo


@router.post("/chat", response_model=schemas.ChatResponse)
def chat_with_repository(request: schemas.ChatRequest, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == request.repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    index_path = INDEX_DIR / f"{repo.id}.faiss"
    metadata_path = INDEX_DIR / f"{repo.id}.pkl"

    if not index_path.exists() or not metadata_path.exists():
        raise HTTPException(status_code=400, detail="Repository vector index not found. Please re-ingest.")

    try:
        rag = RAGService()
        rag.load_index(str(index_path), str(metadata_path))
        rag.repo_id = repo.id
        rag.repo_name = repo.name

        answer, docs = rag.ask_with_sources(request.question)

        # Convert CodeDocuments to schemas
        sources = []
        for doc in docs:
            sources.append(schemas.SourceDocumentSchema(
                name=doc.name,
                doc_type=doc.doc_type,
                file_path=doc.file_path,
                start_line=doc.start_line,
                end_line=doc.end_line,
                content=doc.content,
                language=doc.language
            ))

        return schemas.ChatResponse(answer=answer, sources=sources)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@router.post("/explain", response_model=schemas.ExplainResponse)
def explain_code(request: schemas.ExplainRequest, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == request.repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    index_path = INDEX_DIR / f"{repo.id}.faiss"
    metadata_path = INDEX_DIR / f"{repo.id}.pkl"

    if not index_path.exists() or not metadata_path.exists():
        raise HTTPException(status_code=400, detail="Repository vector index not found. Please re-ingest.")

    try:
        rag = RAGService()
        rag.load_index(str(index_path), str(metadata_path))

        explanation = rag.explain_code(request.file_path, request.symbol)
        return schemas.ExplainResponse(explanation=explanation)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explanation error: {str(e)}")


@router.get("/files/{repo_id}", response_model=schemas.FileListResponse)
def list_repository_files(repo_id: int, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    metadata_path = INDEX_DIR / f"{repo.id}.pkl"
    if not metadata_path.exists():
        raise HTTPException(status_code=400, detail="Repository metadata index not found.")

    try:
        import pickle
        with open(metadata_path, "rb") as f:
            documents = pickle.load(f)

        # Get relative paths of all documents
        repo_path_root = Path("data/repositories") / repo.name

        unique_files = set()
        for doc in documents:
            try:
                rel_path = Path(doc.file_path).relative_to(repo_path_root)
                unique_files.add(str(rel_path))
            except ValueError:
                unique_files.add(Path(doc.file_path).name)

        return schemas.FileListResponse(files=sorted(list(unique_files)))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load file list: {str(e)}")


@router.get("/repositories/{repo_id}/analytics", response_model=schemas.AnalyticsResponse)
def get_repository_analytics(repo_id: int, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    try:
        from backend.services.analytics_service import AnalyticsService
        from backend.database.models import Issue, Commit
        
        analytics_service = AnalyticsService()
        
        # 1. Fetch hot files
        hot_files = analytics_service.get_hot_files(repo.name)
        
        # 2. Fetch clusters
        clusters = analytics_service.cluster_issues(db, repo.id)
        
        # 3. Count issues & commits
        issues_count = db.query(Issue).filter(Issue.repository_id == repo.id).count()
        commits_count = db.query(Commit).filter(Commit.repository_id == repo.id).count()
        
        return schemas.AnalyticsResponse(
            hot_files=hot_files,
            clusters=clusters,
            issues_count=issues_count,
            commits_count=commits_count
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics calculation failed: {str(e)}")


@router.post("/repositories/{repo_id}/predict", response_model=schemas.PredictResponse)
def predict_issue_attributes(repo_id: int, request: schemas.PredictRequest, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    try:
        from backend.services.ml_service import MLService
        ml_service = MLService()
        
        prediction = ml_service.predict_issue_attributes(repo.id, request.title, request.body)
        return schemas.PredictResponse(
            label=prediction["label"],
            estimated_hours=prediction["estimated_hours"],
            is_fallback=prediction["is_fallback"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Issue prediction failed: {str(e)}")


@router.get("/files/{repo_id}/content")
def get_file_content(repo_id: int, file_path: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    
    full_path = Path("data/repositories") / repo.name / file_path
    if not full_path.exists():
        raise HTTPException(status_code=404, detail="File does not exist.")
    
    try:
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return {"content": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read file: {str(e)}")
