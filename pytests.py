import pytest
import time
from knapsack import KnapsackSolver


class TestKnapsackSolver:
    @pytest.fixture
    def solver(self):
        """Создание экземпляра решателя"""
        return KnapsackSolver()

    @pytest.fixture
    def sample_items(self):
        """Тестовые предметы"""
        return [
            (1, "Ноутбук", 3.0, 500.0),
            (2, "Фотоаппарат", 1.0, 200.0),
            (3, "Книга", 2.0, 10.0),
            (4, "Золотой слиток", 5.0, 1000.0),
            (5, "Вода", 2.0, 5.0),
            (6, "Еда", 1.0, 20.0),
            (7, "Одежда", 2.0, 30.0),
            (8, "Аптечка", 1.0, 50.0)
        ]

    def test_solve_empty_items(self, solver):
        """Тест решения с пустым списком предметов"""
        result = solver.solve([], 10.0)

        assert result['method'] == 'Динамическое программирование'
        assert result['total_value'] == 0
        assert result['total_weight'] == 0
        assert result['selected_items'] == []
        assert result['execution_time'] == 0

    def test_solve_zero_weight(self, solver, sample_items):
        """Тест решения с нулевым максимальным весом"""
        result = solver.solve(sample_items, 0.0)

        assert result['method'] == 'Динамическое программирование'
        assert result['total_value'] == 0
        assert result['total_weight'] == 0
        assert result['selected_items'] == []
        assert result['execution_time'] >= 0

    def test_solve_small_weight(self, solver, sample_items):
        """Тест решения с маленьким максимальным весом"""
        result = solver.solve(sample_items, 1.0)

        assert result['method'] == 'Динамическое программирование'
        assert result['total_weight'] <= 1.0
        assert result['execution_time'] >= 0

        # С весом 1.0 должен быть выбран самый ценный предмет весом 1.0
        assert len(result['selected_items']) == 1
        # Это должен быть фотоаппарат (ID=2, вес=1, ценность=200)
        assert result['selected_items'][0] == 2
        assert result['total_value'] == 200.0

    def test_solve_optimal_solution(self, solver, sample_items):
        """Тест оптимального решения"""
        # При весе 10.0 оптимально взять:
        # Золотой слиток (5кг, 1000) + Ноутбук (3кг, 500) + Фотоаппарат (1кг, 200) + Аптечка (1кг, 50)
        # Итого: 10кг, 1750 ценности

        result = solver.solve(sample_items, 10.0)

        assert result['method'] == 'Динамическое программирование'
        assert abs(result['total_weight'] - 10.0) < 0.01
        assert result['total_value'] == 1750.0
        assert len(result['selected_items']) == 4
        assert result['execution_time'] >= 0

        # Проверяем, что выбраны правильные предметы
        selected_ids = set(result['selected_items'])
        expected_ids = {1, 2, 4, 8}  # Ноутбук, Фотоаппарат, Золотой слиток, Аптечка
        assert selected_ids == expected_ids

    def test_solve_large_weight(self, solver, sample_items):
        """Тест решения с большим максимальным весом (больше суммы всех предметов)"""
        total_weight = sum(item[2] for item in sample_items)  # 3+1+2+5+2+1+2+1 = 17

        result = solver.solve(sample_items, total_weight + 5.0)

        assert result['method'] == 'Динамическое программирование'
        assert abs(result['total_weight'] - total_weight) < 0.01
        assert result['total_value'] == sum(item[3] for item in sample_items)  # 1815
        assert len(result['selected_items']) == len(sample_items)
        assert result['execution_time'] >= 0

    def test_solve_duplicate_items(self, solver):
        """Тест решения с дублирующимися предметами"""
        items = [
            (1, "Предмет A", 2.0, 100.0),
            (2, "Предмет B", 3.0, 150.0),
            (3, "Предмет A дубль", 2.0, 100.0),  # Дубликат по весу и ценности
            (4, "Предмет C", 4.0, 200.0)
        ]

        result = solver.solve(items, 4.0)

        assert result['method'] == 'Динамическое программирование'
        assert result['total_weight'] <= 4.0

        # При весе 4.0 оптимально взять Предмет C (4кг, 200)
        # Или два Предмета A (2+2=4кг, 100+100=200)
        # Алгоритм должен выбрать один из этих вариантов
        assert result['total_value'] == 200.0

    def test_solve_fractional_weights(self, solver):
        """Тест решения с дробными весами"""
        items = [
            (1, "Предмет A", 1.5, 150.0),
            (2, "Предмет B", 2.3, 230.0),
            (3, "Предмет C", 0.7, 70.0),
            (4, "Предмет D", 3.1, 310.0)
        ]

        result = solver.solve(items, 4.0)

        assert result['method'] == 'Динамическое программирование'
        assert result['total_weight'] <= 4.0
        assert result['execution_time'] >= 0

        # Проверяем, что вес не превышает максимальный
        assert result['total_weight'] <= 4.0

    def test_solve_performance(self, solver):
        """Тест производительности"""
        # Создаем много предметов для теста производительности
        items = []
        for i in range(20):  # 20 предметов
            weight = (i % 5) + 1.0  # Веса от 1 до 5
            value = i * 10.0 + 100.0  # Ценности от 100 до 290
            items.append((i + 1, f"Предмет {i + 1}", weight, value))

        start_time = time.time()
        result = solver.solve(items, 25.0)
        end_time = time.time()

        assert result['method'] == 'Динамическое программирование'
        assert result['total_weight'] <= 25.0
        assert result['execution_time'] >= 0

        # Проверяем, что время выполнения разумное
        actual_time = end_time - start_time
        assert actual_time < 5.0  # Не должно занимать больше 5 секунд

    def test_solve_single_item(self, solver):
        """Тест решения с одним предметом"""
        items = [
            (1, "Единственный предмет", 5.0, 500.0)
        ]

        # Вес меньше веса предмета
        result1 = solver.solve(items, 3.0)
        assert result1['total_value'] == 0
        assert result1['selected_items'] == []

        # Вес больше веса предмета
        result2 = solver.solve(items, 10.0)
        assert result2['total_value'] == 500.0
        assert result2['selected_items'] == [1]
        assert result2['total_weight'] == 5.0

    def test_solve_negative_values(self, solver):
        """Тест решения с отрицательными ценностями (не должно быть в реальности)"""
        items = [
            (1, "Предмет с отрицательной ценностью", 2.0, -100.0),
            (2, "Нормальный предмет", 1.0, 50.0)
        ]

        result = solver.solve(items, 3.0)

        # Алгоритм должен выбрать только нормальный предмет
        # или ничего, если отрицательные предметы ухудшают решение
        assert result['total_weight'] <= 3.0
        assert result['total_value'] >= 0  # Не должно быть отрицательным
