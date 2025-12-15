import tkinter as tk
from tkinter import ttk, messagebox
from .base_form import BaseForm
from db.connection import fetchall, execute


class CarForm(BaseForm):
    def __init__(self, parent):
        super().__init__(parent, 'Управление автомобилями', '1000x700')

        self.table_name = "cars"
        self.columns_config = [
            ('car_code', 'ID', 50, 'center'),
            ('vin', 'VIN', 150, 'w'),
            ('owner_name', 'Владелец', 120, 'w'),
            ('owner_phone', 'Телефон', 120, 'w'),
            ('brand', 'Марка', 100, 'w'),
            ('model', 'Модель', 100, 'w'),
            ('year', 'Год', 60, 'center'),
            ('license_plate', 'Номер', 100, 'w')
        ]

        self.search_fields = ['vin', 'owner_name', 'brand', 'model', 'license_plate']
        self.filter_fields = ['brand', 'year']
        self.sort_fields = ['car_code', 'vin', 'owner_name', 'brand', 'model', 'year', 'license_plate']

        self.edit_fields = [
            ('vin', 'VIN:', 'entry', 20),
            ('owner_name', 'Владелец:', 'entry', 20),
            ('owner_phone', 'Телефон:', 'entry', 15),
            ('brand', 'Марка:', 'entry', 15),
            ('model', 'Модель:', 'entry', 15),
            ('year', 'Год:', 'entry', 10),
            ('license_plate', 'Номер:', 'entry', 15)
        ]

        self.initialize_form()

    def create_widgets(self):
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

        nav_frame = ttk.Frame(self.window)
        nav_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(nav_frame, text="<<", command=self.first_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text="<", command=self.prev_record).pack(side=tk.LEFT, padx=2)

        self.position_label = ttk.Label(nav_frame, text="Запись 0 из 0")
        self.position_label.pack(side=tk.LEFT, padx=10)

        ttk.Button(nav_frame, text=">", command=self.next_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text=">>", command=self.last_record).pack(side=tk.LEFT, padx=2)

        columns = [col[1] for col in self.columns_config]
        self.tree = ttk.Treeview(self.window, columns=columns, show='headings')

        for col_config in self.columns_config:
            col_name, col_text, width, anchor = col_config
            self.tree.heading(col_text, text=col_text)
            anchor_option = {'center': 'center', 'w': 'w'}.get(anchor, 'w')
            self.tree.column(col_text, width=width, anchor=anchor_option)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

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

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text='Добавить', command=self.add_record).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Обновить список', command=self.clear_filters).pack(side=tk.LEFT, padx=5)

        # Привязка события выбора
        self.tree.bind('<<TreeviewSelect>>', self.on_record_select)

    def load_data(self, search_text="", filter_field=None, filter_value=None, sort_field=None, sort_order="ASC"):
        """Загружает данные автомобилей с учетом фильтров и сортировки"""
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
            # Для числовых полей (год) нужно преобразование
            if filter_field == 'year':
                try:
                    year_value = int(filter_value)
                    conditions.append(f"{filter_field} = %s")
                    params.append(year_value)
                except ValueError:
                    pass
            else:
                conditions.append(f"{filter_field} = %s")
                params.append(filter_value)

        # Добавляем WHERE если есть условия
        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        # Добавляем сортировку
        if sort_field and sort_field != 'по умолчанию':
            query += f" ORDER BY {sort_field} {sort_order}"
        else:
            query += " ORDER BY car_code ASC"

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
        """Обновляет информацию об автомобиле"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите автомобиль для редактирования!")
            return

        car_id = self.all_records[self.current_position]['car_code']

        # Получаем значения из полей редактирования
        vin = self.edit_widgets['vin'].get().strip()
        owner_name = self.edit_widgets['owner_name'].get().strip()
        owner_phone = self.edit_widgets['owner_phone'].get().strip()
        brand = self.edit_widgets['brand'].get().strip()
        model = self.edit_widgets['model'].get().strip()
        year = self.edit_widgets['year'].get().strip()
        license_plate = self.edit_widgets['license_plate'].get().strip()

        if not vin or not owner_name or not brand or not model:
            messagebox.showerror("Ошибка", "VIN, владелец, марка и модель обязательны!")
            return

        try:
            # Преобразуем год в число если указан
            year_int = int(year) if year else None

            execute("""
                UPDATE cars 
                SET vin = %s, owner_name = %s, owner_phone = %s, 
                    brand = %s, model = %s, year = %s, license_plate = %s
                WHERE car_code = %s
            """, (vin, owner_name, owner_phone if owner_phone else None,
                  brand, model, year_int, license_plate if license_plate else None, car_id))

            messagebox.showinfo("Успех", "Информация об автомобиле обновлена!")
            # Перезагружаем с текущими фильтрами
            self.search_data()

        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить запись: {e}")

    def add_record(self):
        """Добавляет новый автомобиль"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Добавить автомобиль")
        dialog.geometry('400x400')
        dialog.grab_set()

        # Поля ввода
        fields = [
            ('vin', 'VIN *:', 'entry'),
            ('owner_name', 'Владелец *:', 'entry'),
            ('owner_phone', 'Телефон:', 'entry'),
            ('brand', 'Марка *:', 'entry'),
            ('model', 'Модель *:', 'entry'),
            ('year', 'Год:', 'entry'),
            ('license_plate', 'Номер:', 'entry')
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
            required = ['vin', 'owner_name', 'brand', 'model']
            for field in required:
                if not data[field]:
                    messagebox.showerror("Ошибка", f"Поле {field} обязательно!")
                    return

            try:
                # Проверка уникальности VIN
                existing = fetchall("SELECT car_code FROM cars WHERE vin = %s", (data['vin'],))
                if existing:
                    messagebox.showerror("Ошибка", "Автомобиль с таким VIN уже существует!")
                    return

                # Преобразование года
                if data['year']:
                    try:
                        data['year'] = int(data['year'])
                    except ValueError:
                        messagebox.showerror("Ошибка", "Год должен быть числом!")
                        return
                else:
                    data['year'] = None

                execute("""
                    INSERT INTO cars (vin, owner_name, owner_phone, brand, model, year, license_plate) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (data['vin'], data['owner_name'], data['owner_phone'] or None,
                      data['brand'], data['model'], data['year'], data['license_plate'] or None))

                messagebox.showinfo('Успех', 'Автомобиль добавлен!')
                self.search_data()  # Используем search_data вместо load_data
                dialog.destroy()

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить автомобиль: {e}")

        # Кнопки
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, pady=20)

        ttk.Button(btn_frame, text="Сохранить", command=save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

        entries['vin'].focus()

    def delete_record(self):
        """Удаляет автомобиль"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите автомобиль для удаления!")
            return

        car_id = self.all_records[self.current_position]['car_code']
        car_info = f"{self.all_records[self.current_position]['brand']} {self.all_records[self.current_position]['model']}"

        confirm = messagebox.askyesno(
            "Подтверждение",
            f"Вы уверены, что хотите удалить автомобиль '{car_info}'?\n\n"
            "Внимание: Это может нарушить связи в системе!"
        )

        if confirm:
            try:
                execute("DELETE FROM cars WHERE car_code = %s", (car_id,))
                messagebox.showinfo('Успех', 'Автомобиль удален!')
                self.search_data()  # Используем search_data вместо load_data
            except Exception as e:
                if 'foreign key constraint' in str(e).lower():
                    messagebox.showerror(
                        "Ошибка",
                        "Нельзя удалить автомобиль!\n\n"
                        "Этот автомобиль используется в таблице repairs (ремонты).\n"
                        "Сначала удалите связанные ремонты."
                    )
                else:
                    messagebox.showerror("Ошибка", f"Не удалось удалить автомобиль: {e}")