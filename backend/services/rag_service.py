from backend.embeddings.search_engine import SearchEngine
from backend.llm.response_generator import ResponseGenerator


class RAGService:

    def __init__(self, vector_store):

        self.search_engine = SearchEngine(vector_store)

        self.generator = ResponseGenerator()

    def ask(self, question):

        results = self.search_engine.search(question)

        docs = [res["document"] for res in results]

        answer = self.generator.generate(question, docs)

        return answer