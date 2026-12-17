from abc import ABC, abstractmethod

class BaseProvider(ABC):

    @abstractmethod
    async def generate_response(self, model: str, message: str):
        pass