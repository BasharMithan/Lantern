from Lantern.commands.ask import Ask as Ask
from Lantern.commands.ingest import Ingest as Ingest
from Lantern.commands.quit import Quit as Quit
from Lantern.commands.registry import Command as Command
from Lantern.commands.registry import CommandRegistry as CommandRegistry

from Lantern.ingestion import IngestionEngine
from Lantern.config import IngestionConfig


def initalizeCommands() -> CommandRegistry:
    ingestion = IngestionEngine(config=IngestionConfig())
    commands = CommandRegistry()
    commands.register(Ingest(ingestion))
    commands.register(Ask())
    commands.register(Quit())
    return commands