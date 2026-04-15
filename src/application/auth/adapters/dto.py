from typing import Literal, List

from pydantic import BaseModel, EmailStr, constr

from domain.user.enum import PlatformRoleEnum

class AuthRegistrationData(BaseModel):
    username: constr(min_length=3, max_length=50)
    hashed_password: constr(min_length=8)
    email: EmailStr
    platform_role: List[Literal[PlatformRoleEnum.RECRUITER, PlatformRoleEnum.DEVELOPER_USER]]