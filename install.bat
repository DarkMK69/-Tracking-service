@echo off
REM Steam Download Monitor - Скрипт установки для Windows

setlocal enabledelayedexpansion

echo.
echo ================================================================================
echo  STEAM DOWNLOAD MONITOR - Установка для Windows
echo ================================================================================
echo.

REM Проверка Python
echo [1/3] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Python не найден или не установлен!
    echo.
    echo Пожалуйста, установите Python 3.7 или выше:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✓ Найден: %PYTHON_VERSION%
echo.

REM Установка зависимостей
echo [2/3] Установка зависимостей (psutil)...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Не удалось установить зависимости!
    echo.
    pause
    exit /b 1
)
echo ✓ Зависимости установлены успешно
echo.

REM Проверка установки
echo [3/3] Проверка установки...
python -c "import psutil; print('✓ psutil ' + psutil.__version__)" 
if errorlevel 1 (
    echo.
    echo ERROR: Проверка не прошла!
    echo.
    pause
    exit /b 1
)
echo.

echo ================================================================================
echo  УСТАНОВКА ЗАВЕРШЕНА УСПЕШНО!
echo ================================================================================
echo.
echo Для запуска скрипта:
echo   python steam_download_monitor.py
echo.
echo Для запуска тестов:
echo   python test_steam_monitor.py
echo.
echo Для получения помощи смотрите: README_STEAM_MONITOR.md
echo.
pause
