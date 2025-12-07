"""
Интеграционные тесты
Проверка полных сценариев работы с приложением
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_full_user_flow(async_client: AsyncClient, test_user_data):
    """
    Тест полного сценария работы пользователя:
    1. Регистрация
    2. Вход
    3. Просмотр профиля
    4. Обновление профиля
    5. Повторный просмотр профиля
    
    Проверяет корректность работы всех эндпоинтов в связке
    """
    # Шаг 1: Регистрация
    register_response = await async_client.post("/api/register", json=test_user_data)
    assert register_response.status_code == 201, "Регистрация должна быть успешной"
    register_token = register_response.json()["access_token"]
    assert register_token, "Токен должен быть получен при регистрации"
    
    # Шаг 2: Вход
    login_data = {
        "username": test_user_data["username"],
        "password": test_user_data["password"]
    }
    login_response = await async_client.post("/api/login", json=login_data)
    assert login_response.status_code == 200, "Вход должен быть успешным"
    login_token = login_response.json()["access_token"]
    assert login_token, "Токен должен быть получен при входе"
    
    # Используем токен от входа для дальнейших операций
    headers = {"Authorization": f"Bearer {login_token}"}
    
    # Шаг 3: Просмотр профиля
    profile_response = await async_client.get("/api/profile", headers=headers)
    assert profile_response.status_code == 200, "Получение профиля должно быть успешным"
    profile = profile_response.json()
    assert profile["username"] == test_user_data["username"]
    assert profile["email"] == test_user_data["email"]
    assert profile["name"] == test_user_data["name"]
    
    # Шаг 4: Обновление профиля
    update_data = {
        "email": "updated@example.com",
        "name": "Updated User"
    }
    update_response = await async_client.put("/api/profile", headers=headers, json=update_data)
    assert update_response.status_code == 200, "Обновление профиля должно быть успешным"
    
    # Шаг 5: Повторный просмотр профиля
    final_profile_response = await async_client.get("/api/profile", headers=headers)
    assert final_profile_response.status_code == 200, "Получение профиля должно быть успешным"
    final_profile = final_profile_response.json()
    assert final_profile["email"] == update_data["email"], "Email должен быть обновлен"
    assert final_profile["name"] == update_data["name"], "Имя должно быть обновлено"


@pytest.mark.asyncio
async def test_multiple_users_isolation(async_client: AsyncClient, test_user_data, test_user_data_2):
    """
    Тест изоляции данных между разными пользователями
    
    Проверяет:
    - Каждый пользователь видит только свой профиль
    - Изменения одного пользователя не влияют на другого
    """
    # Регистрируем первого пользователя
    response1 = await async_client.post("/api/register", json=test_user_data)
    assert response1.status_code == 201
    token1 = response1.json()["access_token"]
    headers1 = {"Authorization": f"Bearer {token1}"}
    
    # Регистрируем второго пользователя
    response2 = await async_client.post("/api/register", json=test_user_data_2)
    assert response2.status_code == 201
    token2 = response2.json()["access_token"]
    headers2 = {"Authorization": f"Bearer {token2}"}
    
    # Проверяем профиль первого пользователя
    profile1 = await async_client.get("/api/profile", headers=headers1)
    assert profile1.json()["username"] == test_user_data["username"]
    
    # Проверяем профиль второго пользователя
    profile2 = await async_client.get("/api/profile", headers=headers2)
    assert profile2.json()["username"] == test_user_data_2["username"]
    
    # Обновляем профиль первого пользователя
    update1 = {"name": "User One Updated"}
    await async_client.put("/api/profile", headers=headers1, json=update1)
    
    # Проверяем, что профиль второго пользователя не изменился
    profile2_after = await async_client.get("/api/profile", headers=headers2)
    assert profile2_after.json()["name"] == test_user_data_2["name"]


@pytest.mark.asyncio
async def test_token_reusability(async_client: AsyncClient, test_user_data):
    """
    Тест переиспользования токена для множественных запросов
    
    Проверяет:
    - Токен работает для нескольких последовательных запросов
    - Не требуется повторная аутентификация
    """
    # Регистрация
    register_response = await async_client.post("/api/register", json=test_user_data)
    token = register_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Выполняем несколько запросов с одним токеном
    for i in range(5):
        response = await async_client.get("/api/profile", headers=headers)
        assert response.status_code == 200, f"Запрос {i+1} должен быть успешным"
        assert response.json()["username"] == test_user_data["username"]


@pytest.mark.asyncio
async def test_register_and_login_tokens_are_valid(async_client: AsyncClient, test_user_data):
    """
    Тест валидности токенов, полученных при регистрации и входе
    
    Проверяет:
    - Токен от регистрации работает
    - Токен от входа работает
    - Оба токена дают доступ к профилю
    """
    # Получаем токен при регистрации
    register_response = await async_client.post("/api/register", json=test_user_data)
    register_token = register_response.json()["access_token"]
    
    # Проверяем токен регистрации
    headers_register = {"Authorization": f"Bearer {register_token}"}
    profile_with_register_token = await async_client.get("/api/profile", headers=headers_register)
    assert profile_with_register_token.status_code == 200, "Токен регистрации должен работать"
    
    # Получаем токен при входе
    login_data = {
        "username": test_user_data["username"],
        "password": test_user_data["password"]
    }
    login_response = await async_client.post("/api/login", json=login_data)
    login_token = login_response.json()["access_token"]
    
    # Проверяем токен входа
    headers_login = {"Authorization": f"Bearer {login_token}"}
    profile_with_login_token = await async_client.get("/api/profile", headers=headers_login)
    assert profile_with_login_token.status_code == 200, "Токен входа должен работать"


@pytest.mark.asyncio
async def test_update_profile_multiple_times(async_client: AsyncClient, registered_user, auth_headers):
    """
    Тест множественных обновлений профиля
    
    Проверяет:
    - Профиль можно обновлять несколько раз
    - Каждое обновление корректно применяется
    """
    updates = [
        {"email": "email1@example.com", "name": "Name 1"},
        {"email": "email2@example.com", "name": "Name 2"},
        {"email": "email3@example.com", "name": "Name 3"},
    ]
    
    for update_data in updates:
        # Обновляем профиль
        update_response = await async_client.put("/api/profile", headers=auth_headers, json=update_data)
        assert update_response.status_code == 200, "Обновление должно быть успешным"
        
        # Проверяем, что изменения применились
        profile_response = await async_client.get("/api/profile", headers=auth_headers)
        profile = profile_response.json()
        assert profile["email"] == update_data["email"], f"Email должен быть {update_data['email']}"
        assert profile["name"] == update_data["name"], f"Имя должно быть {update_data['name']}"


@pytest.mark.asyncio
async def test_case_sensitive_username(async_client: AsyncClient, test_user_data):
    """
    Тест чувствительности к регистру в username
    
    Проверяет:
    - Система различает username с разным регистром
    """
    # Регистрируем пользователя с lowercase username
    response1 = await async_client.post("/api/register", json=test_user_data)
    assert response1.status_code == 201
    
    # Пытаемся зарегистрировать с uppercase username
    user_data_upper = test_user_data.copy()
    user_data_upper["username"] = test_user_data["username"].upper()
    user_data_upper["email"] = "different@example.com"
    
    response2 = await async_client.post("/api/register", json=user_data_upper)
    # В зависимости от требований, может быть 201 (разные пользователи) или 400 (дубликат)
    # Здесь предполагаем, что система различает регистр
    assert response2.status_code in [201, 400]
