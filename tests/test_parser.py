from backend.parsers.python_parser import PythonParser

parser = PythonParser()

documents = parser.parse_file("tests/sample.py")

for doc in documents:

    print("=" * 60)

    print(f"Type      : {doc.doc_type}")
    print(f"Name      : {doc.name}")
    print(f"Parent    : {doc.parent}")
    print(f"Arguments : {doc.arguments}")
    print(f"Returns   : {doc.return_type}")
    print(f"Docstring : {doc.docstring}")
    print(f"Lines     : {doc.start_line}-{doc.end_line}")

    print("-" * 60)

    print(doc.content)