from application.users.services import UserService

from application.auth.adapters import IAuthUserServiceAdapter, AuthRegistrationData
from application.users.dto import UserCreatedDTO


class UserServiceACL(IAuthUserServiceAdapter):
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    async def register_new_user(self, data: AuthRegistrationData):
        new_user_dto = UserCreatedDTO(
            email=data.email,
            username=data.username,
            hashed_password=data.hashed_password,
            platform_role=data.platform_role
        )

        created_user = await self.user_service.add_user(new_user_dto)

        return created_user.id
