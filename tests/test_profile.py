"""
Тесты для функционала профиля пользователя
Проверка просмотра и редактирования профиля
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_profile_success(async_client: AsyncClient, registered_user, auth_headers):
    """
    Тест успешного получения профиля пользователя
    
    Проверяет:
    - Статус код 200 (OK)
    - Корректность данных профиля
    - Отсутствие пароля в ответе
    """
    user_data, _ = registered_user
    
    # Отправляем GET-запрос для получения профиля
    response = await async_client.get("/api/profile", headers=auth_headers)
    
    # Проверяем статус ответа
    assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
    
    # Проверяем данные профиля
    profile_data = response.json()
    assert profile_data["username"] == user_data["username"], "Неверный username"
    assert profile_data["email"] == user_data["email"], "Неверный email"
    assert profile_data["name"] == user_data["name"], "Неверное имя"
    assert "password" not in profile_data, "Пароль не должен возвращаться в профиле"
    assert "hashed_password" not in profile_data, "Хеш пароля не должен возвращаться"


@pytest.mark.asyncio
async def test_get_profile_without_auth(async_client: AsyncClient):
    """
    Тест получения профиля без авторизации
    
    Проверяет:
    - Возвращается ошибка 401 (Unauthorized)
    """
    response = await async_client.get("/api/profile")
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


@pytest.mark.asyncio
async def test_get_profile_invalid_token(async_client: AsyncClient):
    """
    Тест получения профиля с невалидным токеном
    
    Проверяет:
    - Возвращается ошибка 401 (Unauthorized)
    """
    invalid_headers = {"Authorization": "Bearer invalid_token_here"}
    response = await async_client.get("/api/profile", headers=invalid_headers)
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


@pytest.mark.asyncio
async def test_get_profile_malformed_auth_header(async_client: AsyncClient):
    """
    Тест получения профиля с неправильным форматом заголовка авторизации
    
    Проверяет:
    - Возвращается ошибка 401 (Unauthorized)
    """
    malformed_headers = {"Authorization": "InvalidFormat token123"}
    response = await async_client.get("/api/profile", headers=malformed_headers)
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


@pytest.mark.asyncio
async def test_update_profile_success(async_client: AsyncClient, registered_user, auth_headers):
    """
    Тест успешного обновления профиля пользователя
    
    Проверяет:
    - Статус код 200 (OK)
    - Обновление данных профиля
    - Сохранение username (не изменяется)
    """
    user_data, _ = registered_user
    
    # Данные для обновления профиля
    update_data = {
        "email": "newemail@example.com",
        "name": "Updated Name"
    }
    
    # Отправляем PUT-запрос для обновления профиля
    response = await async_client.put("/api/profile", headers=auth_headers, json=update_data)
    
    # Проверяем статус ответа
    assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
    
    # Проверяем обновленные данные
    updated_profile = response.json()
    assert updated_profile["username"] == user_data["username"], "Username не должен изменяться"
    assert updated_profile["email"] == update_data["email"], "Email не обновлен"
    assert updated_profile["name"] == update_data["name"], "Имя не обновлено"


@pytest.mark.asyncio
async def test_update_profile_partial(async_client: AsyncClient, registered_user, auth_headers):
    """
    Тест частичного обновления профиля (только email)
    
    Проверяет:
    - Обновляется только указанное поле
    - Остальные поля остаются без изменений
    """
    user_data, _ = registered_user
    
    # Обновляем только email
    update_data = {
        "email": "partialemail@example.com"
    }
    
    response = await async_client.put("/api/profile", headers=auth_headers, json=update_data)
    
    assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
    
    updated_profile = response.json()
    assert updated_profile["email"] == update_data["email"], "Email не обновлен"
    assert updated_profile["name"] == user_data["name"], "Имя не должно изменяться"


@pytest.mark.asyncio
async def test_update_profile_without_auth(async_client: AsyncClient):
    """
    Тест обновления профиля без авторизации
    
    Проверяет:
    - Возвращается ошибка 401 (Unauthorized)
    """
    update_data = {
        "email": "newemail@example.com",
        "name": "New Name"
    }
    
    response = await async_client.put("/api/profile", json=update_data)
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


@pytest.mark.asyncio
async def test_update_profile_invalid_email(async_client: AsyncClient, auth_headers):
    """
    Тест обновления профиля с невалидным email
    
    Проверяет:
    - Возвращается ошибка валидации (422)
    """
    update_data = {
        "email": "invalid-email-format"
    }
    
    response = await async_client.put("/api/profile", headers=auth_headers, json=update_data)
    assert response.status_code == 422, f"Ожидался статус 422, получен {response.status_code}"


@pytest.mark.asyncio
async def test_update_profile_empty_name(async_client: AsyncClient, auth_headers):
    """
    Тест обновления профиля с пустым именем
    
    Проверяет:
    - Возвращается ошибка валидации (422)
    """
    update_data = {
        "name": ""
    }
    
    response = await async_client.put("/api/profile", headers=auth_headers, json=update_data)
    assert response.status_code == 422, f"Ожидался статус 422, получен {response.status_code}"


@pytest.mark.asyncio
async def test_profile_persistence(async_client: AsyncClient, registered_user, auth_headers):
    """
    Тест сохранения изменений профиля
    
    Проверяет:
    - Изменения сохраняются между запросами
    - GET после PUT возвращает обновленные данные
    """
    # Обновляем профиль
    update_data = {
        "email": "persistent@example.com",
        "name": "Persistent Name"
    }
    
    update_response = await async_client.put("/api/profile", headers=auth_headers, json=update_data)
    assert update_response.status_code == 200, "Обновление должно быть успешным"
    
    # Получаем профиль снова
    get_response = await async_client.get("/api/profile", headers=auth_headers)
    assert get_response.status_code == 200, "Получение профиля должно быть успешным"
    
    # Проверяем, что данные сохранились
    profile = get_response.json()
    assert profile["email"] == update_data["email"], "Email не сохранился"
    assert profile["name"] == update_data["name"], "Имя не сохранилось"
