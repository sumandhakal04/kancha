from kancha.agent.capability import Capability


class CoreAgent:
    def __init__(self, capabilities: dict[str, Capability], channel_routing: dict[int, str]):
        self._capabilities = capabilities
        self._channel_routing = channel_routing

    def handle_message(self, message: str, chat_id: int) -> str:
        capability_name = self._channel_routing[chat_id]
        capability = self._capabilities[capability_name]
        return capability.handle(message)
