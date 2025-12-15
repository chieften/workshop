# malfunction_form.py
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from db.connection import fetchall, execute
from .base_form import BaseForm


class MalfunctionForm(BaseForm):
    def __init__(self, parent):
        super().__init__(parent, 'Управление неисправностями', '1000x700')

        self.table_name = 'malfunctions'
        self.columns_config = [
            {'name': 'malfunction_code', 'display': 'ID', 'width': 50, 'anchor': 'center'},
            {'name': 'name', 'display': 'Название', 'width': 150},
            {'name': 'work_cost', 'display': 'Стоимость работ', 'width': 120, 'anchor': 'e'},
            {'name': 'estimated_hours', 'display': 'Часы', 'width': 80, 'anchor': 'center'},
            {'name': 'description', 'display': 'Описание', 'width': 300}
        ]

        self.search_fields = ['name', 'description']
        self.filter_fields = []
        self.sort_fields = ['name', 'work_cost', 'estimated_hours']
        self.edit_fields = ['name', 'work_cost', 'estimated_hours', 'description']

        self.initialize_form()

    def create_widgets(self):
        # Фрейм для поиска и фильтрации
        filter_frame = ttk.Frame(self.window)
        filter_frame.pack(fill=tk.X, padx=10, pady=(10, 5))

        # Поиск
        ttk.Label(filter_frame, text="Поиск:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(filter_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_data())

        # Поле для поиска
        ttk.Label(filter_frame, text="Поле:").pack(side=tk.LEFT, padx=(20, 5))
        self.search_field_combo = ttk.Combobox(filter_frame, values=['все поля'] + self.search_fields, width=15,
                                               state='readonly')
        self.search_field_combo.set('все поля')
        self.search_field_combo.pack(side=tk.LEFT, padx=5)
        self.search_field_combo.bind('<<ComboboxSelected>>', lambda e: self.search_data())

        # Сортировка
        ttk.Label(filter_frame, text="Сортировка:").pack(side=tk.LEFT, padx=(20, 5))
        self.sort_combo = ttk.Combobox(filter_frame, values=['по умолчанию'] + self.sort_fields, width=15,
                                       state='readonly')
        self.sort_combo.set('по умолчанию')
        self.sort_combo.pack(side=tk.LEFT, padx=5)
        self.sort_combo.bind('<<ComboboxSelected>>', lambda e: self.search_data())

        # Порядок сортировки
        self.sort_order_var = tk.StringVar(value='возр.')
        ttk.Radiobutton(filter_frame, text='возр.', variable=self.sort_order_var, value='возр.',
                        command=self.search_data).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Radiobutton(filter_frame, text='убыв.', variable=self.sort_order_var, value='убыв.',
                        command=self.search_data).pack(side=tk.LEFT, padx=(0, 5))

        # Кнопка очистки фильтров
        ttk.Button(filter_frame, text='Очистить', command=self.clear_filters).pack(side=tk.RIGHT, padx=5)

        # Таблица
        columns = [col['display'] for col in self.columns_config]
        self.tree = ttk.Treeview(self.window, columns=columns, show='headings', height=15)

        for i, col_config in enumerate(self.columns_config):
            self.tree.heading(columns[i], text=col_config['display'])
            self.tree.column(columns[i], width=col_config['width'],
                             anchor=col_config.get('anchor', 'w'))

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.tree.bind('<<TreeviewSelect>>', self.on_record_select)

        # Фрейм для редактирования
        edit_frame = ttk.LabelFrame(self.window, text="Редактирование", padding=10)
        edit_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Поля редактирования - строка 1
        row1 = ttk.Frame(edit_frame)
        row1.pack(fill=tk.X, pady=5)

        ttk.Label(row1, text="Название:", width=15).pack(side=tk.LEFT)
        self.edit_widgets['name'] = ttk.Entry(row1, width=40)
        self.edit_widgets['name'].pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="Стоимость:", width=15).pack(side=tk.LEFT)
        self.edit_widgets['work_cost'] = ttk.Entry(row1, width=20)
        self.edit_widgets['work_cost'].pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="Часы:", width=10).pack(side=tk.LEFT)
        self.edit_widgets['estimated_hours'] = ttk.Entry(row1, width=15)
        self.edit_widgets['estimated_hours'].pack(side=tk.LEFT, padx=5)

        # Описание (многострочное)
        row2 = ttk.Frame(edit_frame)
        row2.pack(fill=tk.X, pady=5)

        ttk.Label(row2, text="Описание:").pack(side=tk.LEFT, anchor='n')

        # Для описания используем Text виджет
        self.edit_widgets['description'] = scrolledtext.ScrolledText(row2, width=60, height=4, wrap=tk.WORD)
        self.edit_widgets['description'].pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

        # Фрейм для кнопок
        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Кнопки навигации
        nav_frame = ttk.Frame(btn_frame)
        nav_frame.pack(side=tk.LEFT)

        ttk.Button(nav_frame, text='<<', width=5, command=self.first_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text='<', width=5, command=self.prev_record).pack(side=tk.LEFT, padx=2)

        self.position_label = ttk.Label(nav_frame, text="Запись 0 из 0", width=15)
        self.position_label.pack(side=tk.LEFT, padx=10)

        ttk.Button(nav_frame, text='>', width=5, command=self.next_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text='>>', width=5, command=self.last_record).pack(side=tk.LEFT, padx=2)

        # Кнопки CRUD
        ttk.Button(btn_frame, text='Добавить', command=self.add_record).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text='Обновить', command=self.update_record).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text='Удалить', command=self.delete_record).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text='Очистить', command=self.clear_edit_fields).pack(side=tk.RIGHT, padx=5)

    def load_data(self, search_text="", filter_field=None, filter_value=None, sort_field=None, sort_order="ASC"):
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Формируем запрос
        where_clauses = []
        params = []

        if search_text:
            if self.search_field_combo.get() == 'все поля':
                search_fields = self.search_fields
            else:
                search_fields = [self.search_field_combo.get()]

            search_conditions = []
            for field in search_fields:
                search_conditions.append(f"{field} ILIKE %s")
                params.append(f"%{search_text}%")

            if search_conditions:
                where_clauses.append("(" + " OR ".join(search_conditions) + ")")

        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

        if sort_field and sort_field != "по умолчанию":
            order_sql = f"ORDER BY {sort_field} {sort_order}"
        else:
            order_sql = "ORDER BY malfunction_code"

        query = f"""
            SELECT * FROM {self.table_name}
            WHERE {where_sql}
            {order_sql}
        """

        malfunctions = fetchall(query, tuple(params))
        self.all_records = malfunctions
        self.total_records = len(malfunctions)

        for malfunction in malfunctions:
            values = []
            for col_config in self.columns_config:
                value = malfunction[col_config['name']]
                # Форматирование значений
                if col_config['name'] == 'work_cost' and value is not None:
                    values.append(f"{value:.2f} ₽")
                elif col_config['name'] == 'description' and value:
                    # Обрезаем длинное описание
                    if len(value) > 50:
                        values.append(value[:50] + '...')
                    else:
                        values.append(value)
                else:
                    values.append(value if value is not None else '-')

            self.tree.insert('', tk.END, values=values)

        if self.total_records > 0:
            self.current_position = 0
            self.tree.selection_set(self.tree.get_children()[0])
        self.update_position_label()

    def add_record(self):
        name = self.edit_widgets['name'].get().strip()
        work_cost_str = self.edit_widgets['work_cost'].get().strip()
        estimated_hours_str = self.edit_widgets['estimated_hours'].get().strip()
        description = self.edit_widgets['description'].get("1.0", tk.END).strip()

        if not name or not work_cost_str:
            messagebox.showerror("Ошибка", "Название и стоимость обязательны!")
            return

        try:
            work_cost = float(work_cost_str)
            estimated_hours = int(estimated_hours_str) if estimated_hours_str else None

            execute("""
                INSERT INTO malfunctions (name, work_cost, estimated_hours, description)
                VALUES (%s, %s, %s, %s)
            """, (name, work_cost, estimated_hours,
                  description if description else None))

            messagebox.showinfo("Успех", "Неисправность добавлена!")
            self.clear_edit_fields()
            self.load_data()

        except ValueError:
            messagebox.showerror("Ошибка", "Стоимость должна быть числом, часы - целым числом!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить неисправность: {e}")

    def update_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите неисправность для обновления!")
            return

        malfunction_id = self.all_records[self.current_position]['malfunction_code']

        name = self.edit_widgets['name'].get().strip()
        work_cost_str = self.edit_widgets['work_cost'].get().strip()
        estimated_hours_str = self.edit_widgets['estimated_hours'].get().strip()
        description = self.edit_widgets['description'].get("1.0", tk.END).strip()

        if not name or not work_cost_str:
            messagebox.showerror("Ошибка", "Название и стоимость обязательны!")
            return

        try:
            work_cost = float(work_cost_str)
            estimated_hours = int(estimated_hours_str) if estimated_hours_str else None

            execute("""
                UPDATE malfunctions 
                SET name = %s, work_cost = %s, estimated_hours = %s, description = %s
                WHERE malfunction_code = %s
            """, (name, work_cost, estimated_hours,
                  description if description else None,
                  malfunction_id))

            messagebox.showinfo("Успех", "Неисправность обновлена!")
            self.load_data()

        except ValueError:
            messagebox.showerror("Ошибка", "Стоимость должна быть числом, часы - целым числом!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить неисправность: {e}")

    def delete_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите неисправность для удаления!")
            return

        malfunction_id = self.all_records[self.current_position]['malfunction_code']

        if not messagebox.askyesno("Подтверждение", "Удалить выбранную неисправность?"):
            return

        try:
            # Проверяем, нет ли связанных ремонтов
            related_repairs = fetchall("SELECT COUNT(*) as count FROM repairs WHERE malfunction_code = %s",
                                       (malfunction_id,))
            if related_repairs[0]['count'] > 0:
                if not messagebox.askyesno("Подтверждение",
                                           f"Неисправность используется в {related_repairs[0]['count']} ремонтах. Все равно удалить?"):
                    return

            execute("DELETE FROM malfunctions WHERE malfunction_code = %s", (malfunction_id,))
            messagebox.showinfo("Успех", "Неисправность удалена!")
            self.load_data()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить неисправность: {e}")

    def clear_edit_fields(self):
        """Очищает поля редактирования (переопределен для Text виджета)"""
        for field_name, widget in self.edit_widgets.items():
            if isinstance(widget, ttk.Entry):
                widget.delete(0, tk.END)
            elif isinstance(widget, scrolledtext.ScrolledText):
                widget.delete("1.0", tk.END)