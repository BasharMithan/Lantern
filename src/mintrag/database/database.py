import chromadb
import numpy as np
from chromadb import Documents, EmbeddingFunction, Embeddings
from pathlib import Path

from mintrag.models import Document, Chunk
from mintrag.ports import VectorStore


class DisabledEmbedding(EmbeddingFunction):
    """Docs collection is only a key-value store, so skip real embeddings."""
    def __init__(self): pass
    def __call__(self, input: Documents) -> Embeddings:
        return [np.array([0.0], dtype=np.float32) for value in input]



class Chroma(VectorStore):
    def __init__(self, path: Path, name: str = "docs", topK: int = 5) -> None:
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

        return [Chunk(id=id, text=text, **other)
                for id, text, other in zip(result["ids"][0], result["documents"][0], result["metadatas"][0])]

    

    def has(self, document: Document) -> bool:
        return bool(self.docs.get(ids=[str(document.documentID)])["ids"])

    

    def get(self, documentID: str) -> Document | None:
        r = self.docs.get(ids=[documentID])
        if not r["ids"]:
            return None
        c = self.chunks.get(where={"documentID": documentID})
        chunks = sorted(
            (Chunk(id=i, text=t, **m)
             for i, t, m in zip(c["ids"], c["documents"], c["metadatas"])),
            key=lambda x: x.index)
        return Document(documentID=documentID, text=r["documents"][0],
                        source=r["metadatas"][0]["source"], chunks=chunks)

    

    def delete(self, documentID: str) -> bool:
        if not self.docs.get(ids=[documentID])["ids"]:
            return False
        self.chunks.delete(where={"documentID": documentID})
        self.docs.delete(ids=[documentID])
        return True


    def list(self) -> list[Document]:
        rowDocuments = self.docs.get()

        return [Document(documentID=documentID, text=text, source=meta["source"])
                for documentID, text, meta in zip(rowDocuments["ids"], rowDocuments["documents"], rowDocuments["metadatas"])]


    def count(self) -> int:
        return self.docs.count()

    def size(self) -> int:
        return self.chunks.count()




if __name__ == "__main__":

    store = Chroma(path=Path("./chroma_db"))

    text = "Chroma is a vector database. RAG adds retrieved context to prompts."
    doc = Document(
        documentID="doc1",
        text=text,
        source="notes.txt",
        chunks=[
            Chunk(id="doc1-0", documentID="doc1", text=text[:29],
                  source="notes.txt", index=0, startIndex=0, endIndex=29),
            Chunk(id="doc1-1", documentID="doc1", text=text[30:],
                  source="notes.txt", index=1, startIndex=30, endIndex=len(text)),
        ],
    )

    store.add(doc)
    print("documents:", store.count(), "| chunks:", store.size())

    for c in store.search("What does RAG add?"):
        print(c)
