from datetime import datetime, timedelta, timezone

import jwt

from app.domain.entities.user_account import UserAccount
from app.domain.gateways import TokenIssuer


class JwtTokenIssuer(TokenIssuer):
    def __init__(self, secret_key: str, algorithm: str, expire_minutes: int) -> None:
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expire_minutes = expire_minutes

    def issue(self, user: UserAccount) -> tuple[str, datetime]:
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=self.expire_minutes)

        payload = {
            "sub": user.user_id,
            "role": user.role,
            "iat": now,
            "exp": expires_at,
        }
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token, expires_at
