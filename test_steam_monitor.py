#!/usr/bin/env python3
"""
Примеры использования и тесты для Steam Download Monitor
"""

import sys
import time
from pathlib import Path

# Добавляем текущую директорию в путь
sys.path.insert(0, str(Path(__file__).parent))


def test_import():
    """Тест импорта модулей."""
    print("🧪 Тест 1: Импорт необходимых модулей")
    
    try:
        import psutil
        print(f"  ✅ psutil версия {psutil.__version__}")
    except ImportError as e:
        print(f"  ❌ Ошибка: {e}")
        print("  Установите: pip install psutil")
        return False
    
    try:
        import platform
        print(f"  ✅ platform доступен")
    except ImportError as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    try:
        import logging
        print(f"  ✅ logging доступен")
    except ImportError as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    print()
    return True


def test_steam_path_detection():
    """Тест определения пути Steam."""
    print("🧪 Тест 2: Определение пути Steam")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        
        if monitor.steam_path:
            print(f"  ✅ Путь найден: {monitor.steam_path}")
            return True
        else:
            print(f"  ⚠️  Путь не найден (Steam может быть не установлен)")
            return False
    
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    finally:
        print()


def test_steam_running():
    """Тест проверки запущен ли Steam."""
    print("🧪 Тест 3: Проверка запущен ли Steam")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        is_running = monitor.check_steam_running()
        
        if is_running:
            print(f"  ✅ Steam запущен")
        else:
            print(f"  ⚠️  Steam не запущен или недоступен")
        
        return True
    
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    finally:
        print()


def test_log_parsing():
    """Тест парсинга логов."""
    print("🧪 Тест 4: Парсинг логов Steam")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        log_data = monitor._parse_content_log()
        
        if log_data:
            print(f"  ✅ Логи успешно прочитаны:")
            print(f"     Игра: {log_data.get('game_name', 'N/A')}")
            print(f"     Статус: {log_data.get('status', 'N/A')}")
            print(f"     Загружено: {log_data.get('downloaded_bytes', 0)} байт")
            return True
        else:
            print(f"  ⚠️  Логи недоступны")
            return False
    
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    finally:
        print()


def test_byte_conversion():
    """Тест конвертации байтов."""
    print("🧪 Тест 5: Конвертация единиц")
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        test_cases = [
            ('100', 'B', 100),
            ('10', 'KB', 10240),
            ('5', 'MB', 5242880),
            ('2', 'GB', 2147483648),
            ('1', 'TB', 1099511627776),
        ]
        
        all_passed = True
        
        for value, unit, expected in test_cases:
            result = SteamDownloadMonitor._convert_to_bytes(value, unit)
            passed = result == expected
            status = "✅" if passed else "❌"
            print(f"  {status} {value} {unit} = {result} байт (ожидается {expected})")
            all_passed = all_passed and passed
        
        return all_passed
    
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    finally:
        print()


def test_advanced_monitor():
    """Тест продвинутого монитора."""
    print("🧪 Тест 6: Advanced Steam Monitor")
    
    try:
        from steam_monitor_advanced import AdvancedSteamMonitor
        
        monitor = AdvancedSteamMonitor()
        
        if monitor.steam_path:
            print(f"  ✅ Steam найден: {monitor.steam_path}")
            
            # Получение информации о сети
            net_stats = monitor.get_steam_network_stats()
            if net_stats:
                print(f"  ✅ Статистика сети доступна (PID: {net_stats['pid']})")
            else:
                print(f"  ⚠️  Статистика сети недоступна")
            
            # Получение имени игры
            game_name = monitor.parse_current_game_from_logs()
            print(f"  ✅ Игра: {game_name}")
            
            # Получение статуса
            status = monitor.parse_download_status_from_logs()
            print(f"  ✅ Статус: {status}")
            
            return True
        else:
            print(f"  ⚠️  Steam не найден")
            return False
    
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False
    
    finally:
        print()


def example_simple_monitoring():
    """Пример простого мониторинга."""
    print("📋 Пример 1: Простой мониторинг (2 итерации)")
    print()
    
    try:
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        
        # Изменяем длительность для примера
        monitor.MONITOR_DURATION = 120  # 2 минуты
        monitor.INTERVAL = 60  # 60 секунд между проверками
        
        print("Запуск мониторинга...")
        print("(Нажмите Ctrl+C для остановки)\n")
        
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
        return True
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Остановлено пользователем\n")
        return True
    except Exception as e:
        print(f"\n❌ Ошибка: {e}\n")
        return False


def example_json_output():
    """Пример вывода в JSON формате."""
    print("📋 Пример 2: JSON вывод")
    print()
    
    try:
        import json
        from steam_download_monitor import SteamDownloadMonitor
        
        monitor = SteamDownloadMonitor()
        monitor.fetch_download_info()
        
        data = {
            'timestamp': __import__('datetime').datetime.now().isoformat(),
            'game': monitor.current_game,
            'speed_mb_s': round(monitor.download_speed, 2),
            'status': monitor.download_status
        }
        
        print(json.dumps(data, indent=2, ensure_ascii=False))
        print("\n✅ JSON пример завершен\n")
        return True
    
    except Exception as e:
        print(f"\n❌ Ошибка: {e}\n")
        return False


def run_all_tests():
    """Запускает все тесты."""
    print("\n" + "=" * 80)
    print("🧪 ЗАПУСК ТЕСТОВ STEAM DOWNLOAD MONITOR")
    print("=" * 80 + "\n")
    
    tests = [
        ("Импорт модулей", test_import),
        ("Определение пути Steam", test_steam_path_detection),
        ("Проверка Steam", test_steam_running),
        ("Парсинг логов", test_log_parsing),
        ("Конвертация байтов", test_byte_conversion),
        ("Advanced Monitor", test_advanced_monitor),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Неожиданная ошибка в {test_name}: {e}\n")
            results.append((test_name, False))
    
    # Итоги
    print("=" * 80)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТОВ")
    print("=" * 80 + "\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ ПРОЙДЕН" if result else "⚠️  ПРОПУЩЕН"
        print(f"{status}: {test_name}")
    
    print(f"\nВсего: {passed}/{total}\n")
    
    return passed == total


def main():
    """Главная функция."""
    import platform
    
    print(f"\n🖥️  ОС: {platform.system()} {platform.release()}")
    print(f"🐍 Python: {platform.python_version()}\n")
    
    print("Выберите действие:")
    print("1 - Запустить все тесты")
    print("2 - Пример простого мониторинга (2 минуты)")
    print("3 - Пример JSON вывода")
    print("4 - Запустить основной скрипт (5 минут)")
    print("0 - Выход")
    print()
    
    choice = input("Ваш выбор (0-4): ").strip()
    
    print()
    
    if choice == "1":
        success = run_all_tests()
        return 0 if success else 1
    
    elif choice == "2":
        return 0 if example_simple_monitoring() else 1
    
    elif choice == "3":
        return 0 if example_json_output() else 1
    
    elif choice == "4":
        try:
            from steam_download_monitor import SteamDownloadMonitor
            monitor = SteamDownloadMonitor()
            monitor.run()
            return 0
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return 1
    
    elif choice == "0":
        print("До свидания!")
        return 0
    
    else:
        print("❌ Неверный выбор")
        return 1


if __name__ == "__main__":
    sys.exit(main())
