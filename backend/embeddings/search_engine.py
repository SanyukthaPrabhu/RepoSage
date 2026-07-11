import re
from backend.embeddings.embedding_model import EmbeddingModel


class SearchEngine:

    """
    Performs hybrid (vector + keyword) search over the vector database
    using Reciprocal Rank Fusion (RRF).
    """

    def __init__(self, vector_store):

        self.vector_store = vector_store

        self.embedding_model = EmbeddingModel()

    def keyword_search(self, query: str, top_k=20):
        # Normalize and split query into keywords
        keywords = [w.lower() for w in re.findall(r'\w+', query) if len(w) > 1]
        if not keywords:
            return []

        doc_scores = []
        for doc in self.vector_store.documents:
            score = 0
            content_lower = doc.content.lower()
            file_path_lower = doc.file_path.lower()
            name_lower = doc.name.lower()
            parent_lower = (doc.parent or "").lower()

            for keyword in keywords:
                # Big boost for exact matches in symbol name
                if keyword == name_lower:
                    score += 25
                elif keyword in name_lower:
                    score += 10

                # Boost for matches in parent class
                if parent_lower and keyword in parent_lower:
                    score += 5

                # Boost for match in file path
                if keyword in file_path_lower:
                    score += 8

                # Count term occurrences in content (capped to avoid spam)
                occurrences = content_lower.count(keyword)
                if occurrences > 0:
                    score += min(occurrences, 5) * 1.5

            if score > 0:
                doc_scores.append((doc, score))

        # Sort by score descending
        doc_scores.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in doc_scores[:top_k]]

    def search(self, query: str, top_k=5):
        # 1. Vector Search (Semantic)
        query_embedding = self.embedding_model.embed_text(query)
        # Vector search returns list of dicts with {"document": doc, "distance": dist}
        vector_results = self.vector_store.search(query_embedding, k=25)
        vector_docs = [res["document"] for res in vector_results]

        # 2. Keyword Search
        keyword_docs = self.keyword_search(query, top_k=25)

        # 3. Reciprocal Rank Fusion (RRF)
        # RRF score = sum( 1 / (60 + rank) )
        rrf_scores = {}
        k = 60

        for rank, doc in enumerate(vector_docs):
            doc_id = id(doc)
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + (1.0 / (k + rank + 1))

        for rank, doc in enumerate(keyword_docs):
            doc_id = id(doc)
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + (1.0 / (k + rank + 1))

        # Combine matching document objects
        all_docs = {id(doc): doc for doc in (vector_docs + keyword_docs)}

        # Sort docs by RRF score descending
        sorted_doc_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)

        results = []
        for doc_id in sorted_doc_ids[:top_k]:
            results.append({
                "document": all_docs[doc_id],
                "score": float(rrf_scores[doc_id]),
                "distance": 1.0 - float(rrf_scores[doc_id])
            })

        return results