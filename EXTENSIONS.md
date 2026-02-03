# 💡 Советы по оптимизации и расширению

## 🎯 Как расширить функциональность

### 1. Добавить отправку уведомлений

```python
from steam_download_monitor import SteamDownloadMonitor
import smtplib
from email.mime.text import MIMEText

class EmailNotificationMonitor(SteamDownloadMonitor):
    """Монитор с отправкой Email уведомлений."""
    
    def send_email(self, subject, message):
        """Отправляет email уведомление."""
        # Настройка SMTP сервера
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login('your_email@gmail.com', 'your_password')
        
        msg = MIMEText(message)
        msg['Subject'] = subject
        server.sendmail('your_email@gmail.com', 'recipient@example.com', msg.as_string())
        server.quit()
    
    def fetch_download_info(self):
        """Переопределяем для добавления уведомлений."""
        super().fetch_download_info()
        
        # Отправляем уведомление при завершении
        if self.download_status == 'завершена':
            self.send_email(
                f"Загрузка завершена: {self.current_game}",
                f"Игра {self.current_game} успешно загружена!"
            )
```

---

### 2. Добавить сохранение в базу данных

```python
import sqlite3
from steam_download_monitor import SteamDownloadMonitor

class DatabaseMonitor(SteamDownloadMonitor):
    """Монитор с сохранением в SQLite БД."""
    
    def __init__(self):
        super().__init__()
        self.setup_database()
    
    def setup_database(self):
        """Создает БД если её нет."""
        conn = sqlite3.connect('steam_monitor.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                game TEXT,
                speed_mb_s REAL,
                status TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_to_database(self):
        """Сохраняет данные в БД."""
        conn = sqlite3.connect('steam_monitor.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO downloads (game, speed_mb_s, status)
            VALUES (?, ?, ?)
        ''', (self.current_game, self.download_speed, self.download_status))
        
        conn.commit()
        conn.close()
```

---

### 3. Интеграция с Discord webhook

```python
import requests
from steam_download_monitor import SteamDownloadMonitor

class DiscordMonitor(SteamDownloadMonitor):
    """Монитор с отправкой в Discord."""
    
    DISCORD_WEBHOOK = "https://discord.com/api/webhooks/YOUR_WEBHOOK_URL"
    
    def send_discord_message(self, title, description):
        """Отправляет сообщение в Discord."""
        data = {
            "embeds": [{
                "title": title,
                "description": description,
                "color": 3447003
            }]
        }
        requests.post(self.DISCORD_WEBHOOK, json=data)
    
    def on_status_change(self):
        """Отправляет уведомление при смене статуса."""
        self.send_discord_message(
            f"Статус загрузки: {self.current_game}",
            f"**Скорость:** {self.download_speed:.2f} MB/s\n"
            f"**Статус:** {self.download_status}"
        )
```

---

### 4. Веб-интерфейс с Flask

```python
from flask import Flask, jsonify
from steam_download_monitor import SteamDownloadMonitor
import threading

app = Flask(__name__)
monitor = SteamDownloadMonitor()

@app.route('/api/status', methods=['GET'])
def get_status():
    """API endpoint для получения статуса."""
    monitor.fetch_download_info()
    return jsonify({
        'game': monitor.current_game,
        'speed_mb_s': round(monitor.download_speed, 2),
        'status': monitor.download_status
    })

@app.route('/api/history', methods=['GET'])
def get_history():
    """API endpoint для получения истории."""
    # Реализуйте сохранение истории
    pass

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

**Использование:**
```bash
# Установка Flask
pip install flask

# Запуск
python your_flask_app.py

# Доступ к API
curl http://localhost:5000/api/status
```

---

### 5. Графический интерфейс с PyQt5

```python
from PyQt5.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import QTimer
from steam_download_monitor import SteamDownloadMonitor

class SteamMonitorGUI(QMainWindow):
    """GUI для мониторинга Steam."""
    
    def __init__(self):
        super().__init__()
        self.monitor = SteamDownloadMonitor()
        self.init_ui()
        self.setup_timer()
    
    def init_ui(self):
        """Инициализирует интерфейс."""
        self.game_label = QLabel("Игра: -")
        self.speed_label = QLabel("Скорость: - MB/s")
        self.status_label = QLabel("Статус: -")
        
        layout = QVBoxLayout()
        layout.addWidget(self.game_label)
        layout.addWidget(self.speed_label)
        layout.addWidget(self.status_label)
        
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        
        self.setWindowTitle("Steam Download Monitor")
        self.show()
    
    def setup_timer(self):
        """Установка таймера обновления."""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_info)
        self.timer.start(60000)  # Обновление каждую минуту
    
    def update_info(self):
        """Обновляет информацию."""
        self.monitor.fetch_download_info()
        self.game_label.setText(f"Игра: {self.monitor.current_game}")
        self.speed_label.setText(f"Скорость: {self.monitor.download_speed:.1f} MB/s")
        self.status_label.setText(f"Статус: {self.monitor.download_status}")
```

---

## ⚡ Оптимизация производительности

### 1. Кэширование результатов

```python
from functools import lru_cache
from time import time

