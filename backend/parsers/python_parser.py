import ast
from pathlib import Path

from backend.parsers.models import CodeDocument


class PythonParser(ast.NodeVisitor):
    """
    Parses Python source files and extracts
    functions, classes and imports.
    """

    def __init__(self):

        self.documents = []

        self.file_path = ""

        self.source_code = ""
        self.current_class = None

    def parse_file(self, file_path: str):

        self.documents = []
        self.current_class = None
        self.file_path = file_path

        with open(file_path, "r", encoding="utf-8") as f:
            self.source_code = f.read()

        tree = ast.parse(self.source_code)

        self.visit(tree)

        return self.documents
      
    def visit_FunctionDef(self, node):

        function_code = ast.get_source_segment(
            self.source_code,
            node
        )
        arguments = []

        for arg in node.args.args:
            arguments.append(arg.arg)

        document = CodeDocument(
          name=node.name,
          doc_type="function",
          content=function_code,
          file_path=self.file_path,
          start_line=node.lineno,
          end_line=node.end_lineno,
          language="python",
          docstring=ast.get_docstring(node),
          parent=self.current_class,
          arguments=arguments,
          return_type=ast.unparse(node.returns) if node.returns else None,
      )

        self.documents.append(document)

        self.generic_visit(node)

    def visit_ClassDef(self, node):

        previous_class = self.current_class
        self.current_class = node.name

        class_code = ast.get_source_segment(
            self.source_code,
            node
        )

        document = CodeDocument(
            name=node.name,
            doc_type="class",
            content=class_code,
            file_path=self.file_path,
            start_line=node.lineno,
            end_line=node.end_lineno,
            language="python",
            docstring=ast.get_docstring(node)
        )

        self.documents.append(document)

        self.generic_visit(node)

        self.current_class = previous_class

    def visit_Import(self, node):

        for alias in node.names:

            document = CodeDocument(
                name=alias.name,
                doc_type="import",
                content=alias.name,
                file_path=self.file_path,
                start_line=node.lineno,
                end_line=node.end_lineno,
                language="python"
            )

            self.documents.append(document)