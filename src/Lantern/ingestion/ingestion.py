"""Loads the document files, chunks them and build a Document object out of the document."""
from pathlib import Path

from Lantern.ports import Ingestion
from Lantern.schemas import Document
from Lantern.config import IngestionConfig
from Lantern.tools import Chunker
from Lantern.tools import Receiver


class IngestionEngine(Ingestion):

    def __init__(self, config: IngestionConfig) -> None:
        self.config = config
        self.receiver = Receiver(self.config)
        self.chunker = Chunker(self.config)

    def load(self, source: Path) -> Document:
        document = self.receiver.load(source)
        return document
       


    def split(self, document: Document) -> Document:
        return self.chunker.split(document=document)