# team_form.py на основе BaseForm
import tkinter as tk
from tkinter import ttk, messagebox
from db.connection import fetchall, execute
from .base_form import BaseForm


class TeamForm(BaseForm):
    def __init__(self, parent):
        # Вызываем родительский конструктор только один раз
        super().__init__(parent, 'Управление бригадами', '1000x700')

        self.table_name = "teams"
        self.columns_config = [
            ('team_code', 'ID', 50, 'center'),
            ('name', 'Название', 150, 'w'),
            ('specialization', 'Специализация', 200, 'w'),
            ('created_date', 'Дата создания', 120, 'center')
        ]

        self.search_fields = ['name', 'specialization']
        self.filter_fields = []  # У бригад нет полей для фильтрации
        self.sort_fields = ['team_code', 'name', 'specialization', 'created_date']

        self.edit_fields = [
            ('name', 'Название:', 'entry', 25),
            ('specialization', 'Специализация:', 'entry', 30)
        ]

        self.initialize_form()

    def create_widgets(self):
        # 🔥 ПАНЕЛЬ ПОИСКА И ФИЛЬТРАЦИИ
        filter_frame = ttk.LabelFrame(self.window, text="Поиск и фильтрация", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        # Поиск
        ttk.Label(filter_frame, text="Поиск:").grid(row=0, column=0, sticky="w", padx=5)
        self.search_entry = ttk.Entry(filter_frame, width=20)
        self.search_entry.grid(row=0, column=1, padx=5, sticky="w")

        # Выбор поля для поиска
        ttk.Label(filter_frame, text="в поле:").grid(row=0, column=2, sticky="w", padx=5)
        search_fields_list = ['все поля'] + self.search_fields
        self.search_field_combo = ttk.Combobox(filter_frame, values=search_fields_list, width=12, state='readonly')
        self.search_field_combo.set('все поля')
        self.search_field_combo.grid(row=0, column=3, padx=5, sticky="w")

        # Фильтрация
        ttk.Label(filter_frame, text="Фильтр:").grid(row=1, column=0, sticky="w", padx=5, pady=(10, 0))
        filter_fields_list = ['нет'] + self.filter_fields
        self.filter_combo = ttk.Combobox(filter_frame, values=filter_fields_list, width=12, state='readonly')
        self.filter_combo.set('нет')
        self.filter_combo.grid(row=1, column=1, padx=5, pady=(10, 0), sticky="w")
        self.filter_combo.bind('<<ComboboxSelected>>', self.on_filter_field_change)

        ttk.Label(filter_frame, text="значение:").grid(row=1, column=2, sticky="w", padx=5, pady=(10, 0))
        self.filter_value_combo = ttk.Combobox(filter_frame, width=12, state='disabled')
        self.filter_value_combo.grid(row=1, column=3, padx=5, pady=(10, 0), sticky="w")

        # Сортировка
        ttk.Label(filter_frame, text="Сортировка:").grid(row=2, column=0, sticky="w", padx=5, pady=(10, 0))
        sort_fields_list = ['по умолчанию'] + self.sort_fields
        self.sort_combo = ttk.Combobox(filter_frame, values=sort_fields_list, width=12, state='readonly')
        self.sort_combo.set('по умолчанию')
        self.sort_combo.grid(row=2, column=1, padx=5, pady=(10, 0), sticky="w")

        self.sort_order_var = tk.StringVar(value="возр.")
        ttk.Radiobutton(filter_frame, text="возр.", variable=self.sort_order_var, value="возр.").grid(row=2, column=2,
                                                                                                      padx=5,
                                                                                                      pady=(10, 0),
                                                                                                      sticky="w")
        ttk.Radiobutton(filter_frame, text="убыв.", variable=self.sort_order_var, value="убыв.").grid(row=2, column=3,
                                                                                                      padx=5,
                                                                                                      pady=(10, 0),
                                                                                                      sticky="w")

        # Кнопки управления поиском
        btn_search_frame = ttk.Frame(filter_frame)
        btn_search_frame.grid(row=0, column=4, rowspan=3, padx=20, sticky="w")

        ttk.Button(btn_search_frame, text="Найти", command=self.search_data, width=10).pack(pady=2)
        ttk.Button(btn_search_frame, text="Очистить", command=self.clear_filters, width=10).pack(pady=2)

        # 🔥 НАВИГАЦИЯ
        nav_frame = ttk.Frame(self.window)
        nav_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(nav_frame, text="<<", command=self.first_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text="<", command=self.prev_record).pack(side=tk.LEFT, padx=2)

        self.position_label = ttk.Label(nav_frame, text="Запись 0 из 0")
        self.position_label.pack(side=tk.LEFT, padx=10)

        ttk.Button(nav_frame, text=">", command=self.next_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text=">>", command=self.last_record).pack(side=tk.LEFT, padx=2)

        # 🔥 ТАБЛИЦА
        columns = [col[1] for col in self.columns_config]
        self.tree = ttk.Treeview(self.window, columns=columns, show='headings')

        for col_config in self.columns_config:
            col_name, col_text, width, anchor = col_config
            self.tree.heading(col_text, text=col_text)
            anchor_option = {'center': 'center', 'w': 'w'}.get(anchor, 'w')
            self.tree.column(col_text, width=width, anchor=anchor_option)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 🔥 ПАНЕЛЬ РЕДАКТИРОВАНИЯ
        edit_frame = ttk.LabelFrame(self.window, text="Редактирование", padding=10)
        edit_frame.pack(fill=tk.X, padx=10, pady=5)

        self.edit_widgets = {}
        row = 0
        col = 0

        for field_name, label_text, widget_type, width in self.edit_fields:
            ttk.Label(edit_frame, text=label_text).grid(row=row, column=col * 2, sticky="w", padx=5, pady=5)

            if widget_type == 'entry':
                entry = ttk.Entry(edit_frame, width=width)
                entry.grid(row=row, column=col * 2 + 1, padx=5, pady=5, sticky="w")
                self.edit_widgets[field_name] = entry

            col += 1
            if col >= 2:  # 2 поля в строке
                col = 0
                row += 1

        # Кнопки редактирования
        btn_edit_frame = ttk.Frame(edit_frame)
        btn_edit_frame.grid(row=row + 1, column=0, columnspan=4, pady=10)

        ttk.Button(btn_edit_frame, text="Сохранить", command=self.update_record).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_edit_frame, text="Удалить", command=self.delete_record).pack(side=tk.LEFT, padx=5)

        # 🔥 КНОПКИ УПРАВЛЕНИЯ
        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text='Добавить', command=self.add_record).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Обновить список', command=self.clear_filters).pack(side=tk.LEFT, padx=5)

        # Привязка события выбора
        self.tree.bind('<<TreeviewSelect>>', self.on_record_select)

    def load_data(self, search_text="", filter_field=None, filter_value=None, sort_field=None, sort_order="ASC"):
        """Загружает данные бригад с учетом фильтров и сортировки"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Строим базовый запрос
        query = f"SELECT * FROM {self.table_name}"
        params = []
        conditions = []

        # Добавляем поиск
        if search_text:
            search_field = self.search_field_combo.get() if hasattr(self, 'search_field_combo') else 'все поля'

            if search_field != 'все поля':
                # Поиск по конкретному полю
                conditions.append(f"{search_field} ILIKE %s")
                params.append(f"%{search_text}%")
            else:
                # Поиск по всем полям
                search_conditions = []
                for field in self.search_fields:
                    search_conditions.append(f"{field} ILIKE %s")
                    params.append(f"%{search_text}%")
                if search_conditions:
                    conditions.append(f"({' OR '.join(search_conditions)})")

        # Добавляем фильтрацию
        if filter_field and filter_field != 'нет' and filter_value:
            conditions.append(f"{filter_field} = %s")
            params.append(filter_value)

        # Добавляем WHERE если есть условия
        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        # Добавляем сортировку
        if sort_field and sort_field != 'по умолчанию':
            query += f" ORDER BY {sort_field} {sort_order}"
        else:
            query += " ORDER BY team_code ASC"

        # Выполняем запрос
        try:
            self.all_records = fetchall(query, params)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка загрузки данных: {e}")
            self.all_records = []

        self.total_records = len(self.all_records)
        self.current_position = 0 if self.total_records > 0 else -1

        # Заполняем таблицу
        for record in self.all_records:
            values = []
            for col_config in self.columns_config:
                col_name = col_config[0]
                value = record.get(col_name, '')

                # Форматирование для отображения
                values.append(str(value) if value is not None else '')

            self.tree.insert('', tk.END, values=values)

        self.update_position_label()

        # Автоматически выбираем первую запись
        if self.total_records > 0:
            children = self.tree.get_children()
            if children:
                self.tree.selection_set(children[0])
                self.on_record_select(None)

    def update_record(self):
        """Обновляет информацию о бригаде"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите бригаду для редактирования!")
            return

        team_id = self.all_records[self.current_position]['team_code']

        # Получаем значения из полей редактирования
        name = self.edit_widgets['name'].get().strip()
        specialization = self.edit_widgets['specialization'].get().strip()

        if not name:
            messagebox.showerror("Ошибка", "Название бригады обязательно!")
            return

        try:
            execute("""
                UPDATE teams 
                SET name = %s, specialization = %s
                WHERE team_code = %s
            """, (name, specialization if specialization else None, team_id))

            messagebox.showinfo("Успех", "Бригада обновлена!")
            # Перезагружаем с текущими фильтрами
            self.search_data()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить запись: {e}")

    def add_record(self):
        """Добавляет новую бригаду"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Добавить бригаду")
        dialog.geometry('400x250')
        dialog.grab_set()

        # Поля ввода
        fields = [
            ('name', 'Название бригады *:', 'entry'),
            ('specialization', 'Специализация:', 'entry')
        ]

        entries = {}
        for field_name, label_text, widget_type in fields:
            ttk.Label(dialog, text=label_text).pack(pady=5)
            if widget_type == 'entry':
                entry = ttk.Entry(dialog, width=30)
                entry.pack(pady=5)
                entries[field_name] = entry

        def save():
            data = {}
            for field_name, entry in entries.items():
                data[field_name] = entry.get().strip()

            # Валидация
            if not data['name']:
                messagebox.showerror("Ошибка", "Название бригады обязательно!")
                return

            try:
                # Проверка уникальности названия
                existing = fetchall("SELECT team_code FROM teams WHERE name = %s", (data['name'],))
                if existing:
                    messagebox.showerror("Ошибка", "Бригада с таким названием уже существует!")
                    return

                execute("""
                    INSERT INTO teams (name, specialization) 
                    VALUES (%s, %s)
                """, (data['name'], data['specialization'] or None))

                messagebox.showinfo('Успех', 'Бригада добавлена!')
                self.search_data()  # Используем search_data вместо load_data
                dialog.destroy()

            except Exception as e:
                if 'unique constraint' in str(e).lower():
                    messagebox.showerror("Ошибка", "Бригада с таким названием уже существует!")
                else:
                    messagebox.showerror("Ошибка", f"Не удалось добавить бригаду: {e}")

        # Кнопки
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, pady=20)

        ttk.Button(btn_frame, text="Сохранить", command=save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

        entries['name'].focus()

    def delete_record(self):
        """Удаляет бригаду"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите бригаду для удаления!")
            return

        team_id = self.all_records[self.current_position]['team_code']
        team_name = self.all_records[self.current_position]['name']

        confirm = messagebox.askyesno(
            "Подтверждение",
            f"Вы уверены, что хотите удалить бригаду '{team_name}'?\n\n"
            "Внимание: Это может нарушить связи в системе!"
        )

        if confirm:
            try:
                execute("DELETE FROM teams WHERE team_code = %s", (team_id,))
                messagebox.showinfo('Успех', 'Бригада удалена!')
                self.search_data()  # Используем search_data вместо load_data
            except Exception as e:
                if 'foreign key constraint' in str(e).lower():
                    messagebox.showerror(
                        "Ошибка",
                        "Нельзя удалить бригаду!\n\n"
                        "Эта бригада используется в таблицах:\n"
                        "• repairs (ремонты)\n"
                        "• staff (сотрудники)\n\n"
                        "Сначала удалите связанные записи."
                    )
                else:
                    messagebox.showerror("Ошибка", f"Не удалось удалить бригаду: {e}")