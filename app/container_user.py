from pymongo import MongoClient

from app.adapter.output.persistence.mongodb.user_mongo_repository import UserMongoRepository
from app.adapter.output.security.argon2_password_hasher import Argon2PasswordHasher
from app.adapter.output.security.jwt_token_issuer import JwtTokenIssuer
from app.application.services.signin_service_impl import SigninServiceImpl
from app.application.services.signup_service_impl import SignupServiceImpl
from app.domain.services.signin_service import SigninService
from app.domain.services.signup_service import SignupService
from core.config import settings

mongo_client: MongoClient = MongoClient(settings.mongo_uri, tz_aware=True)
mongo_db = mongo_client[settings.mongo_db_name]

user_repository = UserMongoRepository(mongo_db["users"])
password_hasher = Argon2PasswordHasher()

signup_service: SignupService = SignupServiceImpl(
    users=user_repository,
    password_hasher=password_hasher,
)

signin_service: SigninService = SigninServiceImpl(
    users=user_repository,
    password_hasher=password_hasher,
    token_issuer=JwtTokenIssuer(
        secret_key=settings.require_jwt_secret_key(),
        algorithm=settings.jwt_algorithm,
        expire_minutes=settings.jwt_access_token_expire_minutes,
    ),
)


def get_signup_service() -> SignupService:
    return signup_service


def get_signin_service() -> SigninService:
    return signin_service