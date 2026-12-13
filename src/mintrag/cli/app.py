from questionary import Choice, select

from mintrag.commands import initalizeCommands


class CLI:
    def __init__(self) -> None:
        self.version = "v0.1"
        self.commands = initalizeCommands()


    def run(self) -> None:
        while True:
            action = select(
                "Choose an action:",
                choices=[
                    Choice(title=command.title, value=command.name)
                    for command in self.commands.all()
                ],
            ).ask()

            if action is None:
                return

            if not self.commands.get(action).execute():
                return


if __name__ == "__main__":
    CLI().run()
