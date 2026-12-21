from typing import Protocol


class Command(Protocol):
    name: str
    title: str

    def execute(self) -> bool:
        """Return False to exit the CLI."""
        ...


class CommandRegistry:
    def __init__(self) -> None:
        self._commands: dict[str, Command] = {}

    def register(self, command: Command) -> None:
        if command.name in self._commands:
            raise ValueError(f"Command already registered: {command.name}")
        self._commands[command.name] = command

    def get(self, name: str) -> Command:
        try:
            return self._commands[name]
        except KeyError:
            raise ValueError(f"Unknown command: {name}") from None

    def all(self) -> tuple[Command, ...]:
        return tuple(self._commands.values())
