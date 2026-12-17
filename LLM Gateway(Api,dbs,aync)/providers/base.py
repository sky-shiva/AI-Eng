
from abc import ABC, abstractmethod


class BaseProvider(ABC):

    @abstractmethod
    async def generate_response(
        self,
        model: str,
        messages: list[dict[str, str]]
    ) -> str:
        pass
