from abc import ABC, abstractmethod


class ProviderError(Exception):
    """Base class for all AI provider failures."""


class ProviderRateLimitError(ProviderError):
    """The provider's usage limit was reached."""


class ProviderTimeoutError(ProviderError):
    """The provider did not answer in time."""


class AIProvider(ABC):
    name: str

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Send a prompt and return the raw text response.

        Must raise a ProviderError subclass on failure.
        """
