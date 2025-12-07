"""
Тесты для функционала аутентификации
Проверка регистрации и входа пользователей
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(async_client: AsyncClient, test_user_data):
    """
    Тест успешной регистрации нового пользователя
    
    Проверяет:
    - Статус код 201 (Created)
    - Наличие токена доступа в ответе
    - Тип токена bearer
    """
    # Отправляем POST-запрос для регистрации
    response = await async_client.post("/api/register", json=test_user_data)
    
    # Проверяем статус ответа
    assert response.status_code == 201, f"Ожидался статус 201, получен {response.status_code}"
    
    # Проверяем наличие токена в ответе
    response_data = response.json()
    assert "access_token" in response_data, "Токен доступа отсутствует в ответе"
    assert response_data["access_token"] != "", "Токен доступа пустой"
    assert response_data["token_type"] == "bearer", "Неверный тип токена"


@pytest.mark.asyncio
async def test_register_duplicate_user(async_client: AsyncClient, test_user_data):
    """
    Тест регистрации пользователя с существующим username
    
    Проверяет:
    - Первая регистрация успешна
    - Повторная регистрация возвращает ошибку 400
    """
    # Первая регистрация - успешна
    response1 = await async_client.post("/api/register", json=test_user_data)
    assert response1.status_code == 201, "Первая регистрация должна быть успешной"
    
    # Вторая регистрация с тем же username - ошибка
    response2 = await async_client.post("/api/register", json=test_user_data)
    assert response2.status_code == 400, f"Ожидался статус 400, получен {response2.status_code}"
    assert "уже существует" in response2.json()["detail"].lower(), "Неверное сообщение об ошибке"


@pytest.mark.asyncio
async def test_register_invalid_email(async_client: AsyncClient, test_user_data):
    """
    Тест регистрации с невалидным email
    
    Проверяет:
    - Возвращается ошибка валидации (422)
    """
    invalid_data = test_user_data.copy()
    invalid_data["email"] = "invalid-email"
    
    response = await async_client.post("/api/register", json=invalid_data)
    assert response.status_code == 422, f"Ожидался статус 422, получен {response.status_code}"


@pytest.mark.asyncio
async def test_register_short_password(async_client: AsyncClient, test_user_data):
    """
    Тест регистрации с коротким паролем (менее 6 символов)
    
    Проверяет:
    - Возвращается ошибка валидации (422)
    """
    invalid_data = test_user_data.copy()
    invalid_data["password"] = "123"
    
    response = await async_client.post("/api/register", json=invalid_data)
    assert response.status_code == 422, f"Ожидался статус 422, получен {response.status_code}"


@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient, registered_user):
    """
    Тест успешного входа зарегистрированного пользователя
    
    Проверяет:
    - Статус код 200 (OK)
    - Наличие токена доступа в ответе
    """
    user_data, _ = registered_user
    
    # Данные для входа
    login_data = {
        "username": user_data["username"],
        "password": user_data["password"]
    }
    
    # Отправляем POST-запрос для входа
    response = await async_client.post("/api/login", json=login_data)
    
    # Проверяем статус ответа
    assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
    
    # Проверяем наличие токена в ответе
    response_data = response.json()
    assert "access_token" in response_data, "Токен доступа отсутствует в ответе"
    assert response_data["access_token"] != "", "Токен доступа пустой"


@pytest.mark.asyncio
async def test_login_wrong_password(async_client: AsyncClient, registered_user):
    """
    Тест входа с неверным паролем
    
    Проверяет:
    - Возвращается ошибка 401 (Unauthorized)
    """
    user_data, _ = registered_user
    
    # Данные для входа с неверным паролем
    login_data = {
        "username": user_data["username"],
        "password": "wrongpassword"
    }
    
    response = await async_client.post("/api/login", json=login_data)
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


@pytest.mark.asyncio
async def test_login_nonexistent_user(async_client: AsyncClient):
    """
    Тест входа несуществующего пользователя
    
    Проверяет:
    - Возвращается ошибка 401 (Unauthorized)
    """
    login_data = {
        "username": "nonexistentuser",
        "password": "somepassword"
    }
    
    response = await async_client.post("/api/login", json=login_data)
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


@pytest.mark.asyncio
async def test_login_empty_credentials(async_client: AsyncClient):
    """
    Тест входа с пустыми учетными данными
    
    Проверяет:
    - Возвращается ошибка валидации (422)
    """
    login_data = {
        "username": "",
        "password": ""
    }
    
    response = await async_client.post("/api/login", json=login_data)
    assert response.status_code == 422, f"Ожидался статус 422, получен {response.status_code}"
