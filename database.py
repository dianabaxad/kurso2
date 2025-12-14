import sqlite3


class Database:
    def __init__(self, db_name="knapsack.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                weight REAL NOT NULL,
                value REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS solutions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                max_weight REAL NOT NULL,
                total_value REAL NOT NULL,
                total_weight REAL NOT NULL,
                execution_time REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS solution_items (
                solution_id INTEGER,
                item_id INTEGER,
                FOREIGN KEY (solution_id) REFERENCES solutions (id),
                FOREIGN KEY (item_id) REFERENCES items (id)
            )
        ''')

        self.conn.commit()

    def add_item(self, name, weight, value):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO items (name, weight, value) VALUES (?, ?, ?)",
            (name, weight, value)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all_items(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM items ORDER BY id")
        return cursor.fetchall()

    def get_item_by_id(self, item_id):
        """Получить предмет по ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        return cursor.fetchone()

    def update_item(self, item_id, name, weight, value):
        """Обновить данные предмета"""
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE items SET name = ?, weight = ?, value = ? WHERE id = ?",
            (name, weight, value, item_id)
        )
        self.conn.commit()

    def delete_item(self, item_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
        self.conn.commit()

    def save_solution(self, max_weight, total_value, total_weight, execution_time, selected_items):
        cursor = self.conn.cursor()

        cursor.execute(
            '''INSERT INTO solutions (max_weight, total_value, total_weight, execution_time) 
               VALUES (?, ?, ?, ?)''',
            (max_weight, total_value, total_weight, execution_time)
        )

        solution_id = cursor.lastrowid

        for item_id in selected_items:
            cursor.execute(
                "INSERT INTO solution_items (solution_id, item_id) VALUES (?, ?)",
                (solution_id, item_id)
            )

        self.conn.commit()
        return solution_id

    def get_solution_history(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT s.*, GROUP_CONCAT(i.name) as item_names
            FROM solutions s
            LEFT JOIN solution_items si ON s.id = si.solution_id
            LEFT JOIN items i ON si.item_id = i.id
            GROUP BY s.id
            ORDER BY s.created_at DESC
        ''')
        return cursor.fetchall()

    def clear_all_items(self):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM items")
        cursor.execute("DELETE FROM solution_items")
        cursor.execute("DELETE FROM solutions")
        self.conn.commit()

    def get_items_by_ids(self, item_ids):
        """Получить несколько предметов по списку ID"""
        if not item_ids:
            return []

        cursor = self.conn.cursor()
        placeholders = ','.join(['?'] * len(item_ids))
        cursor.execute(f"SELECT * FROM items WHERE id IN ({placeholders})", item_ids)
        return cursor.fetchall()

    def __del__(self):
        if self.conn:
            self.conn.close()