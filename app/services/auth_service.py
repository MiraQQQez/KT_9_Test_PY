"""
Сервис аутентификации и авторизации
Реализует логику работы с JWT токенами и паролями
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext


class AuthService:
    """Класс для работы с аутентификацией пользователей"""
    
    # Секретный ключ для подписи JWT токенов (в продакшене должен быть в переменных окружения)
    SECRET_KEY = "your-secret-key-here-change-in-production-123456789"
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    
    def __init__(self):
        """Инициализация контекста для хеширования паролей"""
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Проверка соответствия пароля хешу
        
        Args:
            plain_password: Пароль в открытом виде
            hashed_password: Хешированный пароль
            
        Returns:
            True если пароль совпадает, иначе False
        """
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """
        Хеширование пароля
        
        Args:
            password: Пароль в открытом виде
            
        Returns:
            Хешированный пароль
        """
        return self.pwd_context.hash(password)
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Создание JWT токена доступа
        
        Args:
            data: Данные для включения в токен
            expires_delta: Время жизни токена
            
        Returns:
            JWT токен в виде строки
        """
        to_encode = data.copy()
        
        # Устанавливаем время истечения токена
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        
        # Кодируем токен
        encoded_jwt = jwt.encode(to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM)
        return encoded_jwt
    
    def decode_access_token(self, token: str) -> Optional[str]:
        """
        Декодирование JWT токена и извлечение username
        
        Args:
            token: JWT токен
            
        Returns:
            Username из токена или None если токен невалидный
        """
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=[self.ALGORITHM])
            username: str = payload.get("sub")
            return username
        except JWTError:
            return None
