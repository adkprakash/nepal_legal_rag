from datetime import datetime, timezone

from app.domain.dtos.signin_dto import SigninCommand, SigninResult
from app.domain.gateways import PasswordHasher, TokenIssuer
from app.domain.repositories import UserRepository
from app.domain.services.signin_service import InvalidCredentialsError, SigninService


class SigninServiceImpl(SigninService):
    def __init__(
        self, users: UserRepository, password_hasher: PasswordHasher, token_issuer: TokenIssuer
    ) -> None:
        self.user_repository = users
        self.password_hasher = password_hasher
        self.token_issuer = token_issuer
        self._dummy_hash = password_hasher.hash("dummy-password-for-timing")

    def signin(self, command: SigninCommand) -> SigninResult:
        password = command.password.get_secret_value()
        user = self.user_repository.find_by_email(command.email.lower())

        if user is None:
            self.password_hasher.verify(password, self._dummy_hash)
            raise InvalidCredentialsError()

        if not self.password_hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError()

        if not user.is_active:
            raise InvalidCredentialsError()

        token, expires_at = self.token_issuer.issue(user)
        expires_in = int((expires_at - datetime.now(timezone.utc)).total_seconds())

        return SigninResult(access_token=token, expires_in=expires_in, user_id=user.user_id)
