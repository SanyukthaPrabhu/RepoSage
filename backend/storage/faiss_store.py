import faiss
import pickle


class FAISSStorage:

    @staticmethod
    def save(store,
             index_path,
             metadata_path):

        faiss.write_index(
            store.index,
            index_path
        )

        with open(metadata_path, "wb") as f:

            pickle.dump(
                store.documents,
                f
            )

    @staticmethod
    def load(index_path,
             metadata_path):

        index = faiss.read_index(index_path)

        with open(metadata_path, "rb") as f:

            documents = pickle.load(f)

        return index, documents

    