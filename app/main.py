"""
Главный файл FastAPI приложения
Инициализирует приложение и подключает роутеры
"""
from fastapi import FastAPI
from app.routers import auth_router, profile_router


# Создаем экземпляр FastAPI приложения
app = FastAPI(
    title="User Management API",
    description="API для управления пользователями с аутентификацией",
    version="1.0.0"
)


# Подключаем роутеры
app.include_router(auth_router.router)
app.include_router(profile_router.router)


@app.get("/")
async def root():
    """
    Корневой эндпоинт для проверки работы API
    
    Returns:
        Приветственное сообщение
    """
    return {
        "message": "User Management API",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Эндпоинт для проверки здоровья приложения
    
    Returns:
        Статус приложения
    """
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    # Запуск сервера для разработки
    uvicorn.run(app, host="0.0.0.0", port=8000)
