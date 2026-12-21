from questionary import Choice, select

from Lantern.commands import initalizeCommands
from Lantern.ports import LanternInterface


class CLI(LanternInterface):
    def __init__(self) -> None:
        self.version = "v0.1"
        self.commandRegistery = initalizeCommands()


    def run(self) -> None:
        while True:
            action = select(
                "Choose an action:",
                choices=[
                    Choice(title=command.title, value=command.name)
                    for command in self.commandRegistery.all()
                ],
            ).ask()

            if action is None:
                return

            if not self.commandRegistery.get(action).execute():
                return


if __name__ == "__main__":
    CLI().run()
