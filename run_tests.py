"""
Скрипт для запуска тестов
Запускает pytest с различными опциями
"""
import sys
import pytest

if __name__ == "__main__":
    # Аргументы для pytest
    args = [
        "-v",                    # Подробный вывод
        "--tb=short",            # Короткий traceback
        "--color=yes",           # Цветной вывод
        "tests/"                 # Директория с тестами
    ]
    
    # Если переданы дополнительные аргументы, используем их
    if len(sys.argv) > 1:
        args = sys.argv[1:]
    
    # Запуск pytest
    exit_code = pytest.main(args)
    sys.exit(exit_code)
