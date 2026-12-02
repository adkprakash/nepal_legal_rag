from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.adapter.output.security.jwt_token_issuer import JwtTokenIssuer
from app.application.services.signin_service_impl import SigninServiceImpl
from app.application.services.signup_service_impl import SignupServiceImpl
from app.domain.dtos.signin_dto import SigninCommand
from app.domain.dtos.signup_dto import SignupCommand
from app.domain.entities.user_account import UserAccount
from app.domain.gateways import TokenIssuer
from app.domain.services.signin_service import InvalidCredentialsError
from tests.services.test_signup_service import FakePasswordHasher, FakeUserRepository

SECRET = "test-secret-key-that-is-at-least-32-chars"


class FakeTokenIssuer(TokenIssuer):
    def issue(self, user: UserAccount) -> tuple[str, datetime]:
        return f"token-for-{user.user_id}", datetime.now(timezone.utc) + timedelta(minutes=60)


def make_services() -> tuple[FakeUserRepository, SignupServiceImpl, SigninServiceImpl]:
    users = FakeUserRepository()
    hasher = FakePasswordHasher()
    signup = SignupServiceImpl(users=users, password_hasher=hasher)
    signin = SigninServiceImpl(users=users, password_hasher=hasher, token_issuer=FakeTokenIssuer())
    return users, signup, signin


def register(signup: SignupServiceImpl) -> str:
    result = signup.signup(
        SignupCommand(email="ram@example.com", full_name="Ram", password="horse-battery-staple")
    )
    return result.user_id


def test_signin_returns_token_for_correct_password_any_email_case() -> None:
    _, signup, signin = make_services()
    user_id = register(signup)

    result = signin.signin(SigninCommand(email="RAM@Example.com", password="horse-battery-staple"))

    assert result.user_id == user_id
    assert result.access_token == f"token-for-{user_id}"
    assert result.token_type == "bearer"
    assert 3500 < result.expires_in <= 3600


def test_signin_rejects_wrong_password() -> None:
    _, signup, signin = make_services()
    register(signup)

    with pytest.raises(InvalidCredentialsError):
        signin.signin(SigninCommand(email="ram@example.com", password="wrong-password"))


def test_signin_rejects_unknown_email() -> None:
    _, _, signin = make_services()

    with pytest.raises(InvalidCredentialsError):
        signin.signin(SigninCommand(email="nobody@example.com", password="horse-battery-staple"))


def test_signin_rejects_inactive_user() -> None:
    users, signup, signin = make_services()
    register(signup)
    users.users["ram@example.com"] = users.users["ram@example.com"].model_copy(
        update={"is_active": False}
    )

    with pytest.raises(InvalidCredentialsError):
        signin.signin(SigninCommand(email="ram@example.com", password="horse-battery-staple"))


def test_jwt_token_issuer_signs_subject_role_and_expiry() -> None:
    user = UserAccount(
        user_id="u-1",
        full_name="Ram",
        email="ram@example.com",
        password_hash="x",
        created_at=datetime.now(timezone.utc),
    )
    token, expires_at = JwtTokenIssuer(SECRET, "HS256", 15).issue(user)

    claims = jwt.decode(token, SECRET, algorithms=["HS256"])
    assert claims["sub"] == "u-1"
    assert claims["role"] == "user"
    assert claims["exp"] == int(expires_at.timestamp())
    with pytest.raises(jwt.InvalidSignatureError):
        jwt.decode(token, "a-different-secret-that-is-also-32-chars", algorithms=["HS256"])
