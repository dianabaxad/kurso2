import sys
from PySide6.QtWidgets import QApplication
from database import Database
from knapsack import KnapsackSolver
from main_window import MainWindow


def main():
    # Создаем приложение
    app = QApplication(sys.argv)

    # Инициализируем базу данных и решатель
    db = Database()
    solver = KnapsackSolver()

    # Создаем главное окно
    window = MainWindow(db, solver)
    window.show()

    # Запускаем приложение
    sys.exit(app.exec())


if __name__ == "__main__":
    main()