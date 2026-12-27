"""Turns text into vectors with ChromaDB's built-in local model."""

from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from langchain_core.embeddings import Embeddings


class LocalEmbeddings(Embeddings):
    """Wraps ChromaDB's model so that LangChain can use it."""

    def __init__(self):
        self.model = DefaultEmbeddingFunction()

    def embed_documents(self, texts):
        return [vector.tolist() for vector in self.model(texts)]

    def embed_query(self, text):
        return self.embed_documents([text])[0]
