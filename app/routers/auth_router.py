"""
Роутер для аутентификации
Обрабатывает запросы регистрации и входа
"""
from fastapi import APIRouter, HTTPException, status, Depends
from app.models.user import UserRegister, UserLogin, Token
from app.services.user_service import UserService
from app.services.auth_service import AuthService


# Создаем роутер для API аутентификации
router = APIRouter(prefix="/api", tags=["auth"])

# Создаем экземпляры сервисов (в продакшене использовать dependency injection)
user_service = UserService()
auth_service = AuthService()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    """
    Регистрация нового пользователя
    
    Args:
        user_data: Данные для регистрации
        
    Returns:
        Токен доступа для нового пользователя
        
    Raises:
        HTTPException: Если пользователь уже существует
    """
    try:
        # Создаем пользователя
        user = user_service.create_user(user_data)
        
        # Генерируем токен доступа
        access_token = auth_service.create_access_token(data={"sub": user.username})
        
        return Token(access_token=access_token, token_type="bearer")
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """
    Вход пользователя в систему
    
    Args:
        credentials: Учетные данные (username и password)
        
    Returns:
        Токен доступа
        
    Raises:
        HTTPException: Если учетные данные неверны
    """
    # Аутентификация пользователя
    user = user_service.authenticate_user(credentials.username, credentials.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Генерируем токен доступа
    access_token = auth_service.create_access_token(data={"sub": user.username})
    
    return Token(access_token=access_token, token_type="bearer")
