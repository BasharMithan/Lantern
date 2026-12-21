from Lantern.commands.registry import Command


class Ask(Command):
    name = "ask"
    title = "Ask a question"

    def execute(self) -> bool:
        print("Question answering is not available yet.")
        return True
