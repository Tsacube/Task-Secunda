#!/usr/bin/env python3
"""
Скрипт для запуска приложения Справочник организаций API
"""

import uvicorn
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

if __name__ == "__main__":
    # Получаем конфигурацию из переменных окружения
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"Запуск приложения на {host}:{port}")
    print(f"Режим отладки: {debug}")
    print(f"Документация: http://{host}:{port}/docs")
    print(f"ReDoc: http://{host}:{port}/redoc")
    
    # Запускаем приложение
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
