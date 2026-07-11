import sys
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sklearn.cluster import KMeans
from git import Repo

from backend.database.models import Issue, Commit
from backend.embeddings.embedding_model import EmbeddingModel
from backend.llm.groq_client import GroqClient


class AnalyticsService:

    def __init__(self):
        self.embedder = EmbeddingModel()
        self.llm = GroqClient()

    def cluster_issues(self, db: Session, repo_id: int) -> List[Dict[str, Any]]:
        """
        Group issues into categories using KMeans clustering and generate
        theme names using LLM summarization.
        """
        issues = db.query(Issue).filter(Issue.repository_id == repo_id).all()
        
        if not issues:
            return []

        # If too few issues, put them all in a single default cluster
        if len(issues) < 3:
            return [{
                "theme": "General / Miscellaneous Issues",
                "issues": [{"id": i.id, "title": i.title, "state": i.state} for i in issues]
            }]

        # Embed issues text (title + body)
        texts = []
        for i in issues:
            body = i.body or ""
            # Truncate content to avoid huge inputs
            texts.append(f"Title: {i.title}\nDescription: {body[:300]}")

        # Batch encode
        embeddings = self.embedder.model.encode(texts, convert_to_numpy=True)

        # Set cluster count dynamically (cap at 5 or number of issues)
        num_clusters = min(5, len(issues))
        kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init="auto")
        labels = kmeans.fit_predict(embeddings)

        # Group issues by label
        clustered_groups = {}
        for idx, label in enumerate(labels):
            if label not in clustered_groups:
                clustered_groups[label] = []
            clustered_groups[label].append(issues[idx])

        results = []
        for label, group in clustered_groups.items():
            # LLM Category naming
            titles = [f"- {issue.title}" for issue in group[:15]]
            titles_block = "\n".join(titles)

            prompt = f"""
You are an expert project manager. Given these issue titles from a repository, provide a single, short (2-4 words) descriptive category name summarizing their common theme (e.g., 'Database Optimizations', 'UI & Styling Bugs', 'Authentication Failures', 'Documentation Improvements').
Do not include any bullet points, numbers, or introductory/explanatory text. Output only the category name.

Issue Titles:
{titles_block}
"""
            theme_name = self.llm.generate(prompt).strip()
            # Clean up quote characters if generated
            theme_name = theme_name.strip('"').strip("'")
            
            # Default fallback if name is too long or empty
            if not theme_name or len(theme_name) > 50:
                theme_name = f"Category Group {label + 1}"

            results.append({
                "theme": theme_name,
                "issues": [{"id": i.id, "title": i.title, "state": i.state} for i in group]
            })

        return results

    def get_hot_files(self, repo_name: str) -> List[Dict[str, Any]]:
        """
        Scan Git logs in the cloned repo to find the top 5 'hot files'
        frequently modified in commits containing bug-fixing keywords.
        """
        repo_path = Path("data/repositories") / repo_name
        
        if not repo_path.exists():
            return []

        try:
            repo = Repo(repo_path)
            # Fetch latest 100 commits
            commits = list(repo.iter_commits(max_count=100))
            
            file_counts = {}
            bug_keywords = {"fix", "bug", "patch", "error", "crash", "issue", "resolve"}
            
            for commit in commits:
                msg = commit.message.lower()
                if any(kw in msg for kw in bug_keywords):
                    try:
                        # Diff with parent to get modified files
                        parent = commit.parents[0] if commit.parents else None
                        diffs = parent.diff(commit) if parent else commit.diff()
                        for d in diffs:
                            path = d.a_path or d.b_path
                            if path:
                                file_counts[path] = file_counts.get(path, 0) + 1
                    except Exception:
                        pass
            
            # Sort descending and take top 5
            sorted_files = sorted(file_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            return [{"file_path": path, "bug_fixes": count} for path, count in sorted_files]
            
        except Exception as e:
            print(f"Error executing git diff: {e}")
            return []
