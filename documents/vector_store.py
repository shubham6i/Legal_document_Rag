
import faiss
import numpy as np


class VectorStore:

    def __init__(self):

        self.dimension = 384

        self.index = faiss.IndexFlatL2(self.dimension)

        self.text_chunks = []


    def add_embeddings(self, embeddings, chunks):

        embeddings = np.array(
            embeddings,
            dtype='float32'
        )

        self.index.add(embeddings)

        self.text_chunks.extend(chunks)


    def add_text_chunks(self, chunks, model):

        embeddings = model.encode(chunks)

        self.add_embeddings(embeddings, chunks)


    def search(self, query_embedding, top_k=3):

        query_embedding = np.array(
            [query_embedding],
            dtype='float32'
        )

        distances, indices = self.index.search(
            query_embedding,
            top_k
        )

        results = []

        for index in indices[0]:

            if index != -1:
                results.append(self.text_chunks[index])

        return results
