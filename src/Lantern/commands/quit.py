from Lantern.commands.registry import Command


class Quit(Command):
    name = "quit"
    title = "Quit"

    def execute(self) -> bool:
        return False
