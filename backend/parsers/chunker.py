from typing import List

from backend.parsers.models import CodeDocument


class CodeChunker:
    """
    Splits large code documents into
    smaller AI-friendly chunks.
    """

    def __init__(self, max_lines=80):

        self.max_lines = max_lines

    def chunk_document(self,document: CodeDocument) -> List[CodeDocument]:

        lines = document.content.split("\n")

        if len(lines) <= self.max_lines:
            return [document]

        chunks = []

        for i in range(0, len(lines), self.max_lines):

            chunk_lines = lines[i:i+self.max_lines]

            chunk = CodeDocument(

                name=document.name,

                doc_type=document.doc_type,

                content="\n".join(chunk_lines),

                file_path=document.file_path,

                start_line=document.start_line+i,

                end_line=min(
                    document.start_line+i+len(chunk_lines)-1,
                    document.end_line
                ),

                language=document.language,

                docstring=document.docstring,

                parent=document.parent,

                arguments=document.arguments,

                return_type=document.return_type

            )

            chunks.append(chunk)

        return chunks

    def chunk_documents(self,documents: List[CodeDocument]):

        all_chunks = []

        for doc in documents:

            chunks = self.chunk_document(doc)

            all_chunks.extend(chunks)

        return all_chunks