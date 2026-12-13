
from pathlib import Path
from hashlib import sha256
from pypdf import PdfReader
import json


from mintrag.ports import DocumentReceiver
from mintrag.config import IngestionConfig
from mintrag.models import Document


class Receiver(DocumentReceiver):
    def __init__(self, config: IngestionConfig) -> None:

        self.config = config


    def load(self, source: Path) -> Document:
        
        try:
            path = Path(source).expanduser().resolve(strict=True)
        except FileNotFoundError as error:
            raise error # TODO: Implement a custom exception

        print("File exists.")


        if source.suffix.lower() not in self.config.supportedFormats:
            # TODO: Implement a custom excpetion
            ...

        print("file format is supported.")


        if path.suffix.lower() == ".pdf":
            text = "\n".join(
                page.extract_text() or "" for page in PdfReader(str(path)).pages
            )

        else:
            with path.open("r", encoding="utf-8", newline="") as file:
                text = file.read()


        documentID = json.dumps([str(path), text],ensure_ascii=False,).encode("utf-8")

        return Document(documentID=sha256(documentID).hexdigest(), source=str(path), text=text)

