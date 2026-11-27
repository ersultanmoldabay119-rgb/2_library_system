"""Модуль работы с базой данных SQLite для библиотечной системы."""

from contextlib import contextmanager
import datetime
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "library.db")

DEMO_BOOKS = [
    ("Мастер и Маргарита", "Михаил Булгаков", 1967, "Классика", 5, 5),
    ("Преступление и наказание", "Фёдор Достоевский", 1866, "Классика", 4, 4),
    ("Война и мир", "Лев Толстой", 1869, "Классика", 3, 3),
    ("Евгений Онегин", "Александр Пушкин", 1833, "Поэзия", 6, 6),
    ("Изучаем Python", "Марк Лутц", 2019, "Программирование", 7, 7),
    ("Чистый код", "Роберт Мартин", 2008, "Программирование", 4, 4),
    ("Алгоритмы: построение и анализ", "Томас Кормен", 2013, "Программирование", 3, 3),
    ("1984", "Джордж Оруэлл", 1949, "Антиутопия", 5, 5),
    ("Гарри Поттер и философский камень", "Джоан Роулинг", 1997, "Фэнтези", 6, 6),
    ("Маленький принц", "Антуан де Сент-Экзюпери", 1943, "Философская сказка", 8, 8),
    ("Три товарища", "Эрих Мария Ремарк", 1936, "Роман", 4, 4),
    ("Дюна", "Фрэнк Герберт", 1965, "Научная фантастика", 3, 3),
]

DEMO_USERS = [
    ("admin", "admin123", "Администратор", "admin"),
    ("librarian", "lib123", "Библиотекарь", "librarian"),
]


