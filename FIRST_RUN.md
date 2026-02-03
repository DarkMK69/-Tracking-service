# 🎬 ПЕРВЫЙ ЗАПУСК - Steam Download Monitor

## ⏱️ Потребуется: 10 минут

---

## 📋 Шаг за шагом

### Шаг 1: Проверка Python (1 минута)

**Windows (Command Prompt):**
```cmd
python --version
```

**Linux/macOS (Terminal):**
```bash
python3 --version
```

**Ожидаемый результат:** Python 3.7 или выше

Если Python не найден:
- 🔗 Скачайте с https://www.python.org/downloads/
- 📥 Установите
- ✅ Перезагрузитесь

---

### Шаг 2: Установка зависимостей (2-3 минуты)

#### Способ 1: Автоматическая установка (рекомендуется)

**Windows:**
```cmd
install.bat
```

**Linux/macOS:**
```bash
chmod +x install.sh
./install.sh
```

#### Способ 2: Ручная установка

```bash
pip install -r requirements.txt
```

#### Способ 3: Прямая установка psutil

```bash
pip install psutil
```

**Проверка успешности:**
```bash
python -c "import psutil; print('✓ OK')"
```

---

### Шаг 3: Проверка Steam (1 минута)

**Убедитесь что:**
- ✅ Steam установлен на компьютере
- ✅ Steam запущен (откройте Steam перед запуском скрипта)
- ✅ Желательно если идет загрузка какой-то игры

**Проверка пути Steam:**

**Windows (PowerShell):**
```powershell
Get-ItemProperty -Path "HKCU:\Software\Valve\Steam" -Name "SteamPath"
```

**Linux:**
```bash
ls ~/.steam/steam
```

**macOS:**
```bash
ls ~/Library/Application\ Support/Steam
```

---

### Шаг 4: Запуск скрипта (10 секунд)

**Перейдите в папку проекта:**
```bash
cd path/to/steam-monitor
```

**Запустите программу:**
```bash
python steam_download_monitor.py
```

**Вы должны увидеть:**
```
================================================================================
🎮 STEAM DOWNLOAD MONITOR - Мониторинг загрузок игр
================================================================================
📍 Путь Steam: C:\Program Files (x86)\Steam (или другой путь)
⏱️  Мониторинг на 5 минут(ы)
📊 Интервал проверки: 60 секунд
================================================================================

[2024-01-15 14:30:01] Загрузка: "Ваша игра" | Скорость: XX.X MB/s | Статус: активна
```

---

### Шаг 5: Мониторинг (5 минут)

**Скрипт будет:**
- ✅ Проверять информацию каждую минуту
- ✅ Выводить результаты в консоль
- ✅ Сохранять логи в steam_monitor.log
- ✅ Работать ровно 5 минут затем завершиться

**Примеры вывода:**
```
[14:30:01] Загрузка: "Cyberpunk 2077" | Скорость: 15.4 MB/s | Статус: активна
[14:31:01] Загрузка: "Cyberpunk 2077" | Скорость: 12.1 MB/s | Статус: активна
[14:32:01] Загрузка: "Cyberpunk 2077" | Скорость: 18.7 MB/s | Статус: активна
[14:33:01] Загрузка: "Cyberpunk 2077" | Скорость: 0.0 MB/s | Статус: на паузе
[14:34:01] Загрузка: "Cyberpunk 2077" | Скорость: 14.2 MB/s | Статус: активна
```

---

## ⚠️ Если что-то не работает

### ❌ "Python не найден"

**Решение:**
1. Скачайте Python с https://www.python.org/downloads/
2. Установите
3. При установке отметьте "Add Python to PATH"
4. Перезагрузитесь
5. Проверьте: `python --version`

### ❌ "psutil not found"

**Решение:**
```bash
# Попробуйте
pip install psutil

# Или (если выше не сработало)
pip3 install psutil

# Или (для Python)
python -m pip install psutil
```

### ❌ "Steam не найден"

**Решение:**
1. Проверьте что Steam установлен
2. Смотрите QUICKSTART.md раздел "Определение пути Steam"
3. Запустите тесты: `python test_steam_monitor.py`

### ❌ "Логи недоступны"

**Решение:**
1. Убедитесь что Steam запущен
2. Проверьте доступ к папке `<STEAM>/logs/`
3. Запустите в admin (Windows)

### ❌ "Скрипт завершается сразу"

**Решение:**
1. Откройте консоль и смотрите ошибку
2. Проверьте steam_monitor.log
3. Запустите тесты: `python test_steam_monitor.py`

---

## 🎯 Что дальше?

### Если всё работает ✅

**Поздравляем!** Теперь вы можете:

1. **Запускать регулярно:**
   ```bash
   python steam_download_monitor.py
   ```

2. **Использовать примеры:**
   ```bash
   python examples.py
   ```

3. **Запускать тесты:**
   ```bash
   python test_steam_monitor.py
   ```

4. **Читать документацию:**
   - QUICKSTART.md - быстрый старт
   - README_STEAM_MONITOR.md - полная документация
   - EXTENSIONS.md - расширения функциональности

### Если что-то не ясно

1. **Читайте QUICKSTART.md** (раздел FAQ)
2. **Смотрите steam_monitor.log** (логи ошибок)
3. **Запустите test_steam_monitor.py** (диагностика)
4. **Читайте README_STEAM_MONITOR.md** (полная информация)

---

## 💡 Полезные советы

### Запуск в фоне

**Windows PowerShell:**
```powershell
Start-Process python -ArgumentList "steam_download_monitor.py" -WindowStyle Hidden
```

**Linux/macOS:**
```bash
nohup python3 steam_download_monitor.py > steam_monitor.log 2>&1 &
```

### Просмотр логов

**Windows:**
```cmd
type steam_monitor.log
```

**Linux/macOS:**
```bash
tail -f steam_monitor.log
```

### Изменение длительности

Отредактируйте в steam_download_monitor.py:
```python
monitor.MONITOR_DURATION = 600  # 10 минут вместо 5
monitor.INTERVAL = 30           # 30 секунд вместо 60
```

### Остановка скрипта

Нажмите **Ctrl+C** в консоли

---

## 📊 Первый успешный запуск должен показать:

✅ Путь Steam найден  
✅ Файл логов найден  
✅ Информация о загрузке выводится  
✅ Скрипт работает 5 минут  
✅ Логи сохраняются в steam_monitor.log  

---

## 🔗 Полезные ссылки

- [Python Official](https://www.python.org/)
- [psutil GitHub](https://github.com/giampaolo/psutil)
- [Steam Official](https://www.steampowered.com/)

---

## ✨ Готовы!

Если вы успешно прошли все шаги - **поздравляем!** 🎉

Проект полностью установлен и работает.

**Дальше смотрите:**
- 📘 [QUICKSTART.md](QUICKSTART.md) - быстрый старт
- 📚 [README_STEAM_MONITOR.md](README_STEAM_MONITOR.md) - полная документация
- 💡 [EXTENSIONS.md](EXTENSIONS.md) - расширения

---

**Приятного использования! 🎮**
