import tkinter as tk
from tkinter import ttk
from db.connection import fetchall
import threading


class ReportActiveRepairs:
    """Отчет: текущие (активные) ремонты с использованием существующей VIEW"""

    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title('Отчёт: текущие ремонты (из существующей VIEW)')
        self.win.geometry('1200x600')

        # Информация об использовании существующей VIEW
        info_frame = ttk.Frame(self.win, padding=5)
        info_frame.pack(fill='x', padx=8, pady=5)

        # Фрейм параметров
        param_frame = ttk.LabelFrame(self.win, text="Параметры отчета", padding=10)
        param_frame.pack(fill='x', padx=8, pady=8)

        # Фильтры (статус не нужен, так как VIEW уже фильтрует только 'в работе')
        ttk.Label(param_frame, text='Мастерская:').grid(row=0, column=0, sticky='w', padx=5)
        self.workshop_filter = ttk.Combobox(param_frame, width=20, state='readonly')
        self.workshop_filter.set('все')
        self.workshop_filter.grid(row=0, column=1, padx=5)

        ttk.Label(param_frame, text='Бригада:').grid(row=0, column=2, sticky='w', padx=5)
        self.team_filter = ttk.Combobox(param_frame, width=20, state='readonly')
        self.team_filter.set('все')
        self.team_filter.grid(row=0, column=3, padx=5)

        # Сортировка
        ttk.Label(param_frame, text='Сортировка:').grid(row=1, column=0, sticky='w', pady=10, padx=5)
        self.sort_field = ttk.Combobox(param_frame,
                                       values=['start_date', 'repair_id', 'car_info', 'workshop', 'team'],
                                       width=12, state='readonly')
        self.sort_field.set('start_date')
        self.sort_field.grid(row=1, column=1, pady=10, padx=5)

        self.sort_order = ttk.Combobox(param_frame,
                                       values=['ASC', 'DESC'],
                                       width=8, state='readonly')
        self.sort_order.set('DESC')
        self.sort_order.grid(row=1, column=2, pady=10, padx=5)

        # Кнопки
        btn_frame = ttk.Frame(param_frame)
        btn_frame.grid(row=2, column=0, columnspan=5, pady=10)

        ttk.Button(btn_frame, text='Сформировать отчет',
                   command=self.generate_report).pack(side='left', padx=5)
        ttk.Button(btn_frame, text='Обновить списки',
                   command=self.load_filter_lists).pack(side='left', padx=5)

        # Treeview для отчета
        cols = [
            ('ID', 60),
            ('Автомобиль', 180),
            ('Неисправность', 150),
            ('Мастерская', 120),
            ('Бригада', 120),
            ('Дата начала', 100),
            ('Затраченные часы', 100),
            ('Описание неисправности', 200)
        ]

        self.tree = ttk.Treeview(self.win, columns=[c[0] for c in cols], show='headings')
        for c, w in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w)

        # Добавляем скроллбар
        scrollbar = ttk.Scrollbar(self.win, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side='left', fill='both', expand=True, padx=(8, 0), pady=8)
        scrollbar.pack(side='right', fill='y', padx=(0, 8), pady=8)

        # Статистика
        stats_frame = ttk.Frame(self.win)
        stats_frame.pack(fill='x', padx=8, pady=5)

        self.total_label = ttk.Label(stats_frame, text="Текущих ремонтов: 0")
        self.total_label.pack(side='left', padx=10)

        self.view_info_label = ttk.Label(stats_frame, text="Источник: существующая VIEW 'active_repairs'")
        self.view_info_label.pack(side='right', padx=10)

        # Статус бар
        self.status_var = tk.StringVar(value="Готов к формированию отчета из существующей VIEW")
        status_bar = ttk.Label(self.win, textvariable=self.status_var, relief='sunken')
        status_bar.pack(side='bottom', fill='x')

        # Загружаем списки для фильтров
        self.load_filter_lists()
        self.generate_report()

    def load_filter_lists(self):
        """Загрузка списков для фильтров из существующей VIEW"""

        def _load():
            try:
                # Загружаем мастерские из существующей VIEW 'active_repairs'
                workshops = fetchall("""
                    SELECT DISTINCT w.name 
                    FROM active_repairs ar
                    JOIN workshops w ON ar.workshop_code = w.workshop_code
                    WHERE w.name IS NOT NULL 
                    ORDER BY w.name
                """)
                workshop_list = ['все'] + [w['name'] for w in workshops]

                # Загружаем бригады из существующей VIEW 'active_repairs'
                teams = fetchall("""
                    SELECT DISTINCT t.name 
                    FROM active_repairs ar
                    JOIN teams t ON ar.team_code = t.team_code
                    WHERE t.name IS NOT NULL 
                    ORDER BY t.name
                """)
                team_list = ['все'] + [t['name'] for t in teams]

                self.win.after(0, lambda: self._update_filter_lists(workshop_list, team_list))

            except Exception as e:
                print(f"Ошибка загрузки фильтров из существующей VIEW: {e}")
                self.win.after(0, lambda: self._update_filter_lists(['все'], ['все']))

        threading.Thread(target=_load, daemon=True).start()

    def _update_filter_lists(self, workshop_list, team_list):
        """Обновление списков в фильтрах"""
        self.workshop_filter['values'] = workshop_list
        self.team_filter['values'] = team_list

    def generate_report(self):
        """Запуск формирования отчета из существующей VIEW"""
        threading.Thread(target=self.load_report_from_existing_view, daemon=True).start()

    def load_report_from_existing_view(self):
        """Формирование отчета из существующей VIEW active_repairs"""
        self.win.after(0, lambda: self.status_var.set("Формирование отчета из существующей VIEW..."))

        # Получаем параметры
        workshop = self.workshop_filter.get()
        team = self.team_filter.get()
        sort_field = self.sort_field.get()
        sort_order = self.sort_order.get()

        query = '''
            SELECT 
                ar.repair_id,
                c.brand || ' ' || c.model || ' (' || COALESCE(c.license_plate, 'без номера') || ')' as car_info,
                COALESCE(m.name, 'Не указана') as malfunction,
                COALESCE(w.name, 'Не указана') as workshop,
                COALESCE(t.name, 'Не указана') as team,
                ar.start_date,
                ar.actual_hours,
                COALESCE(m.description, '') as description
            FROM active_repairs ar
            LEFT JOIN cars c ON ar.car_code = c.car_code
            LEFT JOIN malfunctions m ON ar.malfunction_code = m.malfunction_code
            LEFT JOIN workshops w ON ar.workshop_code = w.workshop_code
            LEFT JOIN teams t ON ar.team_code = t.team_code
        '''

        params = []

        # Фильтры
        if workshop != 'все':
            query += " AND w.name = %s"
            params.append(workshop)

        if team != 'все':
            query += " AND t.name = %s"
            params.append(team)

        # Маппинг полей сортировки
        sort_mapping = {
            'start_date': 'ar.start_date',
            'repair_id': 'ar.repair_id',
            'car_info': 'car_info',
            'workshop': 'w.name',
            'team': 't.name'
        }

        sort_expr = sort_mapping.get(sort_field, 'ar.start_date')
        query += f" ORDER BY {sort_expr} {sort_order}"

        try:
            rows = fetchall(query, params)

            self.win.after(0, lambda: self._populate_table(rows))
            self.win.after(0, lambda: self._update_stats(len(rows)))
            self.win.after(0, lambda: self.status_var.set(
                f"Отчет сформирован из существующей VIEW. Активных ремонтов: {len(rows)}"
            ))

        except Exception as e:
            error_msg = str(e)
            self.win.after(0, lambda: self.status_var.set(f"Ошибка SQL: {error_msg}"))
            print(f"Ошибка SQL: {error_msg}")
            print(f"Запрос: {query}")
            print(f"Параметры: {params}")

    def _populate_table(self, rows):
        """Заполнение таблицы"""
        self.tree.delete(*self.tree.get_children())

        for row in rows:
            # Форматируем дату
            start_date = ''
            if row['start_date']:
                if hasattr(row['start_date'], 'strftime'):
                    start_date = row['start_date'].strftime('%d.%m.%Y')
                else:
                    start_date = str(row['start_date'])

            self.tree.insert('', 'end', values=(
                row['repair_id'],
                row['car_info'],
                row['malfunction'],
                row['workshop'],
                row['team'],
                start_date,
                row['actual_hours'] if row['actual_hours'] else '-',
                row['description'][:50] + '...' if row['description'] and len(row['description']) > 50 else row[
                    'description']
            ))

    def _update_stats(self, total_repairs):
        """Обновление статистики"""
        self.total_label.config(text=f"Текущих ремонтов (из VIEW 'active_repairs'): {total_repairs}")