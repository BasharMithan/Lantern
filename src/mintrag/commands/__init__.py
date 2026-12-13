from mintrag.commands.ask import Ask as Ask
from mintrag.commands.ingest import Ingest as Ingest
from mintrag.commands.quit import Quit as Quit
from mintrag.commands.registry import Command as Command
from mintrag.commands.registry import CommandRegistry as CommandRegistry

from mintrag.ingestion import IngestionEngine
from mintrag.config import IngestionConfig


def initalizeCommands() -> CommandRegistry:
    ingestion = IngestionEngine(config=IngestionConfig())
    commands = CommandRegistry()
    commands.register(Ingest(ingestion))
    commands.register(Ask())
    commands.register(Quit())
    return commands