"""Практическое задание: «Библиотечная система на Python с Tkinter»."""

import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from database import LibraryDatabase

BG_COLOR = "#F3F4F6"
SIDEBAR_BG = "#1E293B"
SIDEBAR_BTN_BG = "#334155"
SIDEBAR_BTN_ACTIVE = "#2563EB"
CARD_BG = "#FFFFFF"
TEXT_COLOR = "#111827"
ACCENT_COLOR = "#2563EB"
SUCCESS_COLOR = "#059669"
DANGER_COLOR = "#DC2626"

GENRES = [
    "Классика",
    "Программирование",
    "Научная фантастика",
    "Фэнтези",
    "Антиутопия",
    "Роман",
    "Поэзия",
    "Философская сказка",
    "Учебная литература",
    "Детектив",
]


def validate_book_fields(
    title: str, author: str, year_str: str, genre: str, copies_str: str
) -> tuple[bool, str, tuple[str, str, int, str, int] | None]:
    """Проверяет корректность данных книги перед сохранением."""
    clean_title = title.strip()
    clean_author = author.strip()
    clean_genre = genre.strip()

    if not clean_title:
        return False, "Введите название книги.", None
    if not clean_author:
        return False, "Введите автора книги.", None
    if not clean_genre:
        return False, "Выберите или введите жанр книги.", None

    try:
        year = int(year_str.strip())
    except ValueError:
        return False, "Год издания должен быть целым числом.", None

    current_year = datetime.date.today().year
    if year < 1 or year > current_year:
        return False, f"Год издания должен быть в диапазоне от 1 до {current_year}.", None

    try:
        copies = int(copies_str.strip())
    except ValueError:
        return False, "Количество экземпляров должно быть целым числом.", None

    if copies < 0:
        return False, "Количество экземпляров не может быть меньше нуля.", None

    return True, "", (clean_title, clean_author, year, clean_genre, copies)


