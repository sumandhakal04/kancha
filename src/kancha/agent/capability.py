from typing import Protocol


class Capability(Protocol):
    name: str

    def handle(self, message: str) -> str:
        ...
