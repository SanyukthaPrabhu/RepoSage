from backend.database.db import SessionLocal


def get_db():
    """
    FastAPI dependency that provides a local database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
