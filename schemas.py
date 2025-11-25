from datetime import datetime, date
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, EmailStr

from models import Gender, AdvisorStatus, ServiceType

def to_camel(s: str) -> str:
    """将蛇形命名转换为驼峰命名"""
    parts = s.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])

class CamelModel(BaseModel):
    """基础模型，自动将字段名转换为驼峰命名"""
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        alias_generator=to_camel
    )

# 用户相关模型
class UserRegisterIn(BaseModel):
    email: EmailStr
    password: str
    name: str
    phone: Optional[str] = None

class UserLoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(CamelModel):
    accessToken: str
    tokenType: str = "bearer"

class UserOut(CamelModel):
    id: int
    email: str
    phone: Optional[str] = None
    name: str
    gender: Gender
    dateOfBirth: Optional[date] = None
    bio: Optional[str] = None
    avatarUrl: Optional[str] = None
    isAdvisor: bool
    createdAt: datetime
    updatedAt: datetime

class UserUpdateIn(BaseModel):
    name: Optional[str] = None
    gender: Optional[Gender] = None
    dateOfBirth: Optional[date] = None
    bio: Optional[str] = None
    avatarUrl: Optional[str] = None

# 顾问服务模型
class AdvisorServiceIn(BaseModel):
    serviceType: ServiceType
    isEnabled: bool
    priceCents: int

class AdvisorServiceOut(CamelModel):
    serviceType: ServiceType
    isEnabled: bool
    priceCents: int

# 顾问相关模型
class AdvisorRegisterIn(BaseModel):
    displayName: str
    headline: Optional[str] = None
    aboutMe: Optional[str] = None
    workExperienceYears: Optional[int] = 0
    services: Optional[List[AdvisorServiceIn]] = None

class AdvisorOut(CamelModel):
    id: int
    userId: int
    displayName: str
    headline: Optional[str] = None
    aboutMe: Optional[str] = None
    workExperienceYears: int
    readingsCount: int
    rating: float
    responseTimeHours: float
    onTimeRate: float
    accuracyRate: float
    status: AdvisorStatus
    avatarUrl: Optional[str] = None
    services: List[AdvisorServiceOut]
    createdAt: datetime
    updatedAt: datetime

class AdvisorUpdateIn(BaseModel):
    displayName: Optional[str] = None
    headline: Optional[str] = None
    aboutMe: Optional[str] = None
    workExperienceYears: Optional[int] = None
    status: Optional[AdvisorStatus] = None
    avatarUrl: Optional[str] = None
    services: Optional[List[AdvisorServiceIn]] = None

# 顾问列表查询参数
class AdvisorListQuery(BaseModel):
    page: int = 1
    pageSize: int = 20
    serviceType: Optional[ServiceType] = None
    keyword: Optional[str] = None
    status: Optional[AdvisorStatus] = None