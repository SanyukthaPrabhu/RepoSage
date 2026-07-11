from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class CodeDocument:
    """
    Represents a parsed piece of source code.
    """

    name: str
    doc_type: str
    content: str
    file_path: str
    start_line: int
    end_line: int
    language: str

    # New metadata
    docstring: Optional[str] = None
    parent: Optional[str] = None
    arguments: List[str] = field(default_factory=list)
    return_type: Optional[str] = None