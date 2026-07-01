# tests/test_core_agent.py
from kancha.agent.core import CoreAgent


class FakeCapability:
    name = "fake"

    def __init__(self):
        self.received = None

    def handle(self, message: str) -> str:
        self.received = message
        return "handled:" + message


def test_handle_message_routes_to_default_capability():
    fake = FakeCapability()
    agent = CoreAgent(capabilities={"fake": fake}, default_capability="fake")

    result = agent.handle_message("test")

    assert result == "handled:test"
    assert fake.received == "test"
