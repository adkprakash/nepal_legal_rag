from abc import ABC, abstractmethod

from app.domain.dtos.signin_dto import SigninCommand, SigninResult


class InvalidCredentialsError(Exception):
    """Raised when the email is unknown, the password is wrong, or the account is inactive."""


class SigninService(ABC):
    @abstractmethod
    def signin(self, command: SigninCommand) -> SigninResult:
        """Authenticate a user. Raises InvalidCredentialsError on any failure."""
        pass