import sys
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QLineEdit, QDoubleSpinBox,
    QMessageBox, QGroupBox, QHeaderView, QTextEdit, QSplitter,
    QComboBox, QSpinBox, QTabWidget, QProgressBar
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont


class MainWindow(QMainWindow):
    def __init__(self, db, solver):
        super().__init__()
        self.db = db
        self.solver = solver
        self.init_ui()
        self.load_items()
        self.load_history()

    def init_ui(self):
        self.setWindowTitle("Задача о рюкзаке - Динамическое программирование")
        self.setGeometry(100, 100, 1200, 800)

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Главный layout
        main_layout = QVBoxLayout(central_widget)

        # Разделитель
        splitter = QSplitter(Qt.Horizontal)

        # Левая панель - предметы
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Группа добавления предмета
        add_group = QGroupBox("Добавить новый предмет")
        add_layout = QVBoxLayout()

        # Поля ввода
        input_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Название")
        self.weight_input = QDoubleSpinBox()
        self.weight_input.setRange(0.1, 1000)
        self.weight_input.setValue(1.0)
        self.weight_input.setSuffix(" кг")
        self.value_input = QDoubleSpinBox()
        self.value_input.setRange(0, 100000)
        self.value_input.setValue(100)
        self.value_input.setPrefix("Ценность: ")

        input_layout.addWidget(QLabel("Название:"))
        input_layout.addWidget(self.name_input)
        input_layout.addWidget(QLabel("Вес:"))
        input_layout.addWidget(self.weight_input)
        input_layout.addWidget(QLabel("Ценность:"))
        input_layout.addWidget(self.value_input)

        add_layout.addLayout(input_layout)

        # Кнопка добавления
        self.add_button = QPushButton("Добавить предмет")
        self.add_button.clicked.connect(self.add_item)
        add_layout.addWidget(self.add_button)

        add_group.setLayout(add_layout)
        left_layout.addWidget(add_group)

        # Таблица предметов
        left_layout.addWidget(QLabel("Список предметов:"))
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(["ID", "Название", "Вес", "Ценность"])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        left_layout.addWidget(self.items_table)

        # Кнопки управления предметами
        item_buttons_layout = QHBoxLayout()
        self.delete_button = QPushButton("Удалить выбранный")
        self.delete_button.clicked.connect(self.delete_selected_item)
        self.clear_button = QPushButton("Очистить все")
        self.clear_button.clicked.connect(self.clear_all_items)
        self.load_test_button = QPushButton("Загрузить примеры")
        self.load_test_button.clicked.connect(self.load_test_data)

        item_buttons_layout.addWidget(self.delete_button)
        item_buttons_layout.addWidget(self.clear_button)
        item_buttons_layout.addWidget(self.load_test_button)
        left_layout.addLayout(item_buttons_layout)

        # Правая панель - решение
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Группа решения
        solve_group = QGroupBox("Решение задачи о рюкзаке")
        solve_layout = QVBoxLayout()

        # Ввод максимального веса
        weight_layout = QHBoxLayout()
        weight_layout.addWidget(QLabel("Максимальный вес рюкзака:"))
        self.max_weight_input = QDoubleSpinBox()
        self.max_weight_input.setRange(0.1, 1000)
        self.max_weight_input.setValue(10.0)
        self.max_weight_input.setSuffix(" кг")
        weight_layout.addWidget(self.max_weight_input)
        weight_layout.addStretch()

        solve_layout.addLayout(weight_layout)

        # Кнопка решения
        self.solve_button = QPushButton("Решить задачу")
        self.solve_button.clicked.connect(self.solve_knapsack)
        self.solve_button.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        solve_layout.addWidget(self.solve_button)

        # Прогресс бар
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        solve_layout.addWidget(self.progress_bar)

        solve_group.setLayout(solve_layout)
        right_layout.addWidget(solve_group)

        # Поле результатов
        right_layout.addWidget(QLabel("Результаты:"))
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMaximumHeight(200)
        right_layout.addWidget(self.result_text)

        # Таблица выбранных предметов
        right_layout.addWidget(QLabel("Выбранные предметы:"))
        self.selected_table = QTableWidget()
        self.selected_table.setColumnCount(3)
        self.selected_table.setHorizontalHeaderLabels(["ID", "Название", "Вес"])
        self.selected_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        right_layout.addWidget(self.selected_table)

        # Таблица истории
        right_layout.addWidget(QLabel("История решений:"))
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["ID", "Макс. вес", "Ценность", "Вес", "Время"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        right_layout.addWidget(self.history_table)

        # Кнопка очистки истории
        self.clear_history_button = QPushButton("Очистить историю")
        self.clear_history_button.clicked.connect(self.clear_history)
        right_layout.addWidget(self.clear_history_button)

        # Добавляем панели в разделитель
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([500, 700])

        main_layout.addWidget(splitter)

        # Загрузка тестовых данных при запуске
        QTimer.singleShot(100, self.check_and_load_test_data)

    def check_and_load_test_data(self):
        """Проверить и загрузить тестовые данные если база пуста"""
        items = self.db.get_all_items()
        if not items:
            self.load_test_data()

    def load_test_data(self):
        """Загрузить тестовые данные"""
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

        self.load_items()
        QMessageBox.information(self, "Успех", "Тестовые данные загружены!")

    def load_items(self):
        """Загрузить предметы в таблицу"""
        items = self.db.get_all_items()
        self.items_table.setRowCount(len(items))

        for row, item in enumerate(items):
            item_id, name, weight, value, created_at = item

            # ID
            id_item = QTableWidgetItem(str(item_id))
            id_item.setFlags(id_item.flags() ^ Qt.ItemIsEditable)
            self.items_table.setItem(row, 0, id_item)

            # Название
            name_item = QTableWidgetItem(name)
            self.items_table.setItem(row, 1, name_item)

            # Вес
            weight_item = QTableWidgetItem(f"{weight:.2f}")
            self.items_table.setItem(row, 2, weight_item)

            # Ценность
            value_item = QTableWidgetItem(f"{value:.2f}")
            self.items_table.setItem(row, 3, value_item)

    def add_item(self):
        """Добавить новый предмет"""
        name = self.name_input.text().strip()
        weight = self.weight_input.value()
        value = self.value_input.value()

        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название предмета")
            return

        if weight <= 0:
            QMessageBox.warning(self, "Ошибка", "Вес должен быть больше 0")
            return

        if value < 0:
            QMessageBox.warning(self, "Ошибка", "Ценность не может быть отрицательной")
            return

        self.db.add_item(name, weight, value)
        self.load_items()

        # Очистка полей
        self.name_input.clear()
        self.weight_input.setValue(1.0)
        self.value_input.setValue(100)

        QMessageBox.information(self, "Успех", f"Предмет '{name}' добавлен!")

    def delete_selected_item(self):
        """Удалить выбранный предмет"""
        selected_rows = self.items_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Ошибка", "Выберите предмет для удаления")
            return

        row = selected_rows[0].row()
        item_id = int(self.items_table.item(row, 0).text())
        item_name = self.items_table.item(row, 1).text()

        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Удалить предмет '{item_name}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.db.delete_item(item_id)
            self.load_items()
            QMessageBox.information(self, "Успех", f"Предмет '{item_name}' удален!")

    def clear_all_items(self):
        """Очистить все предметы"""
        reply = QMessageBox.question(
            self, "Подтверждение",
            "Удалить ВСЕ предметы и историю?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self.db.clear_all_items()
            self.load_items()
            self.load_history()
            QMessageBox.information(self, "Успех", "Все данные очищены!")

    def solve_knapsack(self):
        """Решить задачу о рюкзаке"""
        items = self.db.get_all_items()
        if not items:
            QMessageBox.warning(self, "Ошибка", "Нет предметов для решения")
            return

        max_weight = self.max_weight_input.value()
        if max_weight <= 0:
            QMessageBox.warning(self, "Ошибка", "Максимальный вес должен быть больше 0")
            return

        # Показываем прогресс бар
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        # Эмулируем прогресс
        QTimer.singleShot(100, lambda: self.progress_bar.setValue(30))
        QTimer.singleShot(300, lambda: self.progress_bar.setValue(60))

        # Решаем задачу
        items_list = [(item[0], item[1], item[2], item[3]) for item in items]
        result = self.solver.solve(items_list, max_weight)

        # Завершаем прогресс
        self.progress_bar.setValue(100)
        QTimer.singleShot(500, lambda: self.progress_bar.setVisible(False))

        # Сохраняем решение
        self.db.save_solution(
            max_weight,
            result['total_value'],
            result['total_weight'],
            result['execution_time'],
            result['selected_items']
        )

        # Показываем результаты
        result_text = f"""
        АЛГОРИТМ: {result['method']}

        ПАРАМЕТРЫ:
        • Максимальный вес: {max_weight:.2f} кг
        • Общая ценность: {result['total_value']:.2f}
        • Использованный вес: {result['total_weight']:.2f} кг
        • Время решения: {result['execution_time']:.4f} сек
        • Выбрано предметов: {len(result['selected_items'])}
        """

        if max_weight > 0:
            utilization = (result['total_weight'] / max_weight) * 100
            result_text += f"• Использование рюкзака: {utilization:.1f}%\n"

        self.result_text.setText(result_text)

        # Показываем выбранные предметы
        self.show_selected_items(result['selected_items'], items_list)

        # Обновляем историю
        self.load_history()

        # Показываем сообщение об успехе
        QMessageBox.information(
            self, "Решение найдено",
            f"Задача решена успешно!\n"
            f"Ценность: {result['total_value']:.2f}\n"
            f"Вес: {result['total_weight']:.2f} кг"
        )

    def show_selected_items(self, selected_ids, all_items):
        """Показать выбранные предметы"""
        selected_items = []
        for item in all_items:
            if item[0] in selected_ids:
                selected_items.append(item)

        self.selected_table.setRowCount(len(selected_items))

        total_weight = 0
        total_value = 0

        for row, item in enumerate(selected_items):
            item_id, name, weight, value = item

            # ID
            id_item = QTableWidgetItem(str(item_id))
            id_item.setFlags(id_item.flags() ^ Qt.ItemIsEditable)
            self.selected_table.setItem(row, 0, id_item)

            # Название
            name_item = QTableWidgetItem(name)
            self.selected_table.setItem(row, 1, name_item)

            # Вес
            weight_item = QTableWidgetItem(f"{weight:.2f}")
            self.selected_table.setItem(row, 2, weight_item)

            total_weight += weight
            total_value += value

        # Добавляем итоговую строку
        self.selected_table.setRowCount(len(selected_items) + 1)

        # Итоговая строка
        total_item = QTableWidgetItem("ИТОГО:")
        total_item.setFont(QFont("Arial", 10, QFont.Bold))
        self.selected_table.setItem(len(selected_items), 0, total_item)

        empty_item = QTableWidgetItem("")
        self.selected_table.setItem(len(selected_items), 1, empty_item)

        weight_total = QTableWidgetItem(f"{total_weight:.2f}")
        weight_total.setFont(QFont("Arial", 10, QFont.Bold))
        self.selected_table.setItem(len(selected_items), 2, weight_total)

    def load_history(self):
        """Загрузить историю решений"""
        history = self.db.get_solution_history()
        self.history_table.setRowCount(len(history))

        for row, record in enumerate(history):
            solution_id, max_weight, total_value, total_weight, exec_time, created_at, item_names = record

            # ID
            id_item = QTableWidgetItem(str(solution_id))
            self.history_table.setItem(row, 0, id_item)

            # Макс. вес
            max_weight_item = QTableWidgetItem(f"{max_weight:.2f}")
            self.history_table.setItem(row, 1, max_weight_item)

            # Ценность
            value_item = QTableWidgetItem(f"{total_value:.2f}")
            self.history_table.setItem(row, 2, value_item)

            # Вес
            weight_item = QTableWidgetItem(f"{total_weight:.2f}")
            self.history_table.setItem(row, 3, weight_item)

            # Время
            time_item = QTableWidgetItem(f"{exec_time:.4f}")
            self.history_table.setItem(row, 4, time_item)

    def clear_history(self):
        """Очистить историю"""
        reply = QMessageBox.question(
            self, "Подтверждение",
            "Очистить всю историю решений?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            cursor = self.db.conn.cursor()
            cursor.execute("DELETE FROM solution_items")
            cursor.execute("DELETE FROM solutions")
            self.db.conn.commit()
            self.load_history()
            QMessageBox.information(self, "Успех", "История очищена!")