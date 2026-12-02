from pymongo.collection import Collection
from pymongo.errors import DuplicateKeyError

from app.domain.entities.user_account import UserAccount
from app.domain.repositories import EmailAlreadyRegisteredError, UserRepository


class UserMongoRepository(UserRepository):
    def __init__(self, collection: Collection)-> None:
        self.collection = collection

    def create(self, user: UserAccount) -> None:
        try:
            self.collection.insert_one(user.model_dump())
        except DuplicateKeyError as exc:
            raise EmailAlreadyRegisteredError from exc
    
    def find_by_email(self, email: str) -> UserAccount | None:
        doc =self.collection.find_one({"email": email}, {"_id": 0})
        return UserAccount.model_validate(doc) if doc else None