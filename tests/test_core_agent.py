# tests/test_core_agent.py
from kancha.agent.core import CoreAgent


class FakeCapability:
    name = "fake"

    def __init__(self):
        self.received = None

    def handle(self, message: str) -> str:
        self.received = message
        return "handled:" + message


def test_handle_message_routes_by_chat_id():
    fake = FakeCapability()
    agent = CoreAgent(capabilities={"fake": fake}, channel_routing={123: "fake"})

    result = agent.handle_message("test", chat_id=123)

    assert result == "handled:test"
    assert fake.received == "test"


def test_handle_message_routes_different_chats_to_different_capabilities():
    fake_a = FakeCapability()
    fake_b = FakeCapability()
    agent = CoreAgent(
        capabilities={"a": fake_a, "b": fake_b},
        channel_routing={111: "a", 222: "b"},
    )

    result_a = agent.handle_message("hello a", chat_id=111)
    result_b = agent.handle_message("hello b", chat_id=222)

    assert result_a == "handled:hello a"
    assert result_b == "handled:hello b"
    assert fake_a.received == "hello a"
    assert fake_b.received == "hello b"
