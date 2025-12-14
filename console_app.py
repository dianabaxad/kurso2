import os
import sys
from database import Database
from knapsack import KnapsackSolver


class ConsoleApp:
    def __init__(self):
        self.db = Database()
        self.solver = KnapsackSolver()
        self.load_test_data()

    def clear_screen(self):
        """Очистка экрана консоли"""
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header(self, title):
        """Вывод заголовка"""
        print("\n" + "=" * 60)
        print(f" {title}")
        print("=" * 60)

    def print_menu(self):
        """Вывод главного меню"""
        self.clear_screen()
        self.print_header("ЗАДАЧА О РЮКЗАКЕ - ДИНАМИЧЕСКОЕ ПРОГРАММИРОВАНИЕ")
        print("1. Просмотреть все предметы")
        print("2. Добавить предмет")
        print("3. Редактировать предмет")
        print("4. Удалить предмет")
        print("5. Решить задачу о рюкзаке (Динамическое программирование)")
        print("6. История решений")
        print("7. Загрузить тестовые данные")
        print("8. Очистить все данные")
        print("0. Выход")
        print("-" * 60)

    def load_test_data(self):
        """Загрузка тестовых данных если база пуста"""
        items = self.db.get_all_items()
        if not items:
            test_items = [
                ("Ноутбук", 3, 500),
                ("Фотоаппарат", 1, 200),
                ("Книга", 2, 10),
                ("Золотой слиток", 5, 1000),
                ("Вода", 2, 5),
                ("Еда", 1, 20),
                ("Одежда", 2, 30),
                ("Аптечка", 1, 50)
            ]

            for name, weight, value in test_items:
                self.db.add_item(name, weight, value)

    def show_all_items(self):
        """Показать все предметы"""
        self.print_header("ВСЕ ПРЕДМЕТЫ")

        items = self.db.get_all_items()
        if not items:
            print("В базе данных нет предметов")
            return

        print(f"{'ID':<5} {'Название':<20} {'Вес':<10} {'Ценность':<10} {'Ценность/Вес':<10}")
        print("-" * 70)

        total_weight = 0
        total_value = 0

        for item in items:
            item_id, name, weight, value, created_at = item
            ratio = value / weight if weight > 0 else 0
            print(f"{item_id:<5} {name:<20} {weight:<10.2f} {value:<10.2f} {ratio:<10.2f}")
            total_weight += weight
            total_value += value

        print("-" * 70)
        print(f"{'ИТОГО:':<26} {total_weight:<10.2f} {total_value:<10.2f}")

    def add_item(self):
        """Добавить новый предмет"""
        self.print_header("ДОБАВЛЕНИЕ ПРЕДМЕТА")

        name = input("Введите название предмета: ").strip()
        if not name:
            print("Ошибка: название не может быть пустым")
            return

        try:
            weight = float(input("Введите вес предмета: "))
            value = float(input("Введите ценность предмета: "))

            if weight <= 0:
                print("Ошибка: вес должен быть > 0")
                return

            if value < 0:
                print("Ошибка: ценность должна быть >= 0")
                return

            self.db.add_item(name, weight, value)
            print(f"✓ Предмет '{name}' успешно добавлен!")

        except ValueError:
            print("Ошибка: введите числовые значения для веса и ценности")

    def edit_item(self):
        """Редактировать существующий предмет"""
        self.show_all_items()

        try:
            item_id = int(input("\nВведите ID предмета для редактирования: "))
            item = self.db.get_item_by_id(item_id)

            if not item:
                print(f"Ошибка: предмет с ID {item_id} не найден")
                return

            print(f"\nРедактирование предмета: {item[1]}")
            print(f"Текущий вес: {item[2]}, Текущая ценность: {item[3]}")

            name = input(f"Новое название (Enter для сохранения '{item[1]}'): ").strip()
            if not name:
                name = item[1]

            weight_str = input(f"Новый вес (Enter для сохранения {item[2]}): ").strip()
            weight = float(weight_str) if weight_str else item[2]

            value_str = input(f"Новая ценность (Enter для сохранения {item[3]}): ").strip()
            value = float(value_str) if value_str else item[3]

            if weight <= 0:
                print("Ошибка: вес должен быть > 0")
                return

            if value < 0:
                print("Ошибка: ценность должна быть >= 0")
                return

            self.db.update_item(item_id, name, weight, value)
            print(f"✓ Предмет с ID {item_id} успешно обновлен!")

        except ValueError:
            print("Ошибка: введите корректные значения")

    def delete_item(self):
        """Удалить предмет"""
        self.show_all_items()

        try:
            item_id = int(input("\nВведите ID предмета для удаления: "))
            item = self.db.get_item_by_id(item_id)

            if not item:
                print(f"Ошибка: предмет с ID {item_id} не найден")
                return

            confirm = input(f"Вы уверены, что хотите удалить предмет '{item[1]}'? (y/n): ").strip().lower()
            if confirm == 'y':
                self.db.delete_item(item_id)
                print(f"✓ Предмет '{item[1]}' успешно удален!")
            else:
                print("Удаление отменено")

        except ValueError:
            print("Ошибка: введите корректный ID")

    def solve_knapsack(self):
        """Решить задачу о рюкзаке с помощью динамического программирования"""
        self.print_header("РЕШЕНИЕ ЗАДАЧИ О РЮКЗАКЕ")

        items = self.db.get_all_items()
        if not items:
            print("Ошибка: нет предметов для решения задачи")
            return

        # Показываем предметы
        print("Доступные предметы:")
        print(f"{'ID':<5} {'Название':<20} {'Вес':<10} {'Ценность':<10} {'Ценность/Вес':<10}")
        print("-" * 70)

        for item in items:
            item_id, name, weight, value, created_at = item
            ratio = value / weight if weight > 0 else 0
            print(f"{item_id:<5} {name:<20} {weight:<10.2f} {value:<10.2f} {ratio:<10.2f}")

        print("-" * 70)

        try:
            # Ввод максимального веса
            while True:
                max_weight_input = input("\nВведите максимальный вес рюкзака: ").strip()
                try:
                    max_weight = float(max_weight_input)
                    if max_weight <= 0:
                        print("Ошибка: максимальный вес должен быть > 0")
                        continue
                    break
                except ValueError:
                    print("Ошибка: введите числовое значение")

            print("\n" + "=" * 60)
            print(" РЕШАЕМ ЗАДАЧУ...")
            print("=" * 60)

            # Решение задачи
            result = self.solver.solve(items, max_weight)

            # Сохранение решения
            self.db.save_solution(
                max_weight,
                result['total_value'],
                result['total_weight'],
                result['execution_time'],
                result['selected_items']
            )

            # Вывод результатов
            self.print_header("РЕЗУЛЬТАТЫ РЕШЕНИЯ")
            print(f"Алгоритм: {result['method']}")
            print(f"Максимальный вес: {max_weight}")
            print(f"Общая ценность: {result['total_value']:.2f}")
            print(f"Общий вес: {result['total_weight']:.2f}")
            print(f"Время выполнения: {result['execution_time']:.6f} секунд")
            print(f"Количество выбранных предметов: {len(result['selected_items'])}")

            # Подробная информация о выбранных предметах
            if result['selected_items']:
                print("\nВЫБРАННЫЕ ПРЕДМЕТЫ:")
                print(f"{'ID':<5} {'Название':<20} {'Вес':<10} {'Ценность':<10}")
                print("-" * 50)

                total_selected_weight = 0
                total_selected_value = 0

                for item_id in result['selected_items']:
                    item = self.db.get_item_by_id(item_id)
                    if item:
                        item_id, name, weight, value, created_at = item
                        print(f"{item_id:<5} {name:<20} {weight:<10.2f} {value:<10.2f}")
                        total_selected_weight += weight
                        total_selected_value += value

                print("-" * 50)
                print(f"{'ИТОГО:':<26} {total_selected_weight:<10.2f} {total_selected_value:<10.2f}")

                # Показываем неиспользованные предметы
                all_item_ids = {item[0] for item in items}
                unused_item_ids = all_item_ids - set(result['selected_items'])

                if unused_item_ids:
                    print("\nНЕИСПОЛЬЗОВАННЫЕ ПРЕДМЕТЫ:")
                    unused_weight = 0
                    unused_value = 0

                    for item_id in unused_item_ids:
                        item = self.db.get_item_by_id(item_id)
                        if item:
                            item_id, name, weight, value, created_at = item
                            print(f"{item_id:<5} {name:<20} {weight:<10.2f} {value:<10.2f}")
                            unused_weight += weight
                            unused_value += value

                    print("-" * 50)
                    print(f"{'ИТОГО:':<26} {unused_weight:<10.2f} {unused_value:<10.2f}")

                    # Статистика использования
                    utilization = (total_selected_weight / max_weight) * 100 if max_weight > 0 else 0
                    print(f"\nИспользование вместимости рюкзака: {utilization:.1f}%")
            else:
                print("\nНе удалось выбрать ни одного предмета в рамках ограничения по весу")

        except Exception as e:
            print(f"\n✗ Произошла ошибка при решении: {e}")
            print("Проверьте входные данные и попробуйте снова")

    def show_history(self):
        """Показать историю решений"""
        self.print_header("ИСТОРИЯ РЕШЕНИЙ")

        history = self.db.get_solution_history()
        if not history:
            print("История решений пуста")
            return

        print(f"{'ID':<5} {'Макс.вес':<10} {'Ценность':<10} {'Вес':<10} {'Время(с)':<12} {'Предметы'}")
        print("-" * 80)

        for record in history:
            solution_id, max_weight, total_value, total_weight, exec_time, created_at, item_names = record
            items_display = item_names if item_names else "нет"
            print(
                f"{solution_id:<5} {max_weight:<10.2f} {total_value:<10.2f} {total_weight:<10.2f} {exec_time:<12.6f} {items_display}")

    def load_test_data_menu(self):
        """Загрузить тестовые данные"""
        self.print_header("ЗАГРУЗКА ТЕСТОВЫХ ДАННЫХ")

        items = self.db.get_all_items()
        if items:
            confirm = input("В базе уже есть данные. Перезаписать? (y/n): ").strip().lower()
            if confirm != 'y':
                print("Операция отменена")
                return

        self.db.clear_all_items()
        self.load_test_data()
        print("✓ Тестовые данные успешно загружены!")

    def clear_all_data(self):
        """Очистить все данные"""
        self.print_header("ОЧИСТКА ВСЕХ ДАННЫХ")

        confirm = input("Вы уверены, что хотите удалить ВСЕ данные? (y/n): ").strip().lower()
        if confirm == 'y':
            self.db.clear_all_items()
            print("✓ Все данные успешно удалены!")
        else:
            print("Операция отменена")

    def run(self):
        """Запуск главного цикла приложения"""
        while True:
            self.print_menu()
            choice = input("Выберите действие (0-8): ").strip()

            if choice == '0':
                print("\nВыход из программы...")
                break
            elif choice == '1':
                self.show_all_items()
            elif choice == '2':
                self.add_item()
            elif choice == '3':
                self.edit_item()
            elif choice == '4':
                self.delete_item()
            elif choice == '5':
                self.solve_knapsack()
            elif choice == '6':
                self.show_history()
            elif choice == '7':
                self.load_test_data_menu()
            elif choice == '8':
                self.clear_all_data()
            else:
                print("Ошибка: неверный выбор. Попробуйте снова.")

            if choice != '0':
                input("\nНажмите Enter для продолжения...")


def main():
    """Точка входа в приложение"""
    app = ConsoleApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\nПрограмма завершена пользователем")
    except Exception as e:
        print(f"\nПроизошла непредвиденная ошибка: {e}")
        input("Нажмите Enter для выхода...")


if __name__ == "__main__":
    main()