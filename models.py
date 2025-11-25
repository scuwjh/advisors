from datetime import datetime, date
from enum import Enum
from typing import Optional, List

from sqlalchemy import (
    Column, BigInteger, Integer, String, Date, DateTime, Text, 
    Boolean, DECIMAL, ForeignKey, Enum as SAEnum, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Gender(str, Enum):
    male = "male"
    female = "female"
    unspecified = "unspecified"

class AdvisorStatus(str, Enum):
    in_service = "in_service"
    out_of_service = "out_of_service"

class ServiceType(str, Enum):
    text = "text"
    audio = "audio"
    video = "video"
    chat = "chat"

class User(Base):
    __tablename__ = "users"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(32), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(64), nullable=False)
    gender = Column(SAEnum(Gender), default=Gender.unspecified, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    bio = Column(String(200), nullable=True)
    avatar_url = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_advisor = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    advisor = relationship("Advisor", back_populates="user", uselist=False)

class Advisor(Base):
    __tablename__ = "advisors"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False, unique=True)
    display_name = Column(String(64), nullable=False)
    headline = Column(String(128), nullable=True)
    about_me = Column(Text, nullable=True)
    work_experience_years = Column(Integer, default=0, nullable=False)
    readings_count = Column(Integer, default=0, nullable=False)
    rating = Column(DECIMAL(3, 2), default=0.00, nullable=False)
    response_time_hours = Column(DECIMAL(5, 2), default=0.00, nullable=False)
    on_time_rate = Column(DECIMAL(5, 2), default=0.00, nullable=False)
    accuracy_rate = Column(DECIMAL(5, 2), default=0.00, nullable=False)
    status = Column(SAEnum(AdvisorStatus), default=AdvisorStatus.out_of_service, nullable=False)
    avatar_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    user = relationship("User", back_populates="advisor")
    services = relationship("AdvisorService", back_populates="advisor", cascade="all, delete-orphan")

class AdvisorService(Base):
    __tablename__ = "advisor_services"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    advisor_id = Column(BigInteger, ForeignKey("advisors.id"), nullable=False)
    service_type = Column(SAEnum(ServiceType), nullable=False)
    is_enabled = Column(Boolean, default=False, nullable=False)
    price_cents = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    advisor = relationship("Advisor", back_populates="services")
    
    __table_args__ = (
        UniqueConstraint("service_type", "advisor_id", name="uq_service_type_advisor"),
    )