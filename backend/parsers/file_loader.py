from pathlib import Path
from typing import List
from backend.parsers.models import CodeDocument


class FileLoader:
    """
    Loads generic text and code files (JS, TS, HTML, CSS, MD, etc.)
    and converts them to CodeDocument instances.
    """

    SUPPORTED_EXTENSIONS = {
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".html": "html",
        ".css": "css",
        ".md": "markdown",
        ".json": "json",
        ".txt": "text",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".sh": "bash",
        ".go": "go",
        ".rs": "rust",
        ".java": "java",
        ".cpp": "cpp",
        ".c": "c",
        ".h": "c"
    }

    def parse_file(self, file_path: str) -> List[CodeDocument]:
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext not in self.SUPPORTED_EXTENSIONS:
            return []

        language = self.SUPPORTED_EXTENSIONS[ext]

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            doc = CodeDocument(
                name=path.name,
                doc_type="file",
                content=content,
                file_path=file_path,
                start_line=1,
                end_line=len(content.splitlines()) or 1,
                language=language,
                docstring=None,
                parent=None,
                arguments=[],
                return_type=None
            )
            return [doc]
        except Exception as e:
            print(f"Error loading file {file_path}: {e}")
            return []
