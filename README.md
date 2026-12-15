# MintRAG

MintRAG is an early Python prototype for loading local documents and splitting
their text into overlapping chunks. Its interactive CLI uses a command
registry to present available actions and dispatch the selected command.

## Requirements

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/)

## Install

From the repository root, synchronize the project and development dependencies:

```powershell
uv sync --group dev
```

## Run the CLI

```powershell
uv run mintrag
```

You can also start the CLI module directly:

```powershell
uv run python -m mintrag.cli.app
```

The menu currently offers:

- **Ingest a document** — enter a file path to load the document and split its
  text into chunks. The command reports the source and number of chunks.
- **Ask a question** — question answering is not implemented yet; the command
  reports this and returns to the menu.
- **Quit** — exit the CLI.

Ingestion currently creates cleaned chunks in memory. Embedding, retrieval, answer
generation, and persistent storage are not connected to the CLI.

## Command pattern

Each CLI command implements the `Command` protocol in
`src/mintrag/commands/registry.py`: it provides a `name`, a menu `title`, and an
`execute()` method. `CommandRegistry` stores commands by name and rejects
duplicate registrations. The CLI builds its menu from the registry and runs
the selected command. A command returns `False` to exit; other commands return
`True` to show the menu again.

To add a command:

1. Implement the command protocol in a module under `src/mintrag/commands/`.
2. Register an instance in `initalizeCommands()` in
   `src/mintrag/commands/__init__.py`.
3. The CLI will include it in the menu automatically.

Commands that need application services should receive them through their
constructor, as the ingest command does with `IngestionEngine`.

## Ingestion

The ingestion configuration currently lists `.md` and `.pdf` as supported
formats. PDF files are read with PyMuPDF; Markdown files are read as UTF-8.
Validation that rejects other file extensions is not finished yet.

Default chunk settings are 1,000 characters per chunk with 150 characters of
overlap. PDF text is grouped by paragraphs, cleaned before chunking, and
split only at paragraph boundaries unless a single paragraph exceeds the
configured limit. The chunker stores each chunk's source and character offsets
on the document.

You can use the ingestion engine directly:

```python
from pathlib import Path

from mintrag.config import IngestionConfig
from mintrag.ingestion import IngestionEngine

engine = IngestionEngine(config=IngestionConfig())
document = engine.load(Path("assets") / "sample.md")
document = engine.split(document)

print(f"Created {len(document.chunks or [])} chunks")
```

Relative file paths are resolved from the current working directory.

## Project structure

```text
src/mintrag/
├── cli/          Interactive CLI
├── commands/     Command protocol, registry, and command implementations
├── config/       Ingestion and embedding configuration
├── embeddings/   Embedding integration work
├── ingestion/    Document loading and chunking workflow
├── models/       Document and chunk models
├── ports/        Application and infrastructure protocols
└── tools/        Document receiver and chunker
```

## License

MintRAG is licensed under the [Apache License 2.0](LICENSE).
