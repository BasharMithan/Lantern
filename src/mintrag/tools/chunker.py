

from mintrag.ports import DocumentChunker
from mintrag.config import IngestionConfig
from mintrag.models import Document, Chunk
from mintrag.tools import generateChunkID



class Chunker(DocumentChunker):
    def __init__(self, config: IngestionConfig) -> None:
        self.config = config


    def split(self, document: Document) -> Document:
        chunks: list[Chunk] = []
        length: int = len(document.text)
        step: int = self.config.chunkSize - self.config.overlap

        for start in range(0, length, step):
            end: int = min(start + self.config.chunkSize, length)
            text: str = document.text[start:end]


            if text.strip():
                chunks.append(Chunk(
                    id=generateChunkID(document.documentID, start, end),
                    documentID=document.documentID,
                    text=text,
                    source=document.source,
                    index=len(chunks),
                    startIndex=start,
                    endIndex=end
                )) 


        document.chunks = chunks
        return document

