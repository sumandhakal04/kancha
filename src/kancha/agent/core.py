from kancha.agent.capability import Capability


class CoreAgent:
    def __init__(self, capabilities: dict[str, Capability], default_capability: str):
        self._capabilities = capabilities
        self._default_capability = default_capability

    def handle_message(self, message: str) -> str:
        capability = self._capabilities[self._default_capability]
        return capability.handle(message)
