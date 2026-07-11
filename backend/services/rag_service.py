import os
import json
from pathlib import Path
from backend.embeddings.search_engine import SearchEngine
from backend.llm.response_generator import ResponseGenerator
from backend.llm.prompts import SUMMARIZE_PROMPT, build_explain_prompt


class RAGService:

    def __init__(self, vector_store=None, repo_id=None, repo_name=None):
        self.repo_id = repo_id
        self.repo_name = repo_name
        if vector_store:
            self.search_engine = SearchEngine(vector_store)
        else:
            self.search_engine = None

        self.generator = ResponseGenerator()

    def load_index(self, index_path, metadata_path):
        from backend.embeddings.vector_store import VectorStore
        vector_store = VectorStore.load(index_path, metadata_path)
        self.search_engine = SearchEngine(vector_store)

    def save_index(self, index_path, metadata_path):
        if self.search_engine and self.search_engine.vector_store:
            self.search_engine.vector_store.save(index_path, metadata_path)
        else:
            raise ValueError("No index loaded to save.")

    def ask(self, question):
        answer, _ = self.ask_with_sources(question)
        return answer

    def ask_with_sources(self, question):
        if not self.search_engine:
            raise ValueError("No vector index loaded for RAG operations.")

        # Define schema for tools matching Groq function calling syntax
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "search_codebase",
                    "description": "Perform semantic search over the codebase files to find functions, classes, or code logic.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query (e.g. 'how is authentication handled?')"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "predict_issue_attributes",
                    "description": "Query the predictive ML model to estimate label triage (bug/feature/docs) and resolution duration (in hours) for a new issue.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "The issue title."
                            },
                            "body": {
                                "type": "string",
                                "description": "The issue body/description."
                            }
                        },
                        "required": ["title", "body"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_past_issues",
                    "description": "Search or list the repository's past open or closed issues by keyword filter.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Keyword to filter issue titles, leave empty to list latest issues."
                            }
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_file_contents",
                    "description": "Read the full file contents of a specific file path from the repository.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "Relative file path (e.g., 'app/main.py')."
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            }
        ]

        messages = [
            {
                "role": "system",
                "content": (
                    "You are RepoSage, an assistant that explains how a codebase works to developers. "
                    "Use the provided tools to retrieve relevant codebase info and file contents (e.g. search_codebase, get_file_contents) to answer the user's question.\n\n"
                    "IMPORTANT RULES:\n"
                    "1. If you decide to call a tool, you MUST generate ONLY the tool call. Do not write any thoughts, explanations, or text before or after the tool call.\n"
                    "2. When explaining a feature or flow, you MUST trace the entire technical stack step-by-step. "
                    "Make sure to explicitly identify and mention the specific filenames at each layer:\n"
                    "   - The Frontend component or page file (e.g. Admin.jsx).\n"
                    "   - The API router or endpoint mapping file (e.g. product.routes.js or order.routes.js).\n"
                    "   - The controller handling the route logic (e.g. product.controller.js).\n"
                    "   - The service handling the business/database logic (e.g. product.service.js).\n"
                    "   - The database model or schema file (e.g. Product.js).\n"
                    "If you do not have these files in your context, call search_codebase or get_file_contents to find them before formulating your final answer!\n"
                    "3. Structure your final answer exactly as follows:\n"
                    "   - Start with a plain-English summary (2-3 sentences) of how the feature/flow works overall (the 'story' of what happens, not a list of files).\n"
                    "   - Walk through the flow step-by-step, referencing the specific files inline as evidence (using only the short filename, e.g. 'Admin.jsx'). Make sure every step maps to a file.\n"
                    "   - Only mention a file when it plays a distinct role in the flow. Do not dump a flat list of paths.\n"
                    "   - End with a short 'Key files' reference list containing only the short filenames (e.g. 'Key files: Admin.jsx, product.routes.js, product.controller.js').\n"
                    "4. Call search_codebase first if looking for code logic."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ]

        retrieved_docs = []

        # Run agentic tool loop
        for turn in range(3):
            completion = self.generator.llm.chat_completion(
                messages=messages,
                tools=tools
            )
            message = completion.choices[0].message
            
            # If no tool calls requested, return response
            if not message.tool_calls:
                return message.content, retrieved_docs

            messages.append(message)

            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                tool_result = ""

                try:
                    if func_name == "search_codebase":
                        query = args.get("query")
                        search_results = self.search_engine.search(query, top_k=3)
                        docs_list = []
                        for res in search_results:
                            doc = res["document"]
                            retrieved_docs.append(doc)
                            docs_list.append({
                                "file_path": doc.file_path,
                                "doc_type": doc.doc_type,
                                "name": doc.name,
                                "content": doc.content[:1500]
                            })
                        tool_result = json.dumps(docs_list)

                    elif func_name == "predict_issue_attributes":
                        title = args.get("title")
                        body = args.get("body")
                        if self.repo_id:
                            from backend.services.ml_service import MLService
                            ml = MLService()
                            pred = ml.predict_issue_attributes(self.repo_id, title, body)
                            tool_result = json.dumps(pred)
                        else:
                            tool_result = "Error: Repository ID not specified for prediction."

                    elif func_name == "list_past_issues":
                        q = args.get("query", "").lower()
                        from backend.database.db import SessionLocal
                        from backend.database.models import Issue
                        db = SessionLocal()
                        try:
                            query_builder = db.query(Issue).filter(Issue.repository_id == self.repo_id)
                            if q:
                                query_builder = query_builder.filter(Issue.title.ilike(f"%{q}%"))
                            db_issues = query_builder.order_by(Issue.created_at.desc()).limit(10).all()
                            issues_list = [{"id": i.id, "title": i.title, "state": i.state, "comments": i.comments} for i in db_issues]
                            tool_result = json.dumps(issues_list)
                        finally:
                            db.close()

                    elif func_name == "get_file_contents":
                        file_path = args.get("file_path")
                        p = Path(file_path)
                        repo_root_prefix = Path("data/repositories") / self.repo_name
                        try:
                            # Normalize backslashes to forward slashes for checks
                            normalized_str = str(p).replace('\\', '/')
                            if p.is_absolute():
                                p = p.relative_to(repo_root_prefix.resolve())
                            elif normalized_str.startswith("data/repositories/"):
                                parts = p.parts
                                if len(parts) > 3:
                                    p = Path(*parts[3:])
                                elif len(parts) > 2:
                                    p = Path(*parts[2:])
                            elif normalized_str.startswith(f"{self.repo_name}/"):
                                parts = p.parts
                                if len(parts) > 1:
                                    p = Path(*parts[1:])
                        except Exception:
                            pass

                        if self.repo_name:
                            full_path = Path("data/repositories") / self.repo_name / p
                            if full_path.exists():
                                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                                    tool_result = f.read()[:1500]
                            else:
                                # Fallback search: look for filename recursively
                                fallback_found = False
                                for root_dir, _, files in os.walk(Path("data/repositories") / self.repo_name):
                                    if p.name in files:
                                        with open(Path(root_dir) / p.name, "r", encoding="utf-8", errors="ignore") as f:
                                            tool_result = f.read()[:1500]
                                        fallback_found = True
                                        break
                                if not fallback_found:
                                    tool_result = f"Error: File {file_path} not found. Cleaned path: {p}"
                        else:
                            tool_result = "Error: Repository name not specified to retrieve file."

                except Exception as ex:
                    tool_result = f"Error executing tool {func_name}: {str(ex)}"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": func_name,
                    "content": tool_result
                })

        return message.content or "Error: Agent execution loop terminated.", retrieved_docs

    def generate_repository_summary(self, documents=None) -> str:
        """
        Create a README-style summary of the repository outline.
        """
        if documents is None:
            if self.search_engine and self.search_engine.vector_store:
                documents = self.search_engine.vector_store.documents
            else:
                return "No documents available to summarize."

        # Compile outline
        outline_map = {}
        for doc in documents:
            file_path = doc.file_path
            if file_path not in outline_map:
                outline_map[file_path] = {"classes": [], "functions": [], "files": []}

            if doc.doc_type == "class":
                outline_map[file_path]["classes"].append({
                    "name": doc.name,
                    "docstring": doc.docstring or ""
                })
            elif doc.doc_type == "function":
                outline_map[file_path]["functions"].append({
                    "name": doc.name,
                    "parent": doc.parent or "",
                    "docstring": doc.docstring or ""
                })
            elif doc.doc_type == "file":
                outline_map[file_path]["files"].append({
                    "name": doc.name
                })

        # Format outline as string
        outline_str = ""
        for file_path, items in outline_map.items():
            outline_str += f"\nFile: {file_path}\n"
            if items["files"]:
                outline_str += "  [Generic File]\n"
            if items["classes"]:
                outline_str += "  Classes:\n"
                for cls in items["classes"]:
                    outline_str += f"    - {cls['name']} (Docstring: {cls['docstring'][:100]})\n"
            if items["functions"]:
                outline_str += "  Functions:\n"
                for func in items["functions"]:
                    parent_info = f" (in Class: {func['parent']})" if func['parent'] else ""
                    outline_str += f"    - {func['name']}{parent_info} (Docstring: {func['docstring'][:100]})\n"

        prompt = f"""
{SUMMARIZE_PROMPT}

Repository Outline:
{outline_str}
"""
        return self.generator.llm.generate(prompt)

    def explain_code(self, file_path: str, symbol: str = None) -> str:
        """
        Explain the source code of a file or a specific symbol (class/function).
        """
        if not self.search_engine or not self.search_engine.vector_store:
            return "No vector store loaded."

        documents = self.search_engine.vector_store.documents
        matching_docs = []

        normalized_target_path = file_path.replace("\\", "/").lower()

        for doc in documents:
            doc_file_normalized = doc.file_path.replace("\\", "/").lower()

            # Check if file_path matches
            if doc_file_normalized.endswith(normalized_target_path) or normalized_target_path in doc_file_normalized:
                if symbol:
                    if doc.name.lower() == symbol.lower():
                        matching_docs.append(doc)
                else:
                    matching_docs.append(doc)

        if not matching_docs:
            return f"Could not find any code content matching file: '{file_path}'" + (f" and symbol: '{symbol}'" if symbol else "")

        # Sort documents by start_line
        matching_docs.sort(key=lambda d: d.start_line)

        # Merge code blocks
        merged_code = ""
        for doc in matching_docs:
            merged_code += f"\n# {doc.doc_type.upper()}: {doc.name} (Lines {doc.start_line}-{doc.end_line})\n"
            merged_code += f"{doc.content}\n"

        prompt = build_explain_prompt(merged_code, symbol)
        return self.generator.llm.generate(prompt)