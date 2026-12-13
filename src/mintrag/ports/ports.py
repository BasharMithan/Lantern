from typing import Protocol
from pathlib import Path
from numpy import ndarray

from mintrag.models import Document, Chunk



class MintRAGInterface(Protocol):

    def addDcoument(self, source: Path) -> bool:
        ...

    def ask(self, query: str) -> str:
        ...


class Ingestion(Protocol):
    """A two steps class that takes the file path,
    loads it into a `Document` object, then splits it into chunks."""

    def load(self, source: Path) -> Document:
        """Loads the file from a given path,
        parses it to a ``Dcoument`` object."""
        ...


    def split(self, document: Document) -> Document:
        "Takes the parsed document & splits it into chunks."
        ...


class DocumentReceiver(Protocol):


    def load(self, source: Path) -> Document:
        ...



class DocumentChunker(Protocol):

    def split(self, document: Document) -> Document:
        ...


    




class Embedder(Protocol):
    dimentions: int

    def embeddDocument(self, document: Document) -> Document:
        """Takes the document that with it's chunks, embedds them,
        then assigns them to the document."""
        ...


    def embeddQuery(self, query: str) -> ndarray:
        "Takes the query text (question) and vectorizes it (embeddings)."
        ...



class VectorStore(Protocol):

    def add(self, document: Document) -> None: ...
    def search(self, query: str) -> list: ...
    def delete(self, documentID: int) -> bool: ...
    def has(self, document: Document) -> bool: ...
    def list(self) -> list[Document]: ...
    def count(self) -> int: ...
    def size(self) -> int: ...
    def save(self) -> None: ...
    def load(self) -> None: ...




