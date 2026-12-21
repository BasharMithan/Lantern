from pathlib import Path
from typing import cast

import chromadb
import numpy as np
from chromadb import Documents, EmbeddingFunction, Embeddings

from Lantern.schemas import Chunk, Document
from Lantern.ports import VectorStore
from Lantern.tools import buildChunkFromChroma, buildDocumentFromChroma


class DisabledEmbedding(EmbeddingFunction):
    """Docs collection is only a key-value store, so skip real embeddings."""
    def __init__(self): pass
    def __call__(self, input: Documents) -> Embeddings:
        return [np.array([0.0], dtype=np.float32) for _ in input]

defaultDatabasePath: Path = Path(__file__).parent

class Chroma(VectorStore):
    def __init__(self, path: Path = defaultDatabasePath, name: str = "docs", topK: int = 5) -> None:
        self.path, self.name, self.topK = path, name, topK
        self.load()

    def load(self) -> None:
        self.client = chromadb.PersistentClient(path=str(self.path))
        self.chunks = self.client.get_or_create_collection("chunks")
        self.docs = self.client.get_or_create_collection(
            "documents", embedding_function=DisabledEmbedding())


    def save(self) -> None:
        pass


    def add(self, document: Document) -> None:
        self.docs.upsert(
            ids=[str(document.documentID)],
            documents=[document.text],
            metadatas=[{"source": document.source}]
            )

        if not document.chunks:
            return

        kwargs = {}

        if document.embeddings is not None:
            if len(document.embeddings) != len(document.chunks):
                raise ValueError("embeddings must match chunks 1:1")
            kwargs["embeddings"] = [list(v) for v in document.embeddings]



        self.chunks.upsert(
            ids=[chunk.id for chunk in document.chunks],
            documents=[chunk.text for chunk in document.chunks],
            metadatas=[{
                "documentID": chunk.documentID,
                "source": chunk.source,
                "index": chunk.index,
                "startIndex": chunk.startIndex,
                "endIndex": chunk.endIndex} for chunk in document.chunks],
                **kwargs)





    def search(self, query: str, documentID: str | None = None) -> list[Chunk]:
        k = min(self.topK, self.size())      # chunk count, not doc count
        if k == 0:
            return []
        result = self.chunks.query(
            query_texts=[query], n_results=k,
            where={"documentID": documentID} if documentID else None)

        ids = cast(list[list[str]], result["ids"])
        documents = cast(list[list[str]], result["documents"])
        metadatas = cast(list[list[dict[str, str | int]]], result["metadatas"])

        return [
            buildChunkFromChroma(chunkID, text, metadata)
            for chunkID, text, metadata in zip(ids[0], documents[0], metadatas[0])
        ]


    def keywordSearch(self, keyword: str) -> list[Chunk]:
        if self.topK <= 0:
            return []

        results = self.chunks.get(
            where_document={"$contains": keyword},
            limit=self.topK,
            include=["documents", "metadatas"])

        ids = cast(list[str], results["ids"])
        documents = cast(list[str], results["documents"])
        metadatas = cast(list[dict[str, str | int]], results["metadatas"])

        return [
            buildChunkFromChroma(chunkID, text, metadata)
            for chunkID, text, metadata in zip(ids, documents, metadatas)
        ]
    

    def has(self, document: Document) -> bool:
        return bool(self.docs.get(ids=[str(document.documentID)])["ids"])

    

    def get(self, documentID: str) -> Document | None:
        r = self.docs.get(ids=[documentID])
        if not r["ids"]:
            return None
        documents = cast(list[str], r["documents"])
        metadatas = cast(list[dict[str, str | int]], r["metadatas"])
        if not documents or not metadatas:
            return None
        c = self.chunks.get(where={"documentID": documentID})
        ids = cast(list[str], c["ids"])
        chunk_documents = cast(list[str], c["documents"])
        chunk_metadatas = cast(list[dict[str, str | int]], c["metadatas"])
        chunks = sorted(
            (buildChunkFromChroma(chunkID, text, metadata)
             for chunkID, text, metadata in zip(ids, chunk_documents, chunk_metadatas)),
            key=lambda x: x.index)
        return buildDocumentFromChroma(documentID, documents[0], metadatas[0], chunks)

    

    def delete(self, documentID: str) -> bool:
        if not self.docs.get(ids=[documentID])["ids"]:
            return False
        self.chunks.delete(where={"documentID": documentID})
        self.docs.delete(ids=[documentID])
        return True


    def clear(self) -> None:
        self.client.delete_collection("chunks")
        self.client.delete_collection("documents")
        self.load()


    def list(self) -> list[Document]:
        rowDocuments = self.docs.get()
        ids = cast(list[str], rowDocuments["ids"])
        documents = cast(list[str], rowDocuments["documents"])
        metadatas = cast(list[dict[str, str | int]], rowDocuments["metadatas"])

        return [buildDocumentFromChroma(documentID, text, meta)
                for documentID, text, meta in zip(ids, documents, metadatas)]


    def count(self) -> int:
        return self.docs.count()

    def size(self) -> int:
        return self.chunks.count()


