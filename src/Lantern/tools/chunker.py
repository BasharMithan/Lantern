
import re
from collections import Counter

from Lantern.config import IngestionConfig
from Lantern.schemas import Chunk, Document
from Lantern.ports import DocumentChunker
from Lantern.tools.tools import generateChunkID

PARAGRAPH_SEPARATOR = "\n\n"
INVISIBLE = re.compile(r"[\u200b\ufeff\x00-\x08\x0b\x0c\x0e-\x1f]")
DOTS = re.compile(r"\.{4,}")
WATERMARK = re.compile(r"^[-`,]{15,}$")
PAGE_NUMBER = re.compile(r"^(?:[ivxlc]+|\d{1,3})$", re.IGNORECASE)
NUMBERED_HEADING = re.compile(r"^\d+(?:\.\d+)*\s")

Paragraph = tuple[str, int, int]


class Chunker(DocumentChunker):
    def __init__(self, config: IngestionConfig) -> None:
        self.config = config

    def split(self, document: Document) -> Document:
        document = self.clean(document)
        paragraphs = document.text.split(PARAGRAPH_SEPARATOR)
        chunks: list[Chunk] = []
        current: list[Paragraph] = []
        cursor = 0

        for paragraph in paragraphs:
            if not paragraph:
                cursor += len(PARAGRAPH_SEPARATOR)
                continue

            start = document.text.find(paragraph, cursor)
            end = start + len(paragraph)
            cursor = end + len(PARAGRAPH_SEPARATOR)

            if len(paragraph) > self.config.chunkSize:
                current = self.flush(current, document, chunks)
                chunks.extend(self.splitlongparagraph(paragraph, start, document, len(chunks)))
                continue

            candidate = PARAGRAPH_SEPARATOR.join([item[0] for item in current] + [paragraph])

            if current and len(candidate) > self.config.chunkSize:
                current = self.flush(current, document, chunks)

            current.append((paragraph, start, end))

        self.flush(current, document, chunks)

        document.chunks = chunks
        return document

    def clean(self, document: Document) -> Document:
        paragraphs = [
            re.sub(r"\s+", " ", INVISIBLE.sub("", paragraph).strip())
            for paragraph in document.text.split(PARAGRAPH_SEPARATOR)
        ]
        frequencies = Counter(paragraphs)
        repeated = {
            paragraph
            for paragraph, count in frequencies.items()
            if count >= 3 and len(paragraph) < 120
        }

        cleaned = []
        for paragraph in paragraphs:
            if not paragraph or paragraph in repeated:
                continue
            if WATERMARK.match(paragraph) or PAGE_NUMBER.match(paragraph):
                continue
            if DOTS.search(paragraph):
                continue
            if len(paragraph) < 40 and not NUMBERED_HEADING.match(paragraph):
                continue
            cleaned.append(paragraph)

        document.text = PARAGRAPH_SEPARATOR.join(cleaned)
        return document

    def flush(self, paragraphs: list[Paragraph], document: Document, chunks: list[Chunk]) -> list[Paragraph]:
        if not paragraphs:
            return []

        text = PARAGRAPH_SEPARATOR.join(paragraph[0] for paragraph in paragraphs)
        chunks.append(self.createchunk(text, paragraphs[0][1], paragraphs[-1][2], document, len(chunks)))
        return self.overlap(paragraphs)

    def overlap(self, paragraphs: list[Paragraph]) -> list[Paragraph]:
        overlap: list[Paragraph] = []
        overlap_length = 0

        for paragraph in reversed(paragraphs):
            if overlap_length + len(paragraph[0]) > self.config.overlap:
                break
            overlap.insert(0, paragraph)
            overlap_length += len(paragraph[0])

        return overlap

    def splitlongparagraph(self, paragraph: str, start: int, document: Document, firstIndex: int) -> list[Chunk]:
        chunks: list[Chunk] = []
        step = self.config.chunkSize - self.config.overlap

        for chunkstart in range(0, len(paragraph), step):
            chunkend = min(chunkstart + self.config.chunkSize, len(paragraph))
            chunks.append(
                self.createchunk(
                    paragraph[chunkstart:chunkend],
                    start + chunkstart,
                    start + chunkend,
                    document,
                    firstIndex + len(chunks),
                )
            )

        return chunks

    def createchunk(self, text: str, start: int, end: int, document: Document, index: int) -> Chunk:
        return Chunk(
            id=generateChunkID(document.documentID, start, end),
            documentID=document.documentID,
            text=text,
            source=document.source,
            index=index,
            startIndex=start,
            endIndex=end,
        )
