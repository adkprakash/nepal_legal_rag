from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


class SigninCommand(BaseModel):
    model_config = ConfigDict(frozen=True)

    email: EmailStr
    # No min length here: a too-short password is just a wrong password (401, not 422)
    password: SecretStr = Field(max_length=128)

class SigninResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user_id: str
    