class OptimizedMonitor(SteamDownloadMonitor):
    """Оптимизированный монитор с кэшированием."""
    
    def __init__(self):
        super().__init__()
        self.cache_time = 0
        self.cache_duration = 30  # секунды
        self.cached_data = {}
    
    def _parse_content_log(self):
        """Парсит логи с кэшированием."""
        current_time = time()
        
        # Проверяем кэш
        if current_time - self.cache_time < self.cache_duration:
            return self.cached_data
        
        # Получаем свежие данные
        data = super()._parse_content_log()
        
        # Сохраняем в кэш
        self.cached_data = data
        self.cache_time = current_time
        
        return data
```

### 2. Асинхронное получение данных

```python
import asyncio
from steam_download_monitor import SteamDownloadMonitor

class AsyncMonitor(SteamDownloadMonitor):
    """Асинхронный монитор."""
    
    async def fetch_download_info_async(self):
        """Асинхронное получение информации."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self.fetch_download_info
        )
    
    async def run_async(self):
        """Асинхронный запуск мониторинга."""
        for i in range(5):
            await self.fetch_download_info_async()
            self.print_status()
            await asyncio.sleep(60)
```

---

## 🔍 Отладка и тестирование

### 1. Unit тесты с pytest

```python
import pytest
from steam_download_monitor import SteamDownloadMonitor

def test_steam_path_detection():
    """Тест определения пути Steam."""
    monitor = SteamDownloadMonitor()
    assert monitor.steam_path is not None

def test_byte_conversion():
    """Тест конвертации байтов."""
    assert SteamDownloadMonitor._convert_to_bytes('1', 'MB') == 1048576

def test_steam_running():
    """Тест проверки Steam."""
    monitor = SteamDownloadMonitor()
    result = monitor.check_steam_running()
    assert isinstance(result, bool)
```

**Запуск тестов:**
```bash
pip install pytest
pytest
```

### 2. Профилирование производительности

```python
import cProfile
from steam_download_monitor import SteamDownloadMonitor

def profile_monitor():
    """Профилирует производительность."""
    monitor = SteamDownloadMonitor()
    monitor.fetch_download_info()

cProfile.run('profile_monitor()')
```

---

## 📊 Мониторинг и логирование

### 1. Расширенное логирование

```python
import logging
from logging.handlers import RotatingFileHandler

def setup_advanced_logging():
    """Настраивает расширенное логирование."""
    logger = logging.getLogger('steam_monitor')
    
    # Ротирующий файловый обработчик
    handler = RotatingFileHandler(
        'steam_monitor.log',
        maxBytes=1000000,  # 1MB
        backupCount=5
    )
    
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    
    return logger
```

### 2. Метрики производительности

```python
import time
from steam_download_monitor import SteamDownloadMonitor

class MetricsMonitor(SteamDownloadMonitor):
    """Монитор с метриками производительности."""
    
    def __init__(self):
        super().__init__()
        self.metrics = {
            'fetch_time': [],
            'parse_time': [],
            'speeds': []
        }
    
    def fetch_download_info(self):
        """Получает информацию с метриками."""
        start = time.time()
        super().fetch_download_info()
        elapsed = time.time() - start
        
        self.metrics['fetch_time'].append(elapsed)
        self.metrics['speeds'].append(self.download_speed)
    
    def get_metrics(self):
        """Возвращает статистику метрик."""
        return {
            'avg_fetch_time': sum(self.metrics['fetch_time']) / len(self.metrics['fetch_time']),
            'avg_speed': sum(self.metrics['speeds']) / len(self.metrics['speeds']),
            'max_speed': max(self.metrics['speeds'])
        }
```

---

## 🔒 Безопасность

### 1. Защита конфиденциальной информации

```python
import os
from dotenv import load_dotenv

load_dotenv()

class SecureMonitor(SteamDownloadMonitor):
    """Защищенный монитор."""
    
    def send_notification(self, message):
        """Отправляет уведомление безопасно."""
        # Использует переменные окружения
        api_key = os.getenv('NOTIFICATION_API_KEY')
        # Никогда не выводим ключ в логах
```

---

## 🚀 Production готовое развертывание

### 1. Docker контейнер

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY steam_download_monitor.py .

CMD ["python", "steam_download_monitor.py"]
```

### 2. Systemd сервис (Linux)

```ini
[Unit]
Description=Steam Download Monitor
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/home/yourusername/steam-monitor
ExecStart=/usr/bin/python3 steam_download_monitor.py
Restart=always

[Install]
WantedBy=multi-user.target
```

**Установка:**
```bash
sudo cp steam-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable steam-monitor
sudo systemctl start steam-monitor
```

---

## 📈 Планы развития

- [ ] Веб-интерфейс со статистикой
- [ ] Интеграция с системой уведомлений
- [ ] Сохранение истории в БД
- [ ] API для интеграции
- [ ] Мобильное приложение
- [ ] Расширенная аналитика

---

## 🤝 Contributing

Вклад приветствуется! Пожалуйста:
1. Fork репозитория
2. Создайте ветку для вашего улучшения
3. Commit изменений
4. Push в ветку
5. Создайте Pull Request

---

**Готово к расширению! Выбирайте то что вам нужно!** 🚀
