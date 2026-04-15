from abc import ABC, abstractmethod

from application.auth.adapters import AuthRegistrationData

class IUserServiceAdapter(ABC):

    @abstractmethod
    async def register_new_user(self, data: AuthRegistrationData) -> str:
        pass