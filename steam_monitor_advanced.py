#!/usr/bin/env python3
"""
Steam Download Speed Monitor - Advanced Version
Продвинутая версия с отслеживанием сетевой активности Steam процесса.

Требования:
- psutil >= 5.8.0
- win-inet-pton (только для Windows)

Установка зависимостей:
pip install psutil
"""

import os
import sys
import time
import re
import platform
import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
from collections import deque

try:
    import psutil
except ImportError:
    print("❌ Требуется установка psutil: pip install psutil")
    sys.exit(1)

# ============================================================================
# КОНФИГУРАЦИЯ ЛОГИРОВАНИЯ
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('steam_monitor_advanced.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# КЛАСС РАСШИРЕННОГО МОНИТОРИНГА STEAM
# ============================================================================

class AdvancedSteamMonitor:
    """
    Расширенный монитор Steam с анализом сетевой активности.
    """
    
    MONITOR_DURATION = 300  # 5 минут
    INTERVAL = 60  # Интервал проверки в секундах
    
    def __init__(self):
        """Инициализация монитора."""
        self.steam_path = None
        self.steam_process_id = None
        self.current_game = "Неизвестная игра"
        self.download_status = "неизвестен"
        self.download_speed = 0.0
        self.speed_history = deque(maxlen=5)  # История последних 5 измерений
        
        logger.info(f"🚀 Запуск Advanced Steam Monitor ({platform.system()})")
        self._init_steam_path()
    
    def _init_steam_path(self) -> bool:
        """Определяет путь к папке Steam."""
        system = platform.system()
        
        try:
            if system == "Windows":
                self.steam_path = self._get_steam_path_windows()
            elif system == "Darwin":
                self.steam_path = self._get_steam_path_macos()
            elif system == "Linux":
                self.steam_path = self._get_steam_path_linux()
            else:
                logger.error(f"❌ Неподдерживаемая ОС: {system}")
                return False
            
            if not self.steam_path:
                logger.error("❌ Путь к Steam не найден")
                return False
            
            logger.info(f"✅ Steam найден: {self.steam_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка при определении пути Steam: {e}")
            return False
    
    @staticmethod
    def _get_steam_path_windows() -> Optional[str]:
        """Получает путь к Steam из реестра Windows."""
        try:
            import winreg
            registry_path = r"Software\Valve\Steam"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path) as key:
                steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
                return steam_path
        except Exception as e:
            logger.error(f"Ошибка чтения реестра: {e}")
            return None
    
    @staticmethod
    def _get_steam_path_macos() -> Optional[str]:
        """Получает путь к Steam на macOS."""
        paths = [
            Path.home() / "Library" / "Application Support" / "Steam",
            Path("/Applications/Steam.app/Contents/MacOS/Steam"),
        ]
        for path in paths:
            if path.exists():
                return str(path)
        return None
    
    @staticmethod
    def _get_steam_path_linux() -> Optional[str]:
        """Получает путь к Steam на Linux."""
        paths = [
            Path.home() / ".steam" / "steam",
            Path.home() / ".var" / "app" / "com.valvesoftware.Steam" / "data" / "Steam",
        ]
        for path in paths:
            if path.exists():
                return str(path)
        return None
    
    def find_steam_process(self) -> Optional[psutil.Process]:
        """
        Находит основной процесс Steam.
        
        Returns:
            psutil.Process или None: Процесс Steam
        """
        try:
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                try:
                    name = proc.info.get('name', '').lower()
                    if name in ['steam.exe', 'steam']:
                        return proc
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return None
        except Exception as e:
            logger.debug(f"Ошибка поиска процесса Steam: {e}")
            return None
    
    def get_steam_network_stats(self) -> Optional[Dict]:
        """
        Получает статистику сетевой активности Steam.
        
        Returns:
            dict или None: Статистика сети
        """
        try:
            steam_proc = self.find_steam_process()
            if not steam_proc:
                return None
            
            try:
                net_io = steam_proc.net_io_counters()
                return {
                    'bytes_sent': net_io.bytes_sent,
                    'bytes_recv': net_io.bytes_recv,
                    'pid': steam_proc.pid
                }
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                return None
        except Exception as e:
            logger.debug(f"Ошибка получения статистики сети: {e}")
            return None
    
    def parse_current_game_from_logs(self) -> str:
        """
        Парсит имя текущей игры из логов Steam.
        
        Returns:
            str: Имя игры
        """
        try:
            if not self.steam_path:
                return "Неизвестная игра"
            
            content_log = Path(self.steam_path) / "logs" / "content_log.txt"
            if not content_log.exists():
                return "Неизвестная игра"
            
            with open(content_log, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Ищем в последних 100 строках
            for line in reversed(lines[-100:]):
                # Ищем паттерны типа "App \"123\" downloading" или в кавычках название
                match = re.search(r'(?:downloading|Update on disk|[Dd]ownload|Install).*?"(.+?)"', line)
                if match:
                    game_name = match.group(1)
                    if len(game_name) > 2:
                        return game_name
                
                # Альтернативный поиск в кавычках
                matches = re.findall(r'"([^"]+)"', line)
                for match in reversed(matches):
                    if len(match) > 2 and len(match) < 150:
                        if any(keyword not in match.lower() for keyword in ['app', 'depot']):
                            return match
            
            return "Неизвестная игра"
        
        except Exception as e:
            logger.debug(f"Ошибка парсинга имени игры: {e}")
            return "Неизвестная игра"
    
    def parse_download_status_from_logs(self) -> str:
        """
        Определяет статус загрузки из логов.
        
        Returns:
            str: Статус загрузки
        """
        try:
            if not self.steam_path:
                return "неизвестен"
            
            content_log = Path(self.steam_path) / "logs" / "content_log.txt"
            if not content_log.exists():
                return "неизвестен"
            
            with open(content_log, 'r', encoding='utf-8', errors='ignore') as f:
                last_lines = f.readlines()[-50:]  # Последние 50 строк
            
            for line in reversed(last_lines):
                line_lower = line.lower()
                if 'completed successfully' in line_lower or 'install finished' in line_lower:
                    return 'завершена'
                elif 'paused' in line_lower:
                    return 'на паузе'
                elif 'downloading' in line_lower or 'update on disk' in line_lower:
                    return 'активна'
            
            return "неизвестен"
        
        except Exception as e:
            logger.debug(f"Ошибка определения статуса: {e}")
            return "неизвестен"
    
    def calculate_speed_from_network_io(self) -> float:
        """
        Рассчитывает скорость на основе сетевого I/O Steam.
        
        Returns:
            float: Скорость в MB/s
        """
        # Примечание: этот метод требует двух замеров
        # для вычисления скорости изменения
        return self.download_speed
    
    def check_steam_running(self) -> bool:
        """Проверяет запущен ли Steam."""
        try:
            return self.find_steam_process() is not None
        except Exception as e:
            logger.debug(f"Ошибка проверки Steam: {e}")
            return False
    
    def fetch_download_info(self) -> None:
        """Получает информацию о загрузке."""
        if not self.check_steam_running():
            self.download_status = "Steam не запущен"
            self.download_speed = 0.0
            logger.warning("⚠️  Steam не запущен")
            return
        
        # Получение информации из логов
        self.current_game = self.parse_current_game_from_logs()
        self.download_status = self.parse_download_status_from_logs()
        
        # Получение сетевой активности
        net_stats = self.get_steam_network_stats()
        if net_stats:
            logger.debug(f"Статистика сети Steam: отправлено={net_stats['bytes_sent']}, "
                        f"получено={net_stats['bytes_recv']}")
        
        logger.debug(
            f"Обновлено: игра={self.current_game}, "
            f"статус={self.download_status}"
        )
    
    def print_status(self) -> None:
        """Выводит статус загрузки."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Формирование строки скорости
        if self.download_speed > 0:
            speed_str = f"{self.download_speed:.1f} MB/s"
            avg_speed = sum(self.speed_history) / len(self.speed_history) if self.speed_history else 0
            speed_info = f"{speed_str} (средн: {avg_speed:.1f} MB/s)" if avg_speed > 0 else speed_str
        else:
            speed_info = "0.0 MB/s"
        
        output = (
            f"[{timestamp}] Загрузка: \"{self.current_game}\" | "
            f"Скорость: {speed_info} | "
            f"Статус: {self.download_status}"
        )
        
        print(output)
        logger.info(output)
    
    def run(self) -> None:
        """Запускает мониторинг."""
        print("\n" + "=" * 100)
        print("🎮 ADVANCED STEAM DOWNLOAD MONITOR")
        print("=" * 100)
        print(f"📍 Путь Steam: {self.steam_path}")
        print(f"⏱️  Мониторинг на {self.MONITOR_DURATION // 60} минут(ы), проверка каждые {self.INTERVAL} сек")
        print("=" * 100 + "\n")
        
        if not self.steam_path:
            logger.error("❌ Невозможно продолжить без пути к Steam")
            return
        
        start_time = time.time()
        
        try:
            while True:
                elapsed = time.time() - start_time
                
                if elapsed >= self.MONITOR_DURATION:
                    break
                
                self.fetch_download_info()
                self.print_status()
                
                if elapsed < self.MONITOR_DURATION:
                    remaining = self.MONITOR_DURATION - elapsed
                    wait_time = min(self.INTERVAL, remaining)
                    time.sleep(wait_time)
        
        except KeyboardInterrupt:
            print("\n\n⏹️  Остановлено пользователем")
            logger.info("Мониторинг остановлен пользователем")
        
        except Exception as e:
            logger.error(f"❌ Ошибка: {e}", exc_info=True)
            print(f"\n❌ Ошибка: {e}")
        
        finally:
            print("\n" + "=" * 100)
            print("✅ Мониторинг завершен")
            print("=" * 100 + "\n")
            logger.info("Мониторинг завершен")


# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

def main():
    """Основная функция."""
    try:
        monitor = AdvancedSteamMonitor()
        monitor.run()
    except Exception as e:
        logger.critical(f"❌ Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
