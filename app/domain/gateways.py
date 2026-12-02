from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities.user_account import UserAccount


class PasswordHasher(ABC):
    @abstractmethod
    def hash(self, password: str) -> str:
        "Return a one way has of the password"

    @abstractmethod
    def verify(self, password: str, hashed: str) -> bool:
        "Return True if the password matches the hashed value"

class TokenIssuer(ABC):
    @abstractmethod
    def issue(self, user: UserAccount) -> tuple[str, datetime]:
        """Return a signed access token for the user and when it expires."""
