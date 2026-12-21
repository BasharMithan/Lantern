
from Lantern.ports import VectorStore
from Lantern.schemas import Chunk


class KeywordSearcher:
    def __init__(self, store: VectorStore, topK: int = 5) -> None:
        self.store = store
        self.topK = topK




    def search(self, keyword: str) -> list[Chunk]:
        """Search the vector database for a specific keyword."""
        ...



class SemanticSearch:
    def __init__(self, store: VectorStore, topK: int = 5) -> None:
        pass


    def search(self, queryEmbedding: list[int]) -> list[Chunk]:
        ...