class LibraryDatabase:
    """Управляет хранением пользователей, книг и выдач в SQLite."""

    def __init__(self, db_path: str = DB_PATH) -> None:
        self.db_path = db_path
        self._init_schema()
        self._seed_initial_data()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'librarian'))
                );

                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    genre TEXT NOT NULL,
                    total_copies INTEGER NOT NULL CHECK(total_copies >= 0),
                    available_copies INTEGER NOT NULL CHECK(available_copies >= 0)
                );

                CREATE TABLE IF NOT EXISTS loans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id INTEGER NOT NULL,
                    reader_name TEXT NOT NULL,
                    issue_date TEXT NOT NULL,
                    returned INTEGER NOT NULL DEFAULT 0,
                    return_date TEXT,
                    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
                );
                """
            )

    def _seed_initial_data(self) -> None:
        with self._connect() as conn:
            user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if user_count == 0:
                conn.executemany(
                    "INSERT INTO users (username, password, full_name, role) VALUES (?, ?, ?, ?)",
                    DEMO_USERS,
                )

            book_count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
            if book_count == 0:
                conn.executemany(
                    """
                    INSERT INTO books (title, author, year, genre, total_copies, available_copies)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    DEMO_BOOKS,
                )

    def authenticate(self, username: str, password: str) -> dict | None:
        """Проверяет логин и пароль, возвращает данные пользователя или None."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, username, full_name, role FROM users WHERE username = ? AND password = ?",
                (username.strip(), password),
            ).fetchone()
            return dict(row) if row else None

    def get_all_books(self) -> list[dict]:
        """Возвращает список всех книг."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, author, year, genre, total_copies, available_copies
                FROM books
                ORDER BY id ASC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def get_book_by_id(self, book_id: int) -> dict | None:
        """Возвращает книгу по ID."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, title, author, year, genre, total_copies, available_copies
                FROM books WHERE id = ?
                """,
                (book_id,),
            ).fetchone()
            return dict(row) if row else None

    def search_books(self, query: str) -> list[dict]:
        """Ищет книги по названию, автору или жанру без учёта регистра."""
        q = query.strip().casefold()
        books = self.get_all_books()
        if not q:
            return books
        return [
            b
            for b in books
            if q in b["title"].casefold()
            or q in b["author"].casefold()
            or q in b["genre"].casefold()
        ]

    def add_book(self, title: str, author: str, year: int, genre: str, total_copies: int) -> int:
        """Добавляет новую книгу в каталог."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO books (title, author, year, genre, total_copies, available_copies)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (title, author, year, genre, total_copies, total_copies),
            )
            return int(cursor.lastrowid)

    def update_book(
        self, book_id: int, title: str, author: str, year: int, genre: str, new_total: int
    ) -> tuple[bool, str]:
        """Обновляет данные книги с учётом уже выданных экземпляров."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT total_copies, available_copies FROM books WHERE id = ?",
                (book_id,),
            ).fetchone()
            if not row:
                return False, "Книга не найдена в базе данных."

            issued_count = row["total_copies"] - row["available_copies"]
            if new_total < issued_count:
                return (
                    False,
                    f"Нельзя указать общее количество меньше числа выданных книг ({issued_count}).",
                )

            new_available = new_total - issued_count
            conn.execute(
                """
                UPDATE books
                SET title = ?, author = ?, year = ?, genre = ?,
                    total_copies = ?, available_copies = ?
                WHERE id = ?
                """,
                (title, author, year, genre, new_total, new_available, book_id),
            )
            return True, "Данные книги обновлены."

    def delete_book(self, book_id: int) -> tuple[bool, str]:
        """Удаляет книгу, если по ней нет невозвращённых выдач."""
        with self._connect() as conn:
            active_loans = conn.execute(
                "SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned = 0",
                (book_id,),
            ).fetchone()[0]
            if active_loans > 0:
                return (
                    False,
                    "Нельзя удалить книгу, пока не все экземпляры возвращены читателями.",
                )
            conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
            return True, "Книга удалена."

    def issue_book(self, book_id: int, reader_name: str) -> tuple[bool, str]:
        """Выдаёт один экземпляр книги читателю."""
        clean_reader = reader_name.strip()
        if not clean_reader:
            return False, "Введите имя читателя."

        today = datetime.date.today().strftime("%d.%m.%Y")
        with self._connect() as conn:
            row = conn.execute(
                "SELECT title, available_copies FROM books WHERE id = ?",
                (book_id,),
            ).fetchone()
            if not row:
                return False, "Книга не найдена."
            if row["available_copies"] <= 0:
                return False, f"Нет доступных экземпляров книги «{row['title']}»."

            conn.execute(
                "UPDATE books SET available_copies = available_copies - 1 WHERE id = ?",
                (book_id,),
            )
            conn.execute(
                "INSERT INTO loans (book_id, reader_name, issue_date, returned) VALUES (?, ?, ?, 0)",
                (book_id, clean_reader, today),
            )
            return True, f"Книга «{row['title']}» выдана читателю {clean_reader}."

    def return_loan(self, loan_id: int) -> tuple[bool, str]:
        """Оформляет возврат книги по конкретной записи выдачи."""
        today = datetime.date.today().strftime("%d.%m.%Y")
        with self._connect() as conn:
            loan = conn.execute(
                """
                SELECT l.id, l.book_id, l.returned, b.title, b.total_copies, b.available_copies
                FROM loans l
                JOIN books b ON b.id = l.book_id
                WHERE l.id = ?
                """,
                (loan_id,),
            ).fetchone()
            if not loan:
                return False, "Запись о выдаче не найдена."
            if loan["returned"]:
                return False, "Эта книга уже была возвращена."
            if loan["available_copies"] >= loan["total_copies"]:
                return (
                    False,
                    "Невозможно вернуть книгу: все экземпляры уже числятся в библиотеке.",
                )

            conn.execute(
                "UPDATE books SET available_copies = available_copies + 1 WHERE id = ?",
                (loan["book_id"],),
            )
            conn.execute(
                "UPDATE loans SET returned = 1, return_date = ? WHERE id = ?",
                (today, loan_id),
            )
            return True, f"Книга «{loan['title']}» успешно возвращена в библиотеку."

    def get_active_loans(self) -> list[dict]:
        """Возвращает список текущих невозвращённых выдач."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT l.id, l.book_id, b.title, b.author, l.reader_name, l.issue_date
                FROM loans l
                JOIN books b ON b.id = l.book_id
                WHERE l.returned = 0
                ORDER BY l.id DESC
                """
            ).fetchall()
            return [dict(r) for r in rows]
