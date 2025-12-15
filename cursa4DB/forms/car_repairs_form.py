# car_repairs_form.py - чистая форма добавления машины и ремонта одной кнопкой
import tkinter as tk
from tkinter import ttk, messagebox
from db.connection import fetchall, execute


class CarRepairsForm:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title('Добавить машину с ремонтом')
        self.window.geometry('800x600')

        # Данные для выпадающих списков
        self.workshops = []
        self.teams = []
        self.malfunctions = []
        self.load_reference_data()

        self.create_widgets()

    def load_reference_data(self):
        """Загружает справочные данные"""
        self.workshops = fetchall("SELECT workshop_code, name FROM workshops ORDER BY name")
        self.teams = fetchall("SELECT team_code, name FROM teams ORDER BY name")
        self.malfunctions = fetchall("SELECT malfunction_code, name FROM malfunctions ORDER BY name")

    def create_widgets(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        ttk.Label(main_frame,
                  text="Добавление машины с ремонтом",
                  font=('Arial', 14, 'bold')).pack(pady=(0, 20))

        ttk.Label(main_frame,
                  text="Заполните данные машины и ремонта. По кнопке ниже добавится запись в обе таблицы.",
                  foreground="blue").pack(pady=(0, 20))

        # === ФОРМА ДЛЯ МАШИНЫ ===
        car_frame = ttk.LabelFrame(main_frame, text="Данные машины (таблица cars)", padding=15)
        car_frame.pack(fill=tk.X, pady=(0, 20))

        # Сетка для полей машины
        car_grid = ttk.Frame(car_frame)
        car_grid.pack(fill=tk.X)

        # Поля машины в 2 колонки
        car_fields = [
            ('vin', 'VIN *:', 25, 0, 0),
            ('brand', 'Марка *:', 20, 0, 2),
            ('model', 'Модель *:', 20, 0, 4),
            ('license_plate', 'Номер:', 15, 1, 0),
            ('owner_name', 'Владелец *:', 20, 1, 2),
            ('owner_phone', 'Телефон:', 15, 1, 4),
            ('year', 'Год:', 10, 2, 0)
        ]

        self.car_entries = {}
        for field, label, width, row, col in car_fields:
            frame = ttk.Frame(car_grid)
            frame.grid(row=row, column=col, padx=10, pady=8, sticky="w")

            ttk.Label(frame, text=label).pack(side=tk.LEFT)
            entry = ttk.Entry(frame, width=width)
            entry.pack(side=tk.LEFT, padx=(5, 0))
            self.car_entries[field] = entry

        # === ФОРМА ДЛЯ РЕМОНТА ===
        repair_frame = ttk.LabelFrame(main_frame, text="Данные ремонта (таблица repairs)", padding=15)
        repair_frame.pack(fill=tk.X, pady=(0, 20))

        repair_grid = ttk.Frame(repair_frame)
        repair_grid.pack(fill=tk.X)

        # Неисправность (обязательное поле)
        ttk.Label(repair_grid, text="Неисправность *:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.repair_malfunction_combo = ttk.Combobox(repair_grid, width=35, state='readonly')
        self.repair_malfunction_combo.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # Мастерская (опционально)
        ttk.Label(repair_grid, text="Мастерская:").grid(row=0, column=2, sticky="w", padx=10, pady=10)
        self.repair_workshop_combo = ttk.Combobox(repair_grid, width=25, state='readonly')
        self.repair_workshop_combo.grid(row=0, column=3, padx=10, pady=10, sticky="w")

        # Бригада (опционально)
        ttk.Label(repair_grid, text="Бригада:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.repair_team_combo = ttk.Combobox(repair_grid, width=35, state='readonly')
        self.repair_team_combo.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        # Часы работы
        ttk.Label(repair_grid, text="Часы работы:").grid(row=1, column=2, sticky="w", padx=10, pady=10)
        self.repair_hours_entry = ttk.Entry(repair_grid, width=10)
        self.repair_hours_entry.grid(row=1, column=3, padx=10, pady=10, sticky="w")
        self.repair_hours_entry.insert(0, "2")

        # Заполняем выпадающие списки
        self.update_combos()

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)

        # Большая акцентная кнопка
        style = ttk.Style()
        style.configure("Accent.TButton", font=('Arial', 12, 'bold'), padding=15)

        self.add_both_btn = ttk.Button(btn_frame,
                                       text="ДОБАВИТЬ МАШИНУ И РЕМОНТ",
                                       command=self.add_car_and_repair,
                                       style="Accent.TButton",
                                       width=30)
        self.add_both_btn.pack()

        # Информация о том, что делает кнопка
        info_text = """
        Эта кнопка выполняет две операции:
        1. Добавляет новую машину в таблицу 'cars'
        2. Добавляет ремонт для этой машины в таблицу 'repairs'

        Ввод данных в две таблицы с отношением 1:М осуществляется одним нажатием!
        """

        info_label = ttk.Label(main_frame,
                               text=info_text,
                               justify=tk.CENTER,
                               foreground="green",
                               background="#f0f8ff",
                               relief="solid",
                               borderwidth=1,
                               padding=10)
        info_label.pack(fill=tk.X, pady=10)

        # Кнопка очистки формы
        ttk.Button(main_frame,
                   text="Очистить форму",
                   command=self.clear_form).pack(pady=10)

        # Фокус на первое поле
        self.car_entries['vin'].focus()

    def update_combos(self):
        """Заполняет выпадающие списки"""
        if self.malfunctions:
            self.repair_malfunction_combo['values'] = [m['name'] for m in self.malfunctions]
            self.repair_malfunction_combo.set(self.malfunctions[0]['name'] if self.malfunctions else '')

        if self.workshops:
            self.repair_workshop_combo['values'] = [w['name'] for w in self.workshops]
            self.repair_workshop_combo.set(self.workshops[0]['name'] if self.workshops else '')

        if self.teams:
            self.repair_team_combo['values'] = [t['name'] for t in self.teams]
            self.repair_team_combo.set(self.teams[0]['name'] if self.teams else '')

    def add_car_and_repair(self):
        """Основная функция: добавляет машину и ремонт одной кнопкой"""
        try:
            # === 1. ВАЛИДАЦИЯ ДАННЫХ МАШИНЫ ===
            car_data = {}
            required_car_fields = ['vin', 'brand', 'model', 'owner_name']

            for field in required_car_fields:
                value = self.car_entries[field].get().strip()
                if not value:
                    messagebox.showerror("Ошибка", f"Заполните поле машины: {field}")
                    self.car_entries[field].focus()
                    return
                car_data[field] = value

            # Дополнительные поля машины
            car_data['license_plate'] = self.car_entries['license_plate'].get().strip() or None
            car_data['owner_phone'] = self.car_entries['owner_phone'].get().strip() or None

            year_str = self.car_entries['year'].get().strip()
            if year_str:
                try:
                    car_data['year'] = int(year_str)
                except ValueError:
                    messagebox.showerror("Ошибка", "Год должен быть числом!")
                    return
            else:
                car_data['year'] = None

            # === 2. ВАЛИДАЦИЯ ДАННЫХ РЕМОНТА ===
            malfunction_name = self.repair_malfunction_combo.get()
            if not malfunction_name:
                messagebox.showerror("Ошибка", "Выберите неисправность!")
                self.repair_malfunction_combo.focus()
                return

            workshop_name = self.repair_workshop_combo.get() or None
            team_name = self.repair_team_combo.get() or None

            hours_str = self.repair_hours_entry.get().strip()
            if hours_str:
                try:
                    hours = int(hours_str)
                except ValueError:
                    messagebox.showerror("Ошибка", "Часы должны быть числом!")
                    return
            else:
                hours = 2  # значение по умолчанию

            # === 3. ПОЛУЧАЕМ ID ДЛЯ РЕМОНТА ===
            # Неисправность
            malfunction_id = None
            for m in self.malfunctions:
                if m['name'] == malfunction_name:
                    malfunction_id = m['malfunction_code']
                    break

            if not malfunction_id:
                messagebox.showerror("Ошибка", "Неизвестная неисправность!")
                return

            # Мастерская (если выбрана)
            workshop_id = None
            if workshop_name:
                for w in self.workshops:
                    if w['name'] == workshop_name:
                        workshop_id = w['workshop_code']
                        break
                else:
                    workshop_id = 1  # значение по умолчанию

            # Бригада (если выбрана)
            team_id = None
            if team_name:
                for t in self.teams:
                    if t['name'] == team_name:
                        team_id = t['team_code']
                        break
                else:
                    team_id = 1  # значение по умолчанию

            # === 4. ТРАНЗАКЦИЯ: ДОБАВЛЯЕМ МАШИНУ (cars) ===
            # Вставка в таблицу cars
            execute("""
                INSERT INTO cars (vin, brand, model, license_plate, owner_name, owner_phone, year)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (car_data['vin'], car_data['brand'], car_data['model'],
                  car_data['license_plate'], car_data['owner_name'],
                  car_data['owner_phone'], car_data['year']))

            # Получаем ID только что добавленной машины
            new_car = fetchall("SELECT car_code FROM cars WHERE vin = %s ORDER BY car_code DESC LIMIT 1",
                               (car_data['vin'],))

            if not new_car:
                messagebox.showerror("Ошибка", "Не удалось получить ID добавленной машины!")
                return

            car_id = new_car[0]['car_code']

            # === 5. ТРАНЗАКЦИЯ: ДОБАВЛЯЕМ РЕМОНТ (repairs) ===
            # Вставка в таблицу repairs с полученным car_id
            execute("""
                INSERT INTO repairs (car_code, malfunction_code, workshop_code, 
                                   team_code, status, actual_hours, start_date)
                VALUES (%s, %s, %s, %s, 'в работе', %s, CURRENT_DATE)
            """, (car_id, malfunction_id, workshop_id, team_id, hours))

            # === 6. СООБЩЕНИЕ ОБ УСПЕХЕ ===
            success_msg = (
                f"ДОБАВЛЕНО УСПЕШНО!\n\n"
                f"Машина (таблица cars):\n"
                f"ID: {car_id}\n"
                f"Марка/модель: {car_data['brand']} {car_data['model']}\n"
                f"VIN: {car_data['vin']}\n"
                f"Владелец: {car_data['owner_name']}\n\n"
                f"Ремонт (таблица repairs):\n"
                f"Неисправность: {malfunction_name}\n"
                f"Часы работы: {hours}\n"
                f"Статус: в работе\n\n"
                f"Связь 1:М установлена (машина → ремонт)"
            )

            messagebox.showinfo("Успех!", success_msg)

            # === 7. ОЧИСТКА ФОРМЫ ДЛЯ СЛЕДУЮЩЕГО ВВОДА ===
            self.clear_form()

        except Exception as e:
            error_msg = str(e).lower()
            if 'unique constraint' in error_msg or 'duplicate key' in error_msg:
                messagebox.showerror("Ошибка", "Машина с таким VIN уже существует!")
            elif 'foreign key constraint' in error_msg:
                messagebox.showerror("Ошибка", "Ошибка связи с справочными таблицами!")
            else:
                messagebox.showerror("Ошибка", f"Ошибка добавления:\n{str(e)}")

    def clear_form(self):
        """Очищает все поля формы"""
        # Очищаем поля машины
        for entry in self.car_entries.values():
            entry.delete(0, tk.END)

        # Сбрасываем выпадающие списки ремонта
        if self.malfunctions:
            self.repair_malfunction_combo.set(self.malfunctions[0]['name'])
        if self.workshops:
            self.repair_workshop_combo.set(self.workshops[0]['name'])
        if self.teams:
            self.repair_team_combo.set(self.teams[0]['name'])

        # Сбрасываем часы на значение по умолчанию
        self.repair_hours_entry.delete(0, tk.END)
        self.repair_hours_entry.insert(0, "2")
