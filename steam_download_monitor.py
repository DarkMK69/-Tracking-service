#!/usr/bin/env python3
"""
Steam Download Speed Monitor
Мониторит скорость загрузки игр в Steam в реальном времени.

Требования:
- psutil (для информации о процессах и сетевой активности)
- Запущенный Steam клиент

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
from typing import Optional, Dict, Tuple, List
import subprocess

try:
    import psutil
except ImportError:
    print("❌ Требуется установка psutil: pip install psutil")
    sys.exit(1)

# ============================================================================
# КОНФИГУРАЦИЯ ЛОГИРОВАНИЯ
# ============================================================================

logging.basicConfig(
    level=logging.DEBUG,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('steam_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# КЛАСС МОНИТОРИНГА STEAM
# ============================================================================

class SteamDownloadMonitor:
    """
    Основной класс для мониторинга загрузок Steam.
    """
    
    MONITOR_DURATION = 300  # 5 минут
    INTERVAL = 60  # Интервал проверки в секундах
    
    def __init__(self):
        """Инициализация монитора."""
        self.steam_path = None
        self.content_log_path = None
        self.previous_bytes = 0
        self.previous_time = 0
        self.current_game = "Неизвестная игра"
        self.download_status = "неизвестен"
        self.download_speed = 0.0
        
        logger.info(f"🚀 Инициализация Steam Download Monitor ({platform.system()})")
        self._init_steam_path()
    
    def _init_steam_path(self) -> bool:
        """
        Определяет путь к папке Steam в зависимости от ОС.
        
        Returns:
            bool: True если путь найден, False в противном случае
        """
        system = platform.system()
        
        try:
            if system == "Windows":
                self.steam_path = self._get_steam_path_windows()
            elif system == "Darwin":  # macOS
                self.steam_path = self._get_steam_path_macos()
            elif system == "Linux":
                self.steam_path = self._get_steam_path_linux()
            else:
                logger.error(f"❌ Неподдерживаемая ОС: {system}")
                return False
            
            if not self.steam_path:
                logger.error("❌ Путь к Steam не найден")
                return False
            
            self.content_log_path = Path(self.steam_path) / "logs" / "content_log.txt"
            
            if not self.content_log_path.exists():
                logger.warning(f"⚠️  Файл логов не найден: {self.content_log_path}")
                return False
            
            logger.info(f"✅ Steam найден: {self.steam_path}")
            logger.info(f"📝 Файл логов: {self.content_log_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка при определении пути Steam: {e}")
            return False
    
    @staticmethod
    def _get_steam_path_windows() -> Optional[str]:
        """
        Получает путь к Steam из реестра Windows.
        
        Returns:
            str или None: Путь к папке Steam
        """
        try:
            import winreg
            
            registry_path = r"Software\Valve\Steam"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, registry_path) as key:
                steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
                return steam_path
                
        except Exception as e:
            logger.error(f"Ошибка чтения реестра Windows: {e}")
            return None
    
    @staticmethod
    def _get_steam_path_macos() -> Optional[str]:
        """
        Получает путь к Steam на macOS.
        
        Returns:
            str или None: Путь к папке Steam
        """
        possible_paths = [
            Path.home() / "Library" / "Application Support" / "Steam",
            Path("/Applications/Steam.app/Contents/MacOS/Steam"),
        ]
        
        for path in possible_paths:
            if path.exists():
                return str(path)
        
        return None
    
    @staticmethod
    def _get_steam_path_linux() -> Optional[str]:
        """
        Получает путь к Steam на Linux.
        
        Returns:
            str или None: Путь к папке Steam
        """
        possible_paths = [
            Path.home() / ".steam" / "steam",
            Path.home() / ".var" / "app" / "com.valvesoftware.Steam" / "data" / "Steam",
        ]
        
        for path in possible_paths:
            if path.exists():
                return str(path)
        
        return None
    
    def _parse_content_log(self) -> Optional[Dict]:
        """
        Парсит content_log.txt для получения информации о загрузках.
        
        Returns:
            dict или None: Информация о загрузке
        """
        try:
            if not self.content_log_path or not self.content_log_path.exists():
                return None
            
            with open(self.content_log_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Последние строки логов содержат актуальную информацию
            recent_lines = lines[-100:] if len(lines) > 100 else lines
            
            result = {
                'game_name': 'Неизвестная игра',
                'downloaded_bytes': 0,
                'total_bytes': 0,
                'status': 'неизвестен'
            }
            
            for line in reversed(recent_lines):
                line = line.strip()
                
                # Определение статуса загрузки
                if 'downloading' in line.lower() or 'download started' in line.lower():
                    result['status'] = 'активна'
                elif 'paused' in line.lower():
                    result['status'] = 'на паузе'
                elif 'complete' in line.lower() or 'finished' in line.lower():
                    result['status'] = 'завершена'
                
                # Извлечение имени игры
                match = re.search(r'"(.+?)"', line)
                if match:
                    potential_name = match.group(1)
                    if len(potential_name) > 2 and len(potential_name) < 100:
                        result['game_name'] = potential_name
                
                # Извлечение размеров
                # Пример: "100 MB / 500 MB" или "1.5 GB / 10 GB"
                bytes_match = re.search(
                    r'(\d+\.?\d*)\s*(B|KB|MB|GB|TB)\s*(?:/|of)\s*(\d+\.?\d*)\s*(B|KB|MB|GB|TB)',
                    line,
                    re.IGNORECASE
                )
                if bytes_match:
                    downloaded = self._convert_to_bytes(bytes_match.group(1), bytes_match.group(2))
                    total = self._convert_to_bytes(bytes_match.group(3), bytes_match.group(4))
                    result['downloaded_bytes'] = int(downloaded)
                    result['total_bytes'] = int(total)
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка парсинга логов: {e}")
            return None
    
    @staticmethod
    def _convert_to_bytes(value: str, unit: str) -> float:
        """
        Конвертирует значение с единицей в байты.
        
        Args:
            value: Числовое значение
            unit: Единица измерения (B, KB, MB, GB, TB)
        
        Returns:
            float: Значение в байтах
        """
        units = {
            'B': 1,
            'KB': 1024,
            'MB': 1024 ** 2,
            'GB': 1024 ** 3,
            'TB': 1024 ** 4
        }
        
        try:
            multiplier = units.get(unit.upper(), 1)
            return float(value) * multiplier
        except (ValueError, AttributeError):
            return 0.0
    
    def _get_steam_process_stats(self) -> Optional[Dict]:
        """
        Получает статистику сетевой активности процесса Steam.
        
        Returns:
            dict или None: Информация о сетевой активности
        """
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if 'steam' in proc.info['name'].lower() and 'steamapps' not in proc.info['name'].lower():
                        try:
                            net_io = proc.net_io_counters()
                            return {
                                'pid': proc.info['pid'],
                                'bytes_sent': net_io.bytes_sent,
                                'bytes_recv': net_io.bytes_recv
                            }
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                except (KeyError, psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return None
            
        except Exception as e:
            logger.debug(f"Ошибка получения статистики Steam: {e}")
            return None
    
    def calculate_download_speed(self, log_data: Optional[Dict]) -> float:
        """
        Рассчитывает скорость загрузки на основе данных логов.
        
        Args:
            log_data: Данные из логов Steam
        
        Returns:
            float: Скорость в MB/s
        """
        if not log_data or log_data['downloaded_bytes'] == 0:
            return 0.0
        
        current_time = time.time()
        current_bytes = log_data['downloaded_bytes']
        
        if self.previous_time == 0:
            self.previous_bytes = current_bytes
            self.previous_time = current_time
            return 0.0
        
        time_delta = current_time - self.previous_time
        if time_delta <= 0:
            return 0.0
        
        bytes_delta = current_bytes - self.previous_bytes
        speed_bytes_per_sec = bytes_delta / time_delta
        speed_mb_per_sec = speed_bytes_per_sec / (1024 ** 2)
        
        self.previous_bytes = current_bytes
        self.previous_time = current_time
        
        return max(0.0, speed_mb_per_sec)
    
    def check_steam_running(self) -> bool:
        """
        Проверяет, запущен ли Steam.
        
        Returns:
            bool: True если Steam запущен, False в противном случае
        """
        try:
            for proc in psutil.process_iter(['name']):
                try:
                    if 'steam' in proc.info['name'].lower():
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return False
        except Exception as e:
            logger.error(f"Ошибка проверки Steam: {e}")
            return False
    
    def fetch_download_info(self) -> None:
        """
        Получает актуальную информацию о загрузке.
        """
        # Проверка что Steam запущен
        if not self.check_steam_running():
            self.download_status = "Steam не запущен"
            self.download_speed = 0.0
            logger.warning("⚠️  Steam не запущен")
            return
        
        # Получение данных из логов
        log_data = self._parse_content_log()
        
        if not log_data:
            self.download_status = "логи недоступны"
            self.download_speed = 0.0
            logger.warning("⚠️  Не удалось прочитать логи Steam")
            return
        
        # Обновление информации
        self.current_game = log_data['game_name']
        self.download_status = log_data['status']
        self.download_speed = self.calculate_download_speed(log_data)
        
        logger.debug(
            f"Обновлено: игра={self.current_game}, "
            f"статус={self.download_status}, скорость={self.download_speed:.2f} MB/s"
        )
    
    def print_status(self) -> None:
        """
        Выводит текущий статус загрузки в консоль.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Форматирование скорости
        if self.download_speed > 0:
            speed_str = f"{self.download_speed:.1f} MB/s"
        else:
            speed_str = "0.0 MB/s"
        
        # Вывод
        output = (
            f"[{timestamp}] Загрузка: \"{self.current_game}\" | "
            f"Скорость: {speed_str} | "
            f"Статус: {self.download_status}"
        )
        
        print(output)
        logger.info(output)
    
    def run(self) -> None:
        """
        Запускает мониторинг на 5 минут.
        """
        print("\n" + "=" * 80)
        print("🎮 STEAM DOWNLOAD MONITOR - Мониторинг загрузок игр")
        print("=" * 80)
        print(f"📍 Путь Steam: {self.steam_path}")
        print(f"⏱️  Мониторинг на {self.MONITOR_DURATION // 60} минут(ы)")
        print(f"📊 Интервал проверки: {self.INTERVAL} секунд")
        print("=" * 80 + "\n")
        
        if not self.steam_path:
            logger.error("❌ Невозможно продолжить без пути к Steam")
            return
        
        start_time = time.time()
        iteration = 0
        
        try:
            while True:
                elapsed = time.time() - start_time
                
                if elapsed >= self.MONITOR_DURATION:
                    break
                
                iteration += 1
                
                # Получение информации
                self.fetch_download_info()
                
                # Вывод статуса
                self.print_status()
                
                # Ожидание перед следующей проверкой
                if elapsed < self.MONITOR_DURATION:
                    remaining = self.MONITOR_DURATION - elapsed
                    wait_time = min(self.INTERVAL, remaining)
                    time.sleep(wait_time)
        
        except KeyboardInterrupt:
            print("\n\n⏹️  Мониторинг остановлен пользователем")
            logger.info("Мониторинг остановлен пользователем")
        
        except Exception as e:
            logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
            print(f"\n❌ Ошибка: {e}")
        
        finally:
            print("\n" + "=" * 80)
            print("✅ Мониторинг завершен")
            print("=" * 80 + "\n")
            logger.info("Мониторинг завершен")


# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

def main():
    """
    Основная функция.
    """
    try:
        monitor = SteamDownloadMonitor()
        monitor.run()
    except Exception as e:
        logger.critical(f"❌ Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