class LibraryApp:
    """Главное приложение библиотечной системы с единым окном и переключением экранов."""

    def __init__(self, root: tk.Tk, db: LibraryDatabase | None = None) -> None:
        self.root = root
        self.db = db or LibraryDatabase()
        self.current_user: dict | None = None
        self.active_section: str = "books"

        self.root.title("Библиотечная система")
        self.root.configure(bg=BG_COLOR)

        self._configure_styles()
        self.container = tk.Frame(self.root, bg=BG_COLOR)
        self.container.pack(fill="both", expand=True)

        self.show_login_screen()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#E5E7EB",
            foreground=TEXT_COLOR,
        )

    def _clear_container(self) -> None:
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_login_screen(self) -> None:
        """Отображает экран авторизации."""
        self.current_user = None
        self._clear_container()
        self.root.title("Библиотечная система — Авторизация")
        self.root.geometry("440x360")
        self.root.minsize(420, 340)

        wrapper = tk.Frame(self.container, bg=BG_COLOR)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(
            wrapper,
            bg=CARD_BG,
            padx=28,
            pady=24,
            highlightbackground="#D1D5DB",
            highlightthickness=1,
        )
        card.pack()

        tk.Label(
            card,
            text="Библиотечная система",
            font=("Segoe UI", 15, "bold"),
            bg=CARD_BG,
            fg=TEXT_COLOR,
        ).pack(pady=(0, 4))

        tk.Label(
            card,
            text="Вход в систему",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg="#6B7280",
        ).pack(pady=(0, 16))

        form = tk.Frame(card, bg=CARD_BG)
        form.pack(fill="x")

        self.login_var = tk.StringVar()
        self.password_var = tk.StringVar()

        tk.Label(form, text="Логин:", font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_COLOR).grid(
            row=0, column=0, sticky="w", pady=5, padx=(0, 10)
        )
        login_entry = tk.Entry(
            form, textvariable=self.login_var, font=("Segoe UI", 10), width=24, relief="solid", bd=1
        )
        login_entry.grid(row=0, column=1, pady=5)
        login_entry.focus_set()

        tk.Label(form, text="Пароль:", font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_COLOR).grid(
            row=1, column=0, sticky="w", pady=5, padx=(0, 10)
        )
        pass_entry = tk.Entry(
            form,
            textvariable=self.password_var,
            show="*",
            font=("Segoe UI", 10),
            width=24,
            relief="solid",
            bd=1,
        )
        pass_entry.grid(row=1, column=1, pady=5)
        pass_entry.bind("<Return>", lambda _e: self._handle_login())
        login_entry.bind("<Return>", lambda _e: pass_entry.focus_set())

        btns = tk.Frame(card, bg=CARD_BG)
        btns.pack(fill="x", pady=(16, 10))

        tk.Button(
            btns,
            text="Войти",
            command=self._handle_login,
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))

        tk.Button(
            btns,
            text="Выход",
            command=self.root.destroy,
            font=("Segoe UI", 10),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", expand=True, fill="x")

        tk.Label(
            card,
            text="Тестовые аккаунты:\nАдминистратор: admin / admin123\nБиблиотекарь: librarian / lib123",
            font=("Segoe UI", 8),
            bg=CARD_BG,
            fg="#6B7280",
            justify="center",
        ).pack(pady=(6, 0))

    def _handle_login(self) -> None:
        username = self.login_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            messagebox.showerror("Ошибка входа", "Введите логин и пароль.")
            return

        user = self.db.authenticate(username, password)
        if user is None:
            messagebox.showerror("Ошибка входа", "Неверный логин или пароль.")
            return

        self.current_user = user
        self.show_main_screen()

    def _is_admin(self) -> bool:
        return self.current_user is not None and self.current_user["role"] == "admin"

    def show_main_screen(self) -> None:
        """Отображает главное окно приложения после успешной авторизации."""
        self._clear_container()
        self.root.title("Библиотечная система")
        self.root.geometry("1080x640")
        self.root.minsize(900, 560)

        top_bar = tk.Frame(self.container, bg="#FFFFFF", height=56, padx=16, pady=10)
        top_bar.pack(fill="x")
        tk.Label(
            top_bar,
            text="Библиотечная система",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg=TEXT_COLOR,
        ).pack(side="left")

        role_label = "Администратор" if self._is_admin() else "Библиотекарь"
        tk.Label(
            top_bar,
            text=f"Пользователь: {self.current_user['username']} ({role_label})",
            font=("Segoe UI", 9, "bold"),
            bg="#EFF6FF",
            fg="#1D4ED8",
            padx=10,
            pady=4,
        ).pack(side="right")

        body = tk.Frame(self.container, bg=BG_COLOR)
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg=SIDEBAR_BG, width=210, padx=10, pady=14)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self.nav_buttons: dict[str, tk.Button] = {}
        nav_items = [
            ("books", "Список книг", self.show_books_section, True),
            ("add", "Добавить книгу", self.show_add_book_section, self._is_admin()),
            ("search", "Поиск", self.show_search_section, True),
            ("issue", "Выдать книгу", self.show_issue_section, True),
            ("return", "Вернуть книгу", self.show_return_section, True),
        ]
        for key, text, cmd, allowed in nav_items:
            btn = tk.Button(
                sidebar,
                text=text,
                command=cmd,
                font=("Segoe UI", 10, "bold"),
                bg=SIDEBAR_BTN_BG if allowed else "#1F2937",
                fg="#FFFFFF" if allowed else "#6B7280",
                activebackground=SIDEBAR_BTN_ACTIVE,
                activeforeground="#FFFFFF",
                relief="flat",
                anchor="w",
                padx=12,
                pady=8,
                cursor="hand2" if allowed else "arrow",
            )
            btn.pack(fill="x", pady=4)
            self.nav_buttons[key] = btn

        tk.Button(
            sidebar,
            text="Выйти из аккаунта",
            command=self._logout,
            font=("Segoe UI", 10, "bold"),
            bg=DANGER_COLOR,
            fg="#FFFFFF",
            activebackground="#B91C1C",
            activeforeground="#FFFFFF",
            relief="flat",
            anchor="w",
            padx=12,
            pady=8,
            cursor="hand2",
        ).pack(side="bottom", fill="x", pady=(10, 0))

        self.content_area = tk.Frame(body, bg=BG_COLOR, padx=16, pady=14)
        self.content_area.pack(side="left", fill="both", expand=True)

        self.show_books_section()

    def _set_active_nav(self, active_key: str) -> None:
        self.active_section = active_key
        for key, btn in self.nav_buttons.items():
            if key == "add" and not self._is_admin():
                btn.configure(bg="#1F2937")
            elif key == active_key:
                btn.configure(bg=SIDEBAR_BTN_ACTIVE)
            else:
                btn.configure(bg=SIDEBAR_BTN_BG)

    def _clear_content(self) -> None:
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def _logout(self) -> None:
        if messagebox.askyesno("Выход из аккаунта", "Выйти из текущего аккаунта?"):
            self.show_login_screen()

    def _create_books_treeview(self, parent: tk.Widget) -> ttk.Treeview:
        frame = tk.Frame(parent, bg=CARD_BG)
        frame.pack(fill="both", expand=True)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        columns = ("id", "title", "author", "year", "genre", "total", "available")
        tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        spec = {
            "id": ("№", 50, "center"),
            "title": ("Название книги", 240, "w"),
            "author": ("Автор", 160, "w"),
            "year": ("Год", 65, "center"),
            "genre": ("Жанр", 130, "w"),
            "total": ("Всего экз.", 80, "center"),
            "available": ("Доступно", 80, "center"),
        }
        for col, (heading, width, anchor) in spec.items():
            tree.heading(col, text=heading)
            tree.column(col, width=width, minwidth=45, anchor=anchor)

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        return tree

    def _populate_books_tree(self, tree: ttk.Treeview, books: list[dict]) -> None:
        for item in tree.get_children():
            tree.delete(item)
        for book in books:
            tree.insert(
                "",
                "end",
                iid=str(book["id"]),
                values=(
                    book["id"],
                    book["title"],
                    book["author"],
                    book["year"],
                    book["genre"],
                    book["total_copies"],
                    book["available_copies"],
                ),
            )

    def show_books_section(self) -> None:
        """Раздел «Список книг» с возможностью редактирования и удаления."""
        self._set_active_nav("books")
        self._clear_content()

        header = tk.Frame(self.content_area, bg=BG_COLOR)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(
            header,
            text="Каталог книг",
            font=("Segoe UI", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        ).pack(side="left")

        card = tk.Frame(self.content_area, bg=CARD_BG, padx=12, pady=12)
        card.pack(fill="both", expand=True)

        self.books_tree = self._create_books_treeview(card)
        self._populate_books_tree(self.books_tree, self.db.get_all_books())

        actions = tk.Frame(self.content_area, bg=BG_COLOR, pady=10)
        actions.pack(fill="x")

        if self._is_admin():
            tk.Button(
                actions,
                text="Редактировать выбранную",
                command=self._edit_selected_book,
                font=("Segoe UI", 9, "bold"),
                bg=ACCENT_COLOR,
                fg="#FFFFFF",
                relief="flat",
                padx=12,
                pady=6,
                cursor="hand2",
            ).pack(side="left", padx=(0, 8))

            tk.Button(
                actions,
                text="Удалить выбранную",
                command=self._delete_selected_book,
                font=("Segoe UI", 9, "bold"),
                bg=DANGER_COLOR,
                fg="#FFFFFF",
                relief="flat",
                padx=12,
                pady=6,
                cursor="hand2",
            ).pack(side="left", padx=(0, 8))

        tk.Button(
            actions,
            text="Выдать выбранную книгу",
            command=self._quick_issue_from_catalog,
            font=("Segoe UI", 9, "bold"),
            bg=SUCCESS_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            actions,
            text="Обновить список",
            command=lambda: self._populate_books_tree(self.books_tree, self.db.get_all_books()),
            font=("Segoe UI", 9),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="right")

    def _get_selected_book_id(self, tree: ttk.Treeview) -> int | None:
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Выбор книги", "Сначала выберите книгу в таблице.")
            return None
        return int(sel[0])

    def _edit_selected_book(self) -> None:
        if not self._is_admin():
            messagebox.showerror("Доступ запрещён", "Редактировать книги может только администратор.")
            return
        book_id = self._get_selected_book_id(self.books_tree)
        if book_id is None:
            return
        book = self.db.get_book_by_id(book_id)
        if book is None:
            messagebox.showerror("Ошибка", "Книга не найдена.")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование книги")
        dialog.geometry("420x320")
        dialog.resizable(False, False)
        dialog.configure(bg=CARD_BG)
        dialog.transient(self.root)
        dialog.grab_set()

        title_var = tk.StringVar(value=book["title"])
        author_var = tk.StringVar(value=book["author"])
        year_var = tk.StringVar(value=str(book["year"]))
        genre_var = tk.StringVar(value=book["genre"])
        copies_var = tk.StringVar(value=str(book["total_copies"]))

        form = tk.Frame(dialog, bg=CARD_BG, padx=20, pady=16)
        form.pack(fill="both", expand=True)

        rows = [
            ("Название книги*:", title_var, "entry"),
            ("Автор*:", author_var, "entry"),
            ("Год издания*:", year_var, "entry"),
            ("Жанр*:", genre_var, "combo"),
            ("Общее количество*:", copies_var, "entry"),
        ]
        for idx, (label, var, kind) in enumerate(rows):
            tk.Label(form, text=label, font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_COLOR).grid(
                row=idx, column=0, sticky="w", pady=6, padx=(0, 10)
            )
            if kind == "combo":
                ttk.Combobox(form, textvariable=var, values=GENRES, width=27).grid(
                    row=idx, column=1, sticky="ew", pady=6
                )
            else:
                tk.Entry(form, textvariable=var, width=30, relief="solid", bd=1).grid(
                    row=idx, column=1, sticky="ew", pady=6
                )
        form.columnconfigure(1, weight=1)

        def save_changes() -> None:
            ok, msg, parsed = validate_book_fields(
                title_var.get(),
                author_var.get(),
                year_var.get(),
                genre_var.get(),
                copies_var.get(),
            )
            if not ok or parsed is None:
                messagebox.showerror("Ошибка ввода", msg, parent=dialog)
                return
            t, a, y, g, c = parsed
            updated, u_msg = self.db.update_book(book_id, t, a, y, g, c)
            if not updated:
                messagebox.showerror("Ошибка обновления", u_msg, parent=dialog)
                return
            dialog.destroy()
            self._populate_books_tree(self.books_tree, self.db.get_all_books())
            messagebox.showinfo("Успех", u_msg)

        btn_row = tk.Frame(form, bg=CARD_BG)
        btn_row.grid(row=len(rows), column=0, columnspan=2, pady=(16, 0), sticky="e")
        tk.Button(
            btn_row,
            text="Сохранить",
            command=save_changes,
            font=("Segoe UI", 9, "bold"),
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))
        tk.Button(
            btn_row,
            text="Отмена",
            command=dialog.destroy,
            font=("Segoe UI", 9),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="left")

    def _delete_selected_book(self) -> None:
        if not self._is_admin():
            messagebox.showerror("Доступ запрещён", "Удалять книги может только администратор.")
            return
        book_id = self._get_selected_book_id(self.books_tree)
        if book_id is None:
            return
        book = self.db.get_book_by_id(book_id)
        if book is None:
            return

        if not messagebox.askyesno(
            "Подтверждение удаления",
            f"Удалить книгу «{book['title']}» ({book['author']})?",
        ):
            return

        ok, msg = self.db.delete_book(book_id)
        if not ok:
            messagebox.showerror("Удаление невозможно", msg)
            return
        self._populate_books_tree(self.books_tree, self.db.get_all_books())
        messagebox.showinfo("Удалено", msg)

    def _quick_issue_from_catalog(self) -> None:
        sel = self.books_tree.selection()
        preselect_id = int(sel[0]) if sel else None
        self.show_issue_section(preselect_book_id=preselect_id)

    def show_add_book_section(self) -> None:
        """Раздел «Добавить книгу» (доступен администратору)."""
        if not self._is_admin():
            messagebox.showwarning(
                "Ограничение прав",
                "Добавлять новые книги в каталог может только администратор.",
            )
            return

        self._set_active_nav("add")
        self._clear_content()

        tk.Label(
            self.content_area,
            text="Добавление новой книги",
            font=("Segoe UI", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 12))

        card = tk.Frame(self.content_area, bg=CARD_BG, padx=20, pady=20)
        card.pack(fill="x")

        title_var = tk.StringVar()
        author_var = tk.StringVar()
        year_var = tk.StringVar()
        genre_var = tk.StringVar()
        copies_var = tk.StringVar()

        fields = [
            ("Название книги*:", title_var, "entry"),
            ("Автор*:", author_var, "entry"),
            ("Год издания*:", year_var, "entry"),
            ("Жанр*:", genre_var, "combo"),
            ("Количество экземпляров*:", copies_var, "entry"),
        ]
        for idx, (label, var, kind) in enumerate(fields):
            tk.Label(card, text=label, font=("Segoe UI", 10), bg=CARD_BG, fg=TEXT_COLOR).grid(
                row=idx, column=0, sticky="w", pady=7, padx=(0, 14)
            )
            if kind == "combo":
                ttk.Combobox(card, textvariable=var, values=GENRES, font=("Segoe UI", 10), width=36).grid(
                    row=idx, column=1, sticky="w", pady=7
                )
            else:
                tk.Entry(card, textvariable=var, font=("Segoe UI", 10), width=39, relief="solid", bd=1).grid(
                    row=idx, column=1, sticky="w", pady=7
                )

        def submit() -> None:
            ok, msg, parsed = validate_book_fields(
                title_var.get(),
                author_var.get(),
                year_var.get(),
                genre_var.get(),
                copies_var.get(),
            )
            if not ok or parsed is None:
                messagebox.showerror("Ошибка ввода", msg)
                return
            t, a, y, g, c = parsed
            self.db.add_book(t, a, y, g, c)
            messagebox.showinfo("Успех", f"Книга «{t}» успешно добавлена в каталог.")
            self.show_books_section()

        btn_frame = tk.Frame(card, bg=CARD_BG)
        btn_frame.grid(row=len(fields), column=1, sticky="w", pady=(14, 0))
        tk.Button(
            btn_frame,
            text="Добавить книгу",
            command=submit,
            font=("Segoe UI", 10, "bold"),
            bg=SUCCESS_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=16,
            pady=7,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))
        tk.Button(
            btn_frame,
            text="К списку книг",
            command=self.show_books_section,
            font=("Segoe UI", 10),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
        ).pack(side="left")

    def show_search_section(self) -> None:
        """Раздел «Поиск» по названию, автору и жанру."""
        self._set_active_nav("search")
        self._clear_content()

        tk.Label(
            self.content_area,
            text="Поиск и фильтрация книг",
            font=("Segoe UI", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 10))

        search_bar = tk.Frame(self.content_area, bg=CARD_BG, padx=12, pady=12)
        search_bar.pack(fill="x", pady=(0, 10))

        query_var = tk.StringVar()
        status_var = tk.StringVar(value="Введите название, автора или жанр (или часть слова).")

        tk.Label(
            search_bar,
            text="Поисковый запрос:",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg=TEXT_COLOR,
        ).pack(side="left", padx=(0, 8))

        entry = tk.Entry(
            search_bar, textvariable=query_var, font=("Segoe UI", 10), width=35, relief="solid", bd=1
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        card = tk.Frame(self.content_area, bg=CARD_BG, padx=12, pady=12)
        card.pack(fill="both", expand=True)
        search_tree = self._create_books_treeview(card)

        def run_search(notify_empty: bool = False) -> None:
            q = query_var.get().strip()
            results = self.db.search_books(q)
            self._populate_books_tree(search_tree, results)
            if not results:
                status_var.set("По вашему запросу книг не найдено.")
                if notify_empty:
                    messagebox.showinfo("Результаты поиска", "Совпадений не найдено.")
            else:
                status_var.set(f"Найдено книг: {len(results)}")

        def reset() -> None:
            query_var.set("")
            run_search(notify_empty=False)

        tk.Button(
            search_bar,
            text="Найти",
            command=lambda: run_search(notify_empty=True),
            font=("Segoe UI", 9, "bold"),
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            search_bar,
            text="Сбросить",
            command=reset,
            font=("Segoe UI", 9),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
        ).pack(side="left")

        entry.bind("<KeyRelease>", lambda _e: run_search(notify_empty=False))
        entry.bind("<Return>", lambda _e: run_search(notify_empty=True))

        tk.Label(
            self.content_area,
            textvariable=status_var,
            font=("Segoe UI", 9),
            bg=BG_COLOR,
            fg="#4B5563",
        ).pack(anchor="w", pady=(6, 0))

        run_search(notify_empty=False)

    def show_issue_section(self, preselect_book_id: int | None = None) -> None:
        """Раздел «Выдать книгу»."""
        self._set_active_nav("issue")
        self._clear_content()

        tk.Label(
            self.content_area,
            text="Выдача книги читателю",
            font=("Segoe UI", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 10))

        form_card = tk.Frame(self.content_area, bg=CARD_BG, padx=12, pady=12)
        form_card.pack(fill="x", pady=(0, 10))

        reader_var = tk.StringVar()
        tk.Label(
            form_card,
            text="Имя читателя*:",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg=TEXT_COLOR,
        ).pack(side="left", padx=(0, 8))
        tk.Entry(
            form_card, textvariable=reader_var, font=("Segoe UI", 10), width=32, relief="solid", bd=1
        ).pack(side="left", padx=(0, 12))

        table_card = tk.Frame(self.content_area, bg=CARD_BG, padx=12, pady=12)
        table_card.pack(fill="both", expand=True)
        issue_tree = self._create_books_treeview(table_card)

        def refresh_issue_tree() -> None:
            self._populate_books_tree(issue_tree, self.db.get_all_books())
            if preselect_book_id is not None and issue_tree.exists(str(preselect_book_id)):
                issue_tree.selection_set(str(preselect_book_id))
                issue_tree.see(str(preselect_book_id))

        def perform_issue() -> None:
            book_id = self._get_selected_book_id(issue_tree)
            if book_id is None:
                return
            reader = reader_var.get().strip()
            if not reader:
                messagebox.showerror("Ошибка", "Введите имя читателя.")
                return
            ok, msg = self.db.issue_book(book_id, reader)
            if not ok:
                messagebox.showerror("Выдача невозможна", msg)
                return
            reader_var.set("")
            self._populate_books_tree(issue_tree, self.db.get_all_books())
            messagebox.showinfo("Книга выдана", msg)

        tk.Button(
            form_card,
            text="Выдать выбранную книгу",
            command=perform_issue,
            font=("Segoe UI", 10, "bold"),
            bg=SUCCESS_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
        ).pack(side="left")

        refresh_issue_tree()

    def show_return_section(self) -> None:
        """Раздел «Вернуть книгу» со списком всех выданных книг."""
        self._set_active_nav("return")
        self._clear_content()

        tk.Label(
            self.content_area,
            text="Выданные книги и возврат",
            font=("Segoe UI", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        ).pack(anchor="w", pady=(0, 10))

        card = tk.Frame(self.content_area, bg=CARD_BG, padx=12, pady=12)
        card.pack(fill="both", expand=True)
        card.rowconfigure(0, weight=1)
        card.columnconfigure(0, weight=1)

        columns = ("loan_id", "title", "author", "reader", "issue_date")
        loans_tree = ttk.Treeview(card, columns=columns, show="headings", selectmode="browse")
        spec = {
            "loan_id": ("№ выдачи", 80, "center"),
            "title": ("Название книги", 240, "w"),
            "author": ("Автор", 170, "w"),
            "reader": ("Читатель", 180, "w"),
            "issue_date": ("Дата выдачи", 110, "center"),
        }
        for col, (heading, width, anchor) in spec.items():
            loans_tree.heading(col, text=heading)
            loans_tree.column(col, width=width, minwidth=60, anchor=anchor)

        y_scroll = ttk.Scrollbar(card, orient="vertical", command=loans_tree.yview)
        loans_tree.configure(yscrollcommand=y_scroll.set)
        loans_tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")

        def refresh_loans() -> None:
            for item in loans_tree.get_children():
                loans_tree.delete(item)
            for loan in self.db.get_active_loans():
                loans_tree.insert(
                    "",
                    "end",
                    iid=str(loan["id"]),
                    values=(
                        loan["id"],
                        loan["title"],
                        loan["author"],
                        loan["reader_name"],
                        loan["issue_date"],
                    ),
                )

        def perform_return() -> None:
            sel = loans_tree.selection()
            if not sel:
                messagebox.showwarning("Выбор записи", "Выберите выданную книгу в таблице.")
                return
            loan_id = int(sel[0])
            ok, msg = self.db.return_loan(loan_id)
            if not ok:
                messagebox.showerror("Ошибка возврата", msg)
                return
            refresh_loans()
            messagebox.showinfo("Возврат выполнен", msg)

        actions = tk.Frame(self.content_area, bg=BG_COLOR, pady=10)
        actions.pack(fill="x")
        tk.Button(
            actions,
            text="Вернуть выбранную книгу",
            command=perform_return,
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_COLOR,
            fg="#FFFFFF",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            actions,
            text="Обновить",
            command=refresh_loans,
            font=("Segoe UI", 9),
            bg="#E5E7EB",
            fg=TEXT_COLOR,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="left")

        refresh_loans()


def main() -> None:
    root = tk.Tk()
    LibraryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
