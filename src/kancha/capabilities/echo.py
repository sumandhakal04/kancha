class EchoCapability:
    name = "echo"

    def __init__(self, client):
        self._client = client

    def handle(self, message: str) -> str:
        response = self._client.messages.create(
            model="claude-sonnet-5",
            max_tokens=256,
            messages=[{"role": "user", "content": message}],
        )
        return response.content[0].text
