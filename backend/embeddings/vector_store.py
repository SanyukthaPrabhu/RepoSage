import faiss
import numpy as np


class VectorStore:
    """
    Stores embeddings inside FAISS.
    """

    def __init__(self, dimension=384):

        self.dimension = dimension

        self.index = faiss.IndexFlatL2(dimension)

        self.documents = []

    def add_documents(self,documents,embeddings):

        self.index.add(
            np.array(
                embeddings,
                dtype=np.float32
            )
        )

        self.documents.extend(documents)

    def search(self, embedding, k=5):

        distances, indices = self.index.search(
            np.array([embedding], dtype=np.float32),
            k
        )

        results = []

        for distance, idx in zip(distances[0], indices[0]):

          if idx != -1:

              results.append(
                  {
                      "document": self.documents[idx],
                      "distance": float(distance)
                  }
              )

        return results

    def save(self,
             index_path,
             metadata_path):

        import faiss
        import pickle

        faiss.write_index(
            self.index,
            index_path
        )

        with open(metadata_path,
                  "wb") as f:

            pickle.dump(
                self.documents,
                f
            )

    @classmethod
    def load(cls,
             index_path,
             metadata_path):

        import faiss
        import pickle

        obj = cls()

        obj.index = faiss.read_index(
            index_path
        )

        with open(metadata_path,
                  "rb") as f:

            obj.documents = pickle.load(f)

        return obj