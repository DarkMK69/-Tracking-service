#!/usr/bin/env python3
"""
Примеры расширения и интеграции Steam Download Monitor

Этот файл содержит примеры того, как использовать и расширять основной скрипт.
"""

import json
import time
from datetime import datetime
from pathlib import Path


# ============================================================================
# ПРИМЕР 1: Сохранение данных в CSV
# ============================================================================

def example_save_to_csv():
    """
    Пример: Сохранение истории загрузок в CSV файл.
    """
    print("=" * 80)
    print("ПРИМЕР 1: Сохранение в CSV файл")
    print("=" * 80 + "\n")
    
    try:
        import csv
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        csv_file = Path('steam_downloads.csv')
        
        # Создаем CSV файл если его нет
        if not csv_file.exists():
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Время', 'Игра', 'Скорость (MB/s)', 'Статус'])
        
        # Добавляем запись
        monitor.fetch_download_info()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                monitor.current_game,
                f"{monitor.download_speed:.2f}",
                monitor.download_status
            ])
        
        print(f"✅ Данные сохранены в {csv_file}\n")
        
        # Показываем последние строки
        with open(csv_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            print("Последние 5 записей:")
            for line in lines[-5:]:
                print(f"  {line.strip()}")
        
        print()
    
    except Exception as e:
        print(f"❌ Ошибка: {e}\n")


# ============================================================================
# ПРИМЕР 2: Сохранение данных в JSON
# ============================================================================

def example_save_to_json():
    """
    Пример: Сохранение истории загрузок в JSON файл.
    """
    print("=" * 80)
    print("ПРИМЕР 2: Сохранение в JSON файл")
    print("=" * 80 + "\n")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        json_file = Path('steam_downloads.json')
        
        # Загружаем существующие данные
        if json_file.exists():
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            data = {'downloads': []}
        
        # Добавляем новую запись
        monitor.fetch_download_info()
        
        data['downloads'].append({
            'timestamp': datetime.now().isoformat(),
            'game': monitor.current_game,
            'speed_mb_s': round(monitor.download_speed, 2),
            'status': monitor.download_status
        })
        
        # Сохраняем обновленные данные
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Данные сохранены в {json_file}\n")
        
        # Показываем последние записи
        print("Последние 3 записи:")
        for record in data['downloads'][-3:]:
            print(f"  {record['timestamp']}: {record['game']} "
                  f"({record['speed_mb_s']} MB/s) - {record['status']}")
        
        print()
    
    except Exception as e:
        print(f"❌ Ошибка: {e}\n")


# ============================================================================
# ПРИМЕР 3: Мониторинг с пользовательскими интервалами
# ============================================================================

def example_custom_intervals():
    """
    Пример: Мониторинг с пользовательскими параметрами.
    """
    print("=" * 80)
    print("ПРИМЕР 3: Мониторинг с пользовательскими интервалами")
    print("=" * 80 + "\n")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        # Создаем монитор с пользовательскими параметрами
        monitor = SteamDownloadMonitor()
        
        # Изменяем параметры
        monitor.MONITOR_DURATION = 180  # 3 минуты вместо 5
        monitor.INTERVAL = 30  # Проверка каждые 30 секунд вместо 60
        
        print(f"⏱️  Длительность: {monitor.MONITOR_DURATION} сек ({monitor.MONITOR_DURATION // 60} мин)")
        print(f"📊 Интервал проверки: {monitor.INTERVAL} сек")
        print(f"📍 Путь Steam: {monitor.steam_path}\n")
        
        if not monitor.steam_path:
            print("⚠️  Steam не найден\n")
            return
        
        print("Мониторинг в течение 3 минут (для полного мониторинга измените параметры):\n")
        
        start = time.time()
        iteration = 0
        
        while time.time() - start < monitor.MONITOR_DURATION:
            iteration += 1
            
            monitor.fetch_download_info()
            monitor.print_status()
            
            elapsed = time.time() - start
            remaining = monitor.MONITOR_DURATION - elapsed
            
            if remaining > 0:
                wait_time = min(monitor.INTERVAL, remaining)
                time.sleep(wait_time)
        
        print("\n✅ Пример завершен\n")
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Остановлено пользователем\n")
    except Exception as e:
        print(f"❌ Ошибка: {e}\n")


# ============================================================================
# ПРИМЕР 4: Фильтрация и анализ данных
# ============================================================================

def example_data_analysis():
    """
    Пример: Анализ данных о загрузке.
    """
    print("=" * 80)
    print("ПРИМЕР 4: Анализ истории загрузок")
    print("=" * 80 + "\n")
    
    try:
        json_file = Path('steam_downloads.json')
        
        if not json_file.exists():
            print("⚠️  Нет файла steam_downloads.json")
            print("Сначала запустите пример 2 для создания файла\n")
            return
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not data.get('downloads'):
            print("❌ Нет данных для анализа\n")
            return
        
        downloads = data['downloads']
        
        # Анализ
        games = {}
        total_speed = 0
        max_speed = 0
        
        for record in downloads:
            game = record.get('game', 'Unknown')
            speed = record.get('speed_mb_s', 0)
            
            if game not in games:
                games[game] = {'count': 0, 'total_speed': 0, 'max_speed': 0}
            
            games[game]['count'] += 1
            games[game]['total_speed'] += speed
            games[game]['max_speed'] = max(games[game]['max_speed'], speed)
            
            total_speed += speed
            max_speed = max(max_speed, speed)
        
        # Вывод результатов
        print(f"📊 Всего записей: {len(downloads)}")
        print(f"📈 Максимальная скорость: {max_speed:.2f} MB/s")
        print(f"📊 Средняя скорость: {total_speed / len(downloads):.2f} MB/s\n")
        
        print("📦 Статистика по играм:\n")
        
        for game, stats in sorted(games.items(), 
                                 key=lambda x: x[1]['total_speed'], 
                                 reverse=True):
            avg_speed = stats['total_speed'] / stats['count']
            print(f"  {game}")
            print(f"    Записей: {stats['count']}")
            print(f"    Макс скорость: {stats['max_speed']:.2f} MB/s")
            print(f"    Средняя скорость: {avg_speed:.2f} MB/s\n")
        
        print()
    
    except Exception as e:
        print(f"❌ Ошибка: {e}\n")


# ============================================================================
# ПРИМЕР 5: Отправка уведомлений
# ============================================================================

def example_notifications():
    """
    Пример: Отправка уведомлений при изменении статуса.
    """
    print("=" * 80)
    print("ПРИМЕР 5: Система уведомлений")
    print("=" * 80 + "\n")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        class NotificationMonitor(SteamDownloadMonitor):
            """Монитор с уведомлениями."""
            
            def __init__(self):
                super().__init__()
                self.last_game = None
                self.last_status = None
            
            def check_for_notifications(self):
                """Проверяет нужно ли отправить уведомление."""
                
                # Уведомление при смене игры
                if self.current_game != self.last_game and self.last_game is not None:
                    self._notify(f"Смена игры: {self.current_game}")
                    self.last_game = self.current_game
                
                # Уведомление при смене статуса
                if self.download_status != self.last_status and self.last_status is not None:
                    self._notify(f"Статус изменился: {self.download_status}")
                    self.last_status = self.download_status
                
                # Инициализация при первом запуске
                if self.last_game is None:
                    self.last_game = self.current_game
                    self.last_status = self.download_status
            
            def _notify(self, message):
                """Отправляет уведомление."""
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                notification = f"[{timestamp}] 🔔 {message}"
                print(notification)
        
        monitor = NotificationMonitor()
        
        print(f"📍 Путь Steam: {monitor.steam_path}\n")
        
        if not monitor.steam_path:
            print("⚠️  Steam не найден\n")
            return
        
        # Симуляция мониторинга с уведомлениями
        print("Система уведомлений готова\n")
        
        for i in range(3):
            monitor.fetch_download_info()
            monitor.check_for_notifications()
            monitor.print_status()
            
            if i < 2:
                print("⏳ Ожидание 5 секунд...\n")
                time.sleep(5)
        
        print("\n✅ Пример завершен\n")
    
    except Exception as e:
        print(f"❌ Ошибка: {e}\n")


# ============================================================================
# ПРИМЕР 6: Экспорт в различные форматы
# ============================================================================

def example_export_formats():
    """
    Пример: Экспорт данных в различные форматы.
    """
    print("=" * 80)
    print("ПРИМЕР 6: Экспорт в различные форматы")
    print("=" * 80 + "\n")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        monitor.fetch_download_info()
        
        # JSON формат
        json_data = {
            'timestamp': datetime.now().isoformat(),
            'game': monitor.current_game,
            'speed_mb_s': round(monitor.download_speed, 2),
            'status': monitor.download_status
        }
        
        print("📋 JSON формат:")
        print(json.dumps(json_data, indent=2, ensure_ascii=False))
        print()
        
        # CSV формат
        print("📊 CSV формат:")
        csv_line = f"{json_data['timestamp']},{json_data['game']},{json_data['speed_mb_s']},{json_data['status']}"
        print(csv_line)
        print()
        
        # Текстовый формат
        print("📝 Текстовый формат:")
        text_output = f"""
Информация о загрузке Steam
Время: {json_data['timestamp']}
Игра: {json_data['game']}
Скорость: {json_data['speed_mb_s']} MB/s
Статус: {json_data['status']}
        """
        print(text_output)
    
    except Exception as e:
        print(f"❌ Ошибка: {e}\n")


# ============================================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ============================================================================

def main():
    """Запуск примеров."""
    
    print("\n" + "=" * 80)
    print("ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ И РАСШИРЕНИЯ STEAM DOWNLOAD MONITOR")
    print("=" * 80 + "\n")
    
    print("Доступные примеры:")
    print("1 - Сохранение в CSV")
    print("2 - Сохранение в JSON")
    print("3 - Пользовательские интервалы (3 минуты)")
    print("4 - Анализ истории загрузок")
    print("5 - Система уведомлений")
    print("6 - Экспорт в различные форматы")
    print("0 - Выход")
    print()
    
    choice = input("Выберите пример (0-6): ").strip()
    
    examples = {
        '1': example_save_to_csv,
        '2': example_save_to_json,
        '3': example_custom_intervals,
        '4': example_data_analysis,
        '5': example_notifications,
        '6': example_export_formats,
    }
    
    if choice == '0':
        print("До свидания!")
        return
    
    if choice in examples:
        try:
            examples[choice]()
        except KeyboardInterrupt:
            print("\n\n⏹️  Остановлено пользователем\n")
        except Exception as e:
            print(f"\n❌ Ошибка: {e}\n")
    else:
        print("❌ Неверный выбор\n")


if __name__ == "__main__":
    main()
