# staff_form.py
import tkinter as tk
from tkinter import ttk, messagebox
from db.connection import fetchall, execute


class StaffForm:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title('Управление сотрудниками')
        self.window.geometry('900x600')

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        # Таблица
        columns = ('Мастерская', 'ИНН', 'Бригада', 'ФИО', 'Должность', 'Дата приема', 'Зарплата')
        self.tree = ttk.Treeview(self.window, columns=columns, show='headings')

        # Настраиваем колонки
        self.tree.heading('Мастерская', text='Мастерская')
        self.tree.heading('ИНН', text='ИНН')
        self.tree.heading('Бригада', text='Бригада')
        self.tree.heading('ФИО', text='ФИО')
        self.tree.heading('Должность', text='Должность')
        self.tree.heading('Дата приема', text='Дата приема')
        self.tree.heading('Зарплата', text='Зарплата')

        # Устанавливаем ширину колонок
        self.tree.column('Мастерская', width=100)
        self.tree.column('ИНН', width=120)
        self.tree.column('Бригада', width=100)
        self.tree.column('ФИО', width=150)
        self.tree.column('Должность', width=120)
        self.tree.column('Дата приема', width=100)
        self.tree.column('Зарплата', width=100)

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Кнопки
        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text='Добавить', command=self.add_staff).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Обновить', command=self.load_data).pack(side=tk.LEFT, padx=5)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        staff = fetchall("""
            SELECT s.*, w.name as workshop_name, t.name as team_name 
            FROM staff s
            LEFT JOIN workshops w ON s.workshop_code = w.workshop_code
            LEFT JOIN teams t ON s.team_code = t.team_code
            ORDER BY s.full_name
        """)

        for employee in staff:
            self.tree.insert('', tk.END, values=(
                employee['workshop_name'],
                employee['inn'],
                employee['team_name'],
                employee['full_name'],
                employee['position'],
                employee['hire_date'],
                f"{employee['salary']:.2f} ₽" if employee['salary'] else "не указана"
            ))

    def add_staff(self):
        dialog = tk.Toplevel(self.window)
        dialog.title("Добавить сотрудника")
        dialog.geometry('500x450')
        dialog.grab_set()

        # Получаем списки для выпадающих списков
        workshops = fetchall("SELECT workshop_code, name FROM workshops ORDER BY name")
        teams = fetchall("SELECT team_code, name FROM teams ORDER BY name")

        workshop_names = [w['name'] for w in workshops]
        workshop_ids = {w['name']: w['workshop_code'] for w in workshops}
        team_names = [t['name'] for t in teams]
        team_ids = {t['name']: t['team_code'] for t in teams}

        # Поля ввода
        ttk.Label(dialog, text="ИНН *:").pack(pady=5)
        inn_entry = ttk.Entry(dialog, width=30)
        inn_entry.pack(pady=5)

        ttk.Label(dialog, text="Мастерская:").pack(pady=5)
        workshop_combo = ttk.Combobox(dialog, values=workshop_names, width=27)
        workshop_combo.pack(pady=5)
        if workshop_names:
            workshop_combo.set(workshop_names[0])

        ttk.Label(dialog, text="Бригада:").pack(pady=5)
        team_combo = ttk.Combobox(dialog, values=team_names, width=27)
        team_combo.pack(pady=5)
        if team_names:
            team_combo.set(team_names[0])

        ttk.Label(dialog, text="ФИО *:").pack(pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=5)

        ttk.Label(dialog, text="Должность *:").pack(pady=5)
        position_entry = ttk.Entry(dialog, width=30)
        position_entry.pack(pady=5)

        ttk.Label(dialog, text="Зарплата:").pack(pady=5)
        salary_entry = ttk.Entry(dialog, width=30)
        salary_entry.pack(pady=5)

        def save():
            inn = inn_entry.get().strip()
            workshop_name = workshop_combo.get()
            team_name = team_combo.get()
            full_name = name_entry.get().strip()
            position = position_entry.get().strip()
            salary = salary_entry.get().strip()

            if not inn or not full_name or not position:
                messagebox.showerror("Ошибка", "ИНН, ФИО и должность обязательны!")
                return

            try:
                workshop_id = workshop_ids.get(workshop_name, 1)
                team_id = team_ids.get(team_name, 1)
                salary_float = float(salary) if salary else None

                execute("""
                    INSERT INTO staff (workshop_code, inn, team_code, full_name, position, salary) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (workshop_id, inn, team_id, full_name, position, salary_float))

                messagebox.showinfo('Успех', 'Сотрудник добавлен!')
                self.load_data()
                dialog.destroy()

            except ValueError:
                messagebox.showerror("Ошибка", "Зарплата должна быть числом!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить: {e}")

        # Кнопки
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill=tk.X, pady=20)

        ttk.Button(btn_frame, text="Сохранить", command=save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

        inn_entry.focus()