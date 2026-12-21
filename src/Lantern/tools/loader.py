import json
from hashlib import sha256
from pathlib import Path

import pymupdf

from Lantern.config import IngestionConfig
from Lantern.schemas import Document
from Lantern.ports import DocumentReceiver


class Receiver(DocumentReceiver):
    def __init__(self, config: IngestionConfig) -> None:

        self.config = config


    def load(self, source: Path) -> Document:
        path = Path(source).expanduser().resolve(strict=True)

        print("File exists.")


        if path.suffix.lower() not in self.config.supportedFormats:
            # TODO: Implement a custom excpetion
            ...

        print("file format is supported.")


        if path.suffix.lower() == ".pdf":
            text = self.readPDFFile(path)

        else:
            with path.open("r", encoding="utf-8", newline="") as file:
                text = file.read()


        documentID = json.dumps([str(path), text],ensure_ascii=False,).encode("utf-8")

        return Document(documentID=sha256(documentID).hexdigest(), source=str(path), text=text)



    def readPDFFile(self, source: Path) -> str:
        paragraphs: list[str] = []

        with pymupdf.open(source) as document:
            for page in document:
                for block in page.get_text("blocks"):
                    text = block[4].strip()
                    if text:
                        paragraphs.append(text)

        return "\n\n".join(paragraphs)

