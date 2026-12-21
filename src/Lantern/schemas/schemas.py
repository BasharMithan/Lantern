import numpy as np
from pydantic import BaseModel

class Chunk(BaseModel):
    id: str
    documentID: str
    text: str
    source: str
    index: int
    startIndex: int
    endIndex: int



class Document(BaseModel):
    documentID: str
    text: str
    source: str

    chunks: list[Chunk] | None = None
    embeddings: tuple[tuple[float]] | None = None