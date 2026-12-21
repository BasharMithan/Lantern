
from collections.abc import Mapping
from hashlib import sha256
from typing import cast

from Lantern.schemas import Chunk, Document


def buildChunkFromChroma(
    chunkID: str, text: str, metadata: Mapping[str, object]
) -> Chunk:
    return Chunk(
        id=chunkID,
        documentID=cast(str, metadata["documentID"]),
        text=text,
        source=cast(str, metadata["source"]),
        index=cast(int, metadata["index"]),
        startIndex=cast(int, metadata["startIndex"]),
        endIndex=cast(int, metadata["endIndex"]),
    )


def buildDocumentFromChroma(
    documentID: str,
    text: str,
    metadata: Mapping[str, object],
    chunks: list[Chunk] | None = None,
) -> Document:
    return Document(
        documentID=documentID,
        text=text,
        source=cast(str, metadata["source"]),
        chunks=chunks,
    )


def generateChunkID(documentID: str, startIndex: int, endIndex: int) -> str:
    chunkID: str = sha256(f"{startIndex}:{documentID}:{endIndex}".encode("utf-8")).hexdigest()
    return chunkID