from pathlib import Path
from questionary import path

from mintrag.commands.registry import Command
from mintrag.ingestion import IngestionEngine


class Ingest(Command):
    name = "ingest"
    title = "Ingest a document"

    def __init__(self, ingestion: IngestionEngine) -> None:
        self.ingestion = ingestion

    def execute(self) -> bool:
        source = path("Enter the document path:", default=".").ask()
        if source is None:
            return True

        document = self.ingestion.load(Path(source))
        document = self.ingestion.split(document)
        print(
            f"Loaded {document.source} and created {len(document.chunks or [])} chunks."
        )
        return True
