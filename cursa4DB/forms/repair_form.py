# repair_form.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from db.connection import fetchall, execute
from .base_form import BaseForm


class RepairForm(BaseForm):
    def __init__(self, parent):
        super().__init__(parent, 'Управление ремонтами', '1200x750')

        self.table_name = 'repairs'
        self.columns_config = [
            {'name': 'repair_id', 'display': 'ID', 'width': 50, 'anchor': 'center'},
            {'name': 'car_info', 'display': 'Машина', 'width': 150},
            {'name': 'malfunction_name', 'display': 'Неисправность', 'width': 150},
            {'name': 'workshop_name', 'display': 'Мастерская', 'width': 100},
            {'name': 'team_name', 'display': 'Бригада', 'width': 100},
            {'name': 'start_date', 'display': 'Начало', 'width': 90},
            {'name': 'end_date', 'display': 'Окончание', 'width': 90},
            {'name': 'status', 'display': 'Статус', 'width': 80},
            {'name': 'actual_hours', 'display': 'Часы', 'width': 60, 'anchor': 'center'}
        ]

        self.search_fields = ['car_info', 'malfunction_name', 'workshop_name', 'team_name', 'status']
        self.filter_fields = ['status', 'workshop_name', 'team_name']
        self.sort_fields = ['start_date', 'end_date', 'status', 'actual_hours']
        self.edit_fields = ['car_code', 'malfunction_code', 'workshop_code', 'team_code',
                            'start_date', 'end_date', 'status', 'actual_hours']

        # Дополнительные данные для выпадающих списков
        self.cars = []
        self.malfunctions = []
        self.workshops = []
        self.teams = []
        self.load_reference_data()

        self.initialize_form()

    def load_reference_data(self):
        """Загружает справочные данные для выпадающих списков"""
        self.cars = fetchall("SELECT car_code, brand, model, license_plate FROM cars ORDER BY brand")
        self.malfunctions = fetchall("SELECT malfunction_code, name FROM malfunctions ORDER BY name")
        self.workshops = fetchall("SELECT workshop_code, name FROM workshops ORDER BY name")
        self.teams = fetchall("SELECT team_code, name FROM teams ORDER BY name")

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

        # Фильтр
        ttk.Label(filter_frame, text="Фильтр:").pack(side=tk.LEFT, padx=(20, 5))
        self.filter_combo = ttk.Combobox(filter_frame, values=['нет'] + self.filter_fields, width=15, state='readonly')
        self.filter_combo.set('нет')
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        self.filter_combo.bind('<<ComboboxSelected>>', self.on_filter_field_change)

        # Значение фильтра
        self.filter_value_combo = ttk.Combobox(filter_frame, width=15, state='disabled')
        self.filter_value_combo.pack(side=tk.LEFT, padx=5)
        self.filter_value_combo.bind('<<ComboboxSelected>>', lambda e: self.search_data())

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

        # Кнопка завершения ремонта
        ttk.Button(filter_frame, text='Завершить ремонт', command=self.complete_repair).pack(side=tk.RIGHT, padx=5)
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

        ttk.Label(row1, text="Машина:", width=15).pack(side=tk.LEFT)
        car_list = [f"{c['brand']} {c['model']} ({c['license_plate'] or 'без номера'})" for c in self.cars]
        self.edit_widgets['car_code'] = ttk.Combobox(row1, values=car_list, width=40, state='readonly')
        self.edit_widgets['car_code'].pack(side=tk.LEFT, padx=5)
        if car_list:
            self.edit_widgets['car_code'].set(car_list[0])

        ttk.Label(row1, text="Неисправность:", width=15).pack(side=tk.LEFT)
        malfunction_list = [m['name'] for m in self.malfunctions]
        self.edit_widgets['malfunction_code'] = ttk.Combobox(row1, values=malfunction_list, width=40, state='readonly')
        self.edit_widgets['malfunction_code'].pack(side=tk.LEFT, padx=5)
        if malfunction_list:
            self.edit_widgets['malfunction_code'].set(malfunction_list[0])

        # Поля редактирования - строка 2
        row2 = ttk.Frame(edit_frame)
        row2.pack(fill=tk.X, pady=5)

        ttk.Label(row2, text="Мастерская:", width=15).pack(side=tk.LEFT)
        workshop_list = [w['name'] for w in self.workshops]
        self.edit_widgets['workshop_code'] = ttk.Combobox(row2, values=workshop_list, width=30, state='readonly')
        self.edit_widgets['workshop_code'].pack(side=tk.LEFT, padx=5)
        if workshop_list:
            self.edit_widgets['workshop_code'].set(workshop_list[0])

        ttk.Label(row2, text="Бригада:", width=15).pack(side=tk.LEFT)
        team_list = [t['name'] for t in self.teams]
        self.edit_widgets['team_code'] = ttk.Combobox(row2, values=team_list, width=30, state='readonly')
        self.edit_widgets['team_code'].pack(side=tk.LEFT, padx=5)
        if team_list:
            self.edit_widgets['team_code'].set(team_list[0])

        # Поля редактирования - строка 3
        row3 = ttk.Frame(edit_frame)
        row3.pack(fill=tk.X, pady=5)

        ttk.Label(row3, text="Дата начала:", width=15).pack(side=tk.LEFT)
        self.edit_widgets['start_date'] = ttk.Entry(row3, width=15)
        self.edit_widgets['start_date'].pack(side=tk.LEFT, padx=5)
        self.edit_widgets['start_date'].insert(0, datetime.now().strftime('%Y-%m-%d'))

        ttk.Label(row3, text="Дата окончания:", width=15).pack(side=tk.LEFT)
        self.edit_widgets['end_date'] = ttk.Entry(row3, width=15)
        self.edit_widgets['end_date'].pack(side=tk.LEFT, padx=5)

        ttk.Label(row3, text="Статус:", width=10).pack(side=tk.LEFT)
        self.edit_widgets['status'] = ttk.Combobox(row3, values=['в работе', 'завершен', 'отменен'], width=15,
                                                   state='readonly')
        self.edit_widgets['status'].pack(side=tk.LEFT, padx=5)
        self.edit_widgets['status'].set('в работе')

        ttk.Label(row3, text="Часы:", width=10).pack(side=tk.LEFT)
        self.edit_widgets['actual_hours'] = ttk.Entry(row3, width=10)
        self.edit_widgets['actual_hours'].pack(side=tk.LEFT, padx=5)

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

        # Формируем запрос с JOIN
        where_clauses = []
        params = []

        # Базовый запрос с JOIN
        query = """
            SELECT r.*, 
                   c.brand || ' ' || c.model || ' (' || c.license_plate || ')' as car_info,
                   m.name as malfunction_name,
                   w.name as workshop_name,
                   t.name as team_name
            FROM repairs r
            JOIN cars c ON r.car_code = c.car_code
            JOIN malfunctions m ON r.malfunction_code = m.malfunction_code
            JOIN workshops w ON r.workshop_code = w.workshop_code
            JOIN teams t ON r.team_code = t.team_code
        """

        if search_text:
            if self.search_field_combo.get() == 'все поля':
                # Для поиска по всем полям, включая связанные таблицы
                search_conditions = [
                    "c.brand || ' ' || c.model || ' (' || c.license_plate || ')' ILIKE %s",
                    "m.name ILIKE %s", "w.name ILIKE %s", "t.name ILIKE %s", "r.status ILIKE %s"
                ]
                params = [f"%{search_text}%"] * 5
                where_clauses.append("(" + " OR ".join(search_conditions) + ")")
            else:
                field = self.search_field_combo.get()
                if field == 'car_info':
                    where_clauses.append("c.brand || ' ' || c.model || ' (' || c.license_plate || ')' ILIKE %s")
                elif field == 'malfunction_name':
                    where_clauses.append("m.name ILIKE %s")
                elif field == 'workshop_name':
                    where_clauses.append("w.name ILIKE %s")
                elif field == 'team_name':
                    where_clauses.append("t.name ILIKE %s")
                else:
                    where_clauses.append(f"r.{field} ILIKE %s")
                params.append(f"%{search_text}%")

        # Фильтрация по связанным таблицам
        if filter_field and filter_field != "нет" and filter_value:
            if filter_field == 'workshop_name':
                where_clauses.append("w.name = %s")
            elif filter_field == 'team_name':
                where_clauses.append("t.name = %s")
            else:
                where_clauses.append(f"r.{filter_field} = %s")
            params.append(filter_value)

        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

        # Сортировка
        if sort_field and sort_field != "по умолчанию":
            if sort_field in ['start_date', 'end_date', 'status', 'actual_hours']:
                order_sql = f"ORDER BY r.{sort_field} {sort_order}"
            else:
                order_sql = f"ORDER BY {sort_field} {sort_order}"
        else:
            order_sql = "ORDER BY r.start_date DESC"

        query = f"{query} WHERE {where_sql} {order_sql}"

        repairs = fetchall(query, tuple(params))
        self.all_records = repairs
        self.total_records = len(repairs)

        for repair in repairs:
            values = []
            for col_config in self.columns_config:
                value = repair[col_config['name']]
                # Форматирование значений
                if col_config['name'] == 'end_date' and not value:
                    values.append('в процессе')
                elif col_config['name'] == 'actual_hours' and value is None:
                    values.append('-')
                else:
                    values.append(value)

            self.tree.insert('', tk.END, values=values)

        if self.total_records > 0:
            self.current_position = 0
            self.tree.selection_set(self.tree.get_children()[0])
        self.update_position_label()

    def add_record(self):
        car_text = self.edit_widgets['car_code'].get()
        malfunction_text = self.edit_widgets['malfunction_code'].get()
        workshop_text = self.edit_widgets['workshop_code'].get()
        team_text = self.edit_widgets['team_code'].get()
        start_date = self.edit_widgets['start_date'].get().strip()
        end_date = self.edit_widgets['end_date'].get().strip()
        status = self.edit_widgets['status'].get()
        actual_hours_str = self.edit_widgets['actual_hours'].get().strip()

        if not car_text or not malfunction_text:
            messagebox.showerror("Ошибка", "Машина и неисправность обязательны!")
            return

        try:
            # Получаем ID из выпадающих списков
            car_id = None
            for c in self.cars:
                display = f"{c['brand']} {c['model']} ({c['license_plate'] or 'без номера'})"
                if display == car_text:
                    car_id = c['car_code']
                    break

            malfunction_id = None
            for m in self.malfunctions:
                if m['name'] == malfunction_text:
                    malfunction_id = m['malfunction_code']
                    break

            workshop_id = None
            for w in self.workshops:
                if w['name'] == workshop_text:
                    workshop_id = w['workshop_code']
                    break

            team_id = None
            for t in self.teams:
                if t['name'] == team_text:
                    team_id = t['team_code']
                    break

            actual_hours = int(actual_hours_str) if actual_hours_str else None

            # Если дата окончания указана, проверяем формат
            if end_date:
                try:
                    datetime.strptime(end_date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Дата окончания должна быть в формате ГГГГ-ММ-ДД!")
                    return

            execute("""
                INSERT INTO repairs (car_code, malfunction_code, workshop_code, team_code,
                                   start_date, end_date, status, actual_hours)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (car_id, malfunction_id, workshop_id, team_id,
                  start_date if start_date else datetime.now().strftime('%Y-%m-%d'),
                  end_date if end_date else None,
                  status, actual_hours))

            messagebox.showinfo("Успех", "Ремонт добавлен!")
            self.clear_edit_fields()
            self.load_data()

        except ValueError:
            messagebox.showerror("Ошибка", "Часы должны быть целым числом!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить ремонт: {e}")

    def update_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите ремонт для обновления!")
            return

        repair_id = self.all_records[self.current_position]['repair_id']

        car_text = self.edit_widgets['car_code'].get()
        malfunction_text = self.edit_widgets['malfunction_code'].get()
        workshop_text = self.edit_widgets['workshop_code'].get()
        team_text = self.edit_widgets['team_code'].get()
        start_date = self.edit_widgets['start_date'].get().strip()
        end_date = self.edit_widgets['end_date'].get().strip()
        status = self.edit_widgets['status'].get()
        actual_hours_str = self.edit_widgets['actual_hours'].get().strip()

        if not car_text or not malfunction_text:
            messagebox.showerror("Ошибка", "Машина и неисправность обязательны!")
            return

        try:
            # Получаем ID из выпадающих списков
            car_id = None
            for c in self.cars:
                display = f"{c['brand']} {c['model']} ({c['license_plate'] or 'без номера'})"
                if display == car_text:
                    car_id = c['car_code']
                    break

            malfunction_id = None
            for m in self.malfunctions:
                if m['name'] == malfunction_text:
                    malfunction_id = m['malfunction_code']
                    break

            workshop_id = None
            for w in self.workshops:
                if w['name'] == workshop_text:
                    workshop_id = w['workshop_code']
                    break

            team_id = None
            for t in self.teams:
                if t['name'] == team_text:
                    team_id = t['team_code']
                    break

            actual_hours = int(actual_hours_str) if actual_hours_str else None

            # Если дата окончания указана, проверяем формат
            if end_date:
                try:
                    datetime.strptime(end_date, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Ошибка", "Дата окончания должна быть в формате ГГГГ-ММ-ДД!")
                    return

            execute("""
                UPDATE repairs 
                SET car_code = %s, malfunction_code = %s, workshop_code = %s, team_code = %s,
                    start_date = %s, end_date = %s, status = %s, actual_hours = %s
                WHERE repair_id = %s
            """, (car_id, malfunction_id, workshop_id, team_id,
                  start_date if start_date else None,
                  end_date if end_date else None,
                  status, actual_hours, repair_id))

            messagebox.showinfo("Успех", "Ремонт обновлен!")
            self.load_data()

        except ValueError:
            messagebox.showerror("Ошибка", "Часы должны быть целым числом!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить ремонт: {e}")

    def delete_record(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите ремонт для удаления!")
            return

        repair_id = self.all_records[self.current_position]['repair_id']

        if not messagebox.askyesno("Подтверждение", "Удалить выбранный ремонт?"):
            return

        try:
            execute("DELETE FROM repairs WHERE repair_id = %s", (repair_id,))
            messagebox.showinfo("Успех", "Ремонт удален!")
            self.load_data()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить ремонт: {e}")

    def complete_repair(self):
        """Завершает выбранный ремонт"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите ремонт для завершения!")
            return

        repair_id = self.all_records[self.current_position]['repair_id']
        current_status = self.all_records[self.current_position]['status']

        if current_status == 'завершен':
            messagebox.showwarning("Внимание", "Ремонт уже завершен!")
            return

        try:
            execute("""
                UPDATE repairs 
                SET status = 'завершен', end_date = CURRENT_DATE 
                WHERE repair_id = %s
            """, (repair_id,))

            messagebox.showinfo("Успех", "Ремонт завершен!")
            self.load_data()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось завершить ремонт: {e}")