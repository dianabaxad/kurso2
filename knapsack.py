import time


class KnapsackSolver:
    @staticmethod
    def dynamic_programming(items, max_weight):
        """Динамическое программирование для задачи о рюкзаке"""
        start_time = time.time()

        if not items:
            return {
                'method': 'Динамическое программирование',
                'total_value': 0,
                'total_weight': 0,
                'selected_items': [],
                'execution_time': 0
            }

        n = len(items)

        # Масштабируем веса до целых чисел для точности
        # Используем множитель 100 для точности до 0.01
        scale_factor = 100
        scaled_max_weight = int(max_weight * scale_factor)

        # Проверяем, чтобы scaled_max_weight был разумного размера
        if scaled_max_weight > 10000:  # Ограничиваем размер таблицы
            print(f"Внимание: максимальный вес слишком большой. Масштабированный вес: {scaled_max_weight}")
            print("Уменьшите точность или максимальный вес")
            return {
                'method': 'Динамическое программирование',
                'total_value': 0,
                'total_weight': 0,
                'selected_items': [],
                'execution_time': 0
            }

        # Создаем таблицу для ДП
        # dp[i][w] - максимальная ценность для первых i предметов с ограничением по весу w
        dp = [[0] * (scaled_max_weight + 1) for _ in range(n + 1)]

        # Заполняем таблицу
        for i in range(1, n + 1):
            item_id, name, weight, value = items[i - 1]
            scaled_weight = int(weight * scale_factor)

            for w in range(scaled_max_weight + 1):
                if scaled_weight <= w:
                    # Выбираем максимум: не брать предмет или взять его
                    dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - scaled_weight] + value)
                else:
                    # Не можем взять предмет из-за веса
                    dp[i][w] = dp[i - 1][w]

        # Максимальная ценность
        total_value = dp[n][scaled_max_weight]

        # Восстанавливаем выбранные предметы
        w = scaled_max_weight
        selected_items = []
        total_weight = 0

        for i in range(n, 0, -1):
            # Если значение изменилось, значит предмет i был взят
            if dp[i][w] != dp[i - 1][w]:
                item_id, name, weight, value = items[i - 1]
                scaled_weight = int(weight * scale_factor)
                selected_items.append(item_id)
                total_weight += weight
                w -= scaled_weight

        # Переворачиваем список, так как восстанавливали с конца
        selected_items.reverse()

        execution_time = time.time() - start_time

        return {
            'method': 'Динамическое программирование',
            'total_value': total_value,
            'total_weight': total_weight,
            'selected_items': selected_items,
            'execution_time': execution_time
        }

    @staticmethod
    def solve(items, max_weight):
        """Основной метод решения - только динамическое программирование"""
        return KnapsackSolver.dynamic_programming(items, max_weight)