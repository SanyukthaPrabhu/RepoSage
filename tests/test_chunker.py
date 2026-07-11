from backend.parsers.python_parser import PythonParser
from backend.parsers.chunker import CodeChunker

parser = PythonParser()

documents = parser.parse_file("tests/sample.py")

chunker = CodeChunker(max_lines=5)

chunks = chunker.chunk_documents(documents)

for chunk in chunks:

    print("="*60)

    print(chunk.name)

    print(chunk.start_line)

    print(chunk.end_line)

    print(chunk.content)