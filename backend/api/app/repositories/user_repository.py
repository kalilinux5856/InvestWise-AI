from app.models.user import User


class UserRepository:

    @staticmethod
    async def get_by_email(email: str) -> User | None:
        return await User.find_one(User.email == email)

    @staticmethod
    async def get_by_phone(phone_number: str) -> User | None:
        return await User.find_one(User.phone_number == phone_number)

    @staticmethod
    async def get_by_id(user_id: str) -> User | None:
        return await User.get(user_id)

    @staticmethod
    async def create(user: User) -> User:
        await user.insert()
        return user
