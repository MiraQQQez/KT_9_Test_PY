"""
Сервис для работы с пользователями
Реализует бизнес-логику управления пользователями
"""
from typing import Optional, Dict
from app.models.user import UserInDB, UserRegister, UserProfile, UserUpdate
from app.services.auth_service import AuthService


class UserService:
    """Класс для управления пользователями"""
    
    def __init__(self):
        """Инициализация сервиса с in-memory хранилищем и сервисом аутентификации"""
        # In-memory база данных (в продакшене использовать реальную БД)
        self.users_db: Dict[str, UserInDB] = {}
        self.auth_service = AuthService()
    
    def get_user(self, username: str) -> Optional[UserInDB]:
        """
        Получение пользователя по username
        
        Args:
            username: Имя пользователя
            
        Returns:
            Объект пользователя или None если не найден
        """
        return self.users_db.get(username)
    
    def create_user(self, user_data: UserRegister) -> UserInDB:
        """
        Создание нового пользователя
        
        Args:
            user_data: Данные для регистрации
            
        Returns:
            Созданный пользователь
            
        Raises:
            ValueError: Если пользователь уже существует
        """
        # Проверка существования пользователя
        if user_data.username in self.users_db:
            raise ValueError(f"Пользователь {user_data.username} уже существует")
        
        # Хеширование пароля
        hashed_password = self.auth_service.get_password_hash(user_data.password)
        
        # Создание пользователя в БД
        user_in_db = UserInDB(
            username=user_data.username,
            email=user_data.email,
            name=user_data.name,
            hashed_password=hashed_password
        )
        
        self.users_db[user_data.username] = user_in_db
        return user_in_db
    
    def authenticate_user(self, username: str, password: str) -> Optional[UserInDB]:
        """
        Аутентификация пользователя
        
        Args:
            username: Имя пользователя
            password: Пароль
            
        Returns:
            Объект пользователя если аутентификация успешна, иначе None
        """
        user = self.get_user(username)
        if not user:
            return None
        
        if not self.auth_service.verify_password(password, user.hashed_password):
            return None
        
        return user
    
    def get_user_profile(self, username: str) -> Optional[UserProfile]:
        """
        Получение профиля пользователя
        
        Args:
            username: Имя пользователя
            
        Returns:
            Профиль пользователя или None
        """
        user = self.get_user(username)
        if not user:
            return None
        
        return UserProfile(
            username=user.username,
            email=user.email,
            name=user.name
        )
    
    def update_user_profile(self, username: str, update_data: UserUpdate) -> Optional[UserProfile]:
        """
        Обновление профиля пользователя
        
        Args:
            username: Имя пользователя
            update_data: Данные для обновления
            
        Returns:
            Обновленный профиль или None если пользователь не найден
        """
        user = self.get_user(username)
        if not user:
            return None
        
        # Обновляем только переданные поля
        if update_data.email is not None:
            user.email = update_data.email
        if update_data.name is not None:
            user.name = update_data.name
        
        # Сохраняем изменения
        self.users_db[username] = user
        
        return UserProfile(
            username=user.username,
            email=user.email,
            name=user.name
        )
