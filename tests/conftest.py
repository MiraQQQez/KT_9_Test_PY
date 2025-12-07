"""
Конфигурация pytest и общие фикстуры
Настройка тестового окружения и переиспользуемых компонентов
"""
import pytest
import asyncio
from typing import AsyncGenerator
from httpx import AsyncClient
from app.main import app


# URL для тестирования API
API_URL = "http://localhost:8000/api"


@pytest.fixture(scope="session")
def event_loop():
    """
    Фикстура для создания event loop на уровне сессии
    Необходима для асинхронных тестов
    
    Returns:
        Event loop для выполнения асинхронных операций
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """
    Фикстура для создания асинхронного HTTP клиента
    Используется для отправки запросов к API
    
    Yields:
        Асинхронный HTTP клиент
    """
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def test_user_data():
    """
    Фикстура с тестовыми данными пользователя
    
    Returns:
        Словарь с данными для регистрации тестового пользователя
    """
    return {
        "username": "testuser",
        "password": "testpass123",
        "email": "testuser@example.com",
        "name": "Test User"
    }


@pytest.fixture
def test_user_data_2():
    """
    Фикстура с альтернативными тестовыми данными пользователя
    Используется для тестирования множественных пользователей
    
    Returns:
        Словарь с данными для регистрации второго тестового пользователя
    """
    return {
        "username": "testuser2",
        "password": "testpass456",
        "email": "testuser2@example.com",
        "name": "Test User 2"
    }


@pytest.fixture
async def registered_user(async_client: AsyncClient, test_user_data):
    """
    Фикстура для создания зарегистрированного пользователя
    Автоматически регистрирует пользователя перед тестом
    
    Args:
        async_client: Асинхронный HTTP клиент
        test_user_data: Данные тестового пользователя
        
    Returns:
        Кортеж (данные пользователя, токен доступа)
    """
    # Регистрируем пользователя
    response = await async_client.post("/api/register", json=test_user_data)
    token = response.json()["access_token"]
    
    return test_user_data, token


@pytest.fixture
async def auth_headers(registered_user):
    """
    Фикстура для получения заголовков авторизации
    
    Args:
        registered_user: Зарегистрированный пользователь с токеном
        
    Returns:
        Словарь с заголовком Authorization
    """
    _, token = registered_user
    return {"Authorization": f"Bearer {token}"}
