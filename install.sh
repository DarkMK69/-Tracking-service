#!/bin/bash
# Steam Download Monitor - Скрипт установки для Linux/macOS

echo ""
echo "================================================================================"
echo " STEAM DOWNLOAD MONITOR - Установка для Linux/macOS"
echo "================================================================================"
echo ""

# Проверка Python
echo "[1/3] Проверка Python..."
if ! command -v python3 &> /dev/null; then
    echo ""
    echo "ERROR: Python 3 не найден или не установлен!"
    echo ""
    echo "Установите Python 3.7 или выше:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip"
    echo "  macOS: brew install python3"
    echo "  Fedora: sudo dnf install python3 python3-pip"
    echo ""
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "✓ Найден: $PYTHON_VERSION"
echo ""

# Установка зависимостей
echo "[2/3] Установка зависимостей (psutil)..."

# Проверяем есть ли pip
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 не найден!"
    exit 1
fi

pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Не удалось установить зависимости!"
    echo ""
    exit 1
fi
echo "✓ Зависимости установлены успешно"
echo ""

# Проверка установки
echo "[3/3] Проверка установки..."
python3 -c "import psutil; print('✓ psutil ' + psutil.__version__)" 
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Проверка не прошла!"
    echo ""
    exit 1
fi
echo ""

echo "================================================================================"
echo " УСТАНОВКА ЗАВЕРШЕНА УСПЕШНО!"
echo "================================================================================"
echo ""
echo "Для запуска скрипта:"
echo "  python3 steam_download_monitor.py"
echo ""
echo "Для запуска тестов:"
echo "  python3 test_steam_monitor.py"
echo ""
echo "Для получения помощи смотрите: README_STEAM_MONITOR.md"
echo ""
