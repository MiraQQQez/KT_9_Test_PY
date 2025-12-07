"""
Модели данных для пользователя
Используем Pydantic для валидации данных
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserBase(BaseModel):
    """Базовая модель пользователя с общими полями"""
    username: str = Field(..., min_length=3, max_length=50, description="Имя пользователя")
    email: EmailStr = Field(..., description="Email пользователя")
    name: str = Field(..., min_length=1, max_length=100, description="Полное имя")


class UserRegister(UserBase):
    """Модель для регистрации нового пользователя"""
    password: str = Field(..., min_length=6, max_length=100, description="Пароль")


class UserLogin(BaseModel):
    """Модель для входа пользователя в систему"""
    username: str = Field(..., description="Имя пользователя")
    password: str = Field(..., description="Пароль")


class UserProfile(UserBase):
    """Модель профиля пользователя (без пароля)"""
    pass


class UserUpdate(BaseModel):
    """Модель для обновления профиля пользователя"""
    email: Optional[EmailStr] = Field(None, description="Новый email")
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Новое имя")


class Token(BaseModel):
    """Модель токена доступа"""
    access_token: str = Field(..., description="JWT токен доступа")
    token_type: str = Field(default="bearer", description="Тип токена")


class UserInDB(UserBase):
    """Модель пользователя в базе данных (с хешированным паролем)"""
    hashed_password: str = Field(..., description="Хешированный пароль")
