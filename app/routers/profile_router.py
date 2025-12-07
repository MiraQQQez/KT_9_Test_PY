"""
Роутер для работы с профилем пользователя
Обрабатывает запросы просмотра и редактирования профиля
"""
from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import Optional
from app.models.user import UserProfile, UserUpdate
from app.services.user_service import UserService
from app.services.auth_service import AuthService


# Создаем роутер для API профиля
router = APIRouter(prefix="/api", tags=["profile"])

# Создаем экземпляры сервисов
user_service = UserService()
auth_service = AuthService()


async def get_current_user(authorization: Optional[str] = Header(None)) -> str:
    """
    Dependency для получения текущего пользователя из токена
    
    Args:
        authorization: Заголовок Authorization с Bearer токеном
        
    Returns:
        Username текущего пользователя
        
    Raises:
        HTTPException: Если токен отсутствует или невалидный
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Отсутствует токен авторизации",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Извлекаем токен из заголовка "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError("Неверная схема авторизации")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный формат токена",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Декодируем токен
    username = auth_service.decode_access_token(token)
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный или истекший токен",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return username


@router.get("/profile", response_model=UserProfile)
async def get_profile(current_user: str = Depends(get_current_user)):
    """
    Получение профиля текущего пользователя
    
    Args:
        current_user: Username из токена (получается через dependency)
        
    Returns:
        Профиль пользователя
        
    Raises:
        HTTPException: Если пользователь не найден
    """
    profile = user_service.get_user_profile(current_user)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return profile


@router.put("/profile", response_model=UserProfile)
async def update_profile(
    update_data: UserUpdate,
    current_user: str = Depends(get_current_user)
):
    """
    Обновление профиля текущего пользователя
    
    Args:
        update_data: Данные для обновления
        current_user: Username из токена (получается через dependency)
        
    Returns:
        Обновленный профиль пользователя
        
    Raises:
        HTTPException: Если пользователь не найден
    """
    updated_profile = user_service.update_user_profile(current_user, update_data)
    
    if not updated_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    return updated_profile
