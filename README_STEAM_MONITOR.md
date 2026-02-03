# Steam Download Monitor - Руководство

Полнофункциональный Python скрипт для мониторинга скорости загрузки игр в Steam.

## 📋 Содержание

1. [Файлы](#файлы)
2. [Требования](#требования)
3. [Установка](#установка)
4. [Использование](#использование)
5. [Примеры вывода](#примеры-вывода)
6. [Структура кода](#структура-кода)
7. [Обработка ошибок](#обработка-ошибок)
8. [Логирование](#логирование)

---

## 📁 Файлы

### 1. `steam_download_monitor.py` - Основная версия
Универсальный скрипт с анализом логов Steam.

**Особенности:**
- ✅ Парсинг файла `content_log.txt` 
- ✅ Определение имени игры
- ✅ Определение статуса загрузки
- ✅ Кроссплатформенность (Windows, Linux, macOS)
- ✅ Обработка ошибок
- ✅ Логирование

### 2. `steam_monitor_advanced.py` - Продвинутая версия
Версия с отслеживанием процесса Steam и сетевой активности.

**Дополнительные возможности:**
- ✅ Анализ сетевого I/O процесса Steam
- ✅ История скоростей
- ✅ Поиск процесса Steam
- ✅ Более точное определение игры

---

## 📦 Требования

### Python версия
- **Python 3.7+** (рекомендуется 3.9+)

### Зависимости

```bash
# Основная версия требует:
psutil >= 5.8.0

# Для Windows с продвинутой версией (опционально):
win-inet-pton
```

---

## 🔧 Установка

### Шаг 1: Проверка Python

```bash
python --version
# или
python3 --version
```

Должна быть версия 3.7 или выше.

### Шаг 2: Установка зависимостей

```bash
# Основной способ
pip install psutil

# Или если используется Python 3
pip3 install psutil

# Если на Linux/macOS может понадобиться
sudo pip install psutil

# Для продвинутой версии на Windows (опционально)
pip install win-inet-pton
```

### Шаг 3: Проверка установки

```bash
python -c "import psutil; print(psutil.__version__)"
```

---

## 🚀 Использование

### Базовый запуск

```bash
# Windows
python steam_download_monitor.py

# Linux/macOS
python3 steam_download_monitor.py
```

### Запуск продвинутой версии

```bash
python steam_monitor_advanced.py
```

### Запуск с логированием (полный вывод ошибок)

```bash
python steam_download_monitor.py
# Логи записываются в steam_monitor.log
```

### Запуск как фоновый процесс

**Windows (PowerShell):**
```powershell
Start-Process python -ArgumentList "steam_download_monitor.py" -WindowStyle Hidden
```

**Windows (Command Prompt):**
```cmd
start /B python steam_download_monitor.py
```

**Linux/macOS:**
```bash
nohup python3 steam_download_monitor.py > steam_monitor.log 2>&1 &
```

### Остановка скрипта

Скрипт автоматически работает **5 минут**, затем завершается.

Для принудительной остановки: **Ctrl+C**

---

## 📊 Примеры вывода

### Стандартный вывод

```
================================================================================
🎮 STEAM DOWNLOAD MONITOR - Мониторинг загрузок игр
================================================================================
📍 Путь Steam: C:\Program Files (x86)\Steam
⏱️  Мониторинг на 5 минут(ы)
📊 Интервал проверки: 60 секунд
================================================================================

[2024-01-15 14:30:01] Загрузка: "Cyberpunk 2077" | Скорость: 15.4 MB/s | Статус: активна
[2024-01-15 14:31:01] Загрузка: "Cyberpunk 2077" | Скорость: 12.1 MB/s | Статус: активна
[2024-01-15 14:32:01] Загрузка: "Cyberpunk 2077" | Скорость: 18.7 MB/s | Статус: активна
[2024-01-15 14:33:01] Загрузка: "Cyberpunk 2077" | Скорость: 0.0 MB/s | Статус: на паузе
[2024-01-15 14:34:01] Загрузка: "Cyberpunk 2077" | Скорость: 14.2 MB/s | Статус: активна

================================================================================
✅ Мониторинг завершен
================================================================================
```

### Вывод логов (steam_monitor.log)

```
[2024-01-15 14:30:00,123] [INFO] 🚀 Инициализация Steam Download Monitor (Windows)
[2024-01-15 14:30:00,150] [INFO] ✅ Steam найден: C:\Program Files (x86)\Steam
[2024-01-15 14:30:00,151] [INFO] 📝 Файл логов: C:\Program Files (x86)\Steam\logs\content_log.txt
[2024-01-15 14:30:01,234] [DEBUG] Обновлено: игра=Cyberpunk 2077, статус=активна, скорость=15.40 MB/s
[2024-01-15 14:30:01,235] [INFO] [2024-01-15 14:30:01] Загрузка: "Cyberpunk 2077"...
```

---

## 🏗️ Структура кода

### Основной класс `SteamDownloadMonitor`

```python
class SteamDownloadMonitor:
    """
    Основной класс для мониторинга загрузок Steam.
    """
```

#### Методы:

| Метод | Описание |
|-------|----------|
| `__init__()` | Инициализация, определение пути Steam |
| `_init_steam_path()` | Определяет путь Steam (главный метод) |
| `_get_steam_path_windows()` | Читает реестр Windows |
| `_get_steam_path_macos()` | Поиск пути на macOS |
| `_get_steam_path_linux()` | Поиск пути на Linux |
| `_parse_content_log()` | Парсит content_log.txt |
| `calculate_download_speed()` | Вычисляет MB/s |
| `check_steam_running()` | Проверяет запущен ли Steam |
| `fetch_download_info()` | Получает актуальные данные |
| `print_status()` | Выводит в консоль |
| `run()` | Главный цикл мониторинга |

---

## ⚠️ Обработка ошибок

Скрипт обрабатывает следующие ошибки:

| Ошибка | Обработка | Вывод |
|--------|-----------|--------|
| Steam не установлен | Поиск в альтернативных путях | `❌ Путь к Steam не найден` |
| Steam не запущен | Пропуск итерации | `⚠️  Steam не запущен` |
| Логи недоступны | Использование значений по умолчанию | `⚠️  Не удалось прочитать логи` |
| Ошибка парсинга | Логирование, продолжение работы | `[ERROR] Ошибка парсинга логов` |
| Недостаточно прав | Логирование | `[AccessDenied]` |
| Критическая ошибка | Завершение | `❌ Критическая ошибка` |

---

## 📝 Логирование

### Файлы логов

- **steam_monitor.log** - основная версия
- **steam_monitor_advanced.log** - продвинутая версия

### Уровни логирования

```
DEBUG   - Подробная отладочная информация
INFO    - Основная информация (выполнение)
WARNING - Предупреждения (Steam не запущен)
ERROR   - Ошибки (не критические)
CRITICAL - Критические ошибки (остановка)
```

### Просмотр логов

```bash
# Windows
type steam_monitor.log

# Linux/macOS
tail -f steam_monitor.log

# Последние 20 строк
tail -n 20 steam_monitor.log
```

---

## 🔍 Определение пути Steam

### Windows

Путь читается из реестра:
```
HKEY_CURRENT_USER\Software\Valve\Steam
```

**Пример:** `C:\Program Files (x86)\Steam`

### macOS

Проверяются пути:
- `~/Library/Application Support/Steam`
- `/Applications/Steam.app/Contents/MacOS/Steam`

### Linux

Проверяются пути:
- `~/.steam/steam`
- `~/.var/app/com.valvesoftware.Steam/data/Steam` (Flatpak)

---

## 🎮 Парсинг логов Steam

### Файл content_log.txt

Расположение: `<STEAM_PATH>/logs/content_log.txt`

### Примеры строк логов

```
[2024-01-15 14:30:00] "Cyberpunk 2077" (ID: 1091500) downloading update
[2024-01-15 14:35:00] Downloaded 1.5 GB / 10 GB
[2024-01-15 14:40:00] Download paused
[2024-01-15 14:45:00] Install finished successfully
```

### Парсинг информации

1. **Имя игры** - извлекается из кавычек
2. **Размер** - парсится из форматов "X MB / Y GB"
3. **Статус** - определяется по ключевым словам (downloading, paused, complete)

---

## 💾 Примеры использования в задачах

### Запуск при старте Windows

Создать задачу в **Task Scheduler**:

```powershell
$action = New-ScheduledTaskAction -Execute "python.exe" -Argument "C:\path\to\steam_download_monitor.py"
$trigger = New-ScheduledTaskTrigger -AtStartup
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "SteamMonitor"
```

### Запуск в Docker

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY steam_download_monitor.py .
RUN pip install psutil
CMD ["python", "steam_download_monitor.py"]
```

### Интеграция с другим скриптом

```python
from steam_download_monitor import SteamDownloadMonitor

monitor = SteamDownloadMonitor()
monitor.fetch_download_info()
print(f"Игра: {monitor.current_game}")
print(f"Скорость: {monitor.download_speed:.1f} MB/s")
```

---

## 🐛 Отладка

### Включение подробного логирования

Отредактируйте уровень в скрипте:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Вместо INFO
    ...
)
```

### Проверка установки зависимостей

```bash
python -c "import psutil; print('✅ psutil установлен')"
python -c "import winreg; print('✅ winreg доступен')" # Windows только
```

### Проверка пути Steam

```python
from steam_download_monitor import SteamDownloadMonitor
m = SteamDownloadMonitor()
print(m.steam_path)
```

---

## 📞 Поддержка

При возникновении проблем:

1. Проверьте логи в `steam_monitor.log`
2. Убедитесь, что Steam запущен
3. Проверьте права доступа к папке Steam
4. Переустановите `psutil`: `pip install --upgrade psutil`

---

## 📄 Лицензия

Скрипт предоставляется как есть для личного использования.

---

**Версия:** 1.0  
**Обновлено:** January 2024  
**Автор:** Steam Monitor Team
