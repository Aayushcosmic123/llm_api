from src.services.chat import ChatService
from src.providers.mockprovider import MockProvider


provider = MockProvider()

service = ChatService(provider)

response = service.chat(
    "Explain Python."
)

print(response.text)   