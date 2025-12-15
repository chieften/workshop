import tkinter as tk
from tkinter import ttk
from db.connection import fetchall
import threading


class ReportTeamPerformance:
    """Отчет: производительность бригад (использует представление team_performance)"""

    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title('Отчёт: производительность бригад')
        self.win.geometry('900x600')

        # Фрейм параметров
        param_frame = ttk.LabelFrame(self.win, text="Параметры отчета", padding=10)
        param_frame.pack(fill='x', padx=8, pady=8)

        # Период отчета
        ttk.Label(param_frame, text='Год:').grid(row=0, column=0, sticky='w', padx=5)
        self.year_filter = ttk.Combobox(param_frame,
                                        values=['Все годы', '2023', '2024', '2025'],
                                        width=10, state='readonly')
        self.year_filter.set('Все годы')
        self.year_filter.grid(row=0, column=1, padx=5)

        ttk.Label(param_frame, text='Минимум ремонтов:').grid(row=0, column=2, sticky='w', padx=5)
        self.min_repairs = ttk.Spinbox(param_frame, from_=0, to=1000, width=8)
        self.min_repairs.set('0')
        self.min_repairs.grid(row=0, column=3, padx=5)

        # Сортировка
        ttk.Label(param_frame, text='Сортировка:').grid(row=1, column=0, sticky='w', pady=10, padx=5)
        self.sort_field = ttk.Combobox(param_frame,
                                       values=['team_name', 'total_repairs', 'avg_repair_hours',
                                               'total_work_cost', 'efficiency'],
                                       width=15, state='readonly')
        self.sort_field.set('total_repairs')
        self.sort_field.grid(row=1, column=1, pady=10, padx=5)

        self.sort_order = ttk.Combobox(param_frame,
                                       values=['ASC', 'DESC'],
                                       width=8, state='readonly')
        self.sort_order.set('DESC')
        self.sort_order.grid(row=1, column=2, pady=10, padx=5)

        # Дополнительные параметры
        ttk.Label(param_frame, text='Показать эффективность:').grid(row=1, column=3, sticky='w', pady=10, padx=5)
        self.show_efficiency = tk.BooleanVar(value=True)
        ttk.Checkbutton(param_frame, variable=self.show_efficiency).grid(row=1, column=4, pady=10, padx=5)

        # Кнопки
        btn_frame = ttk.Frame(param_frame)
        btn_frame.grid(row=2, column=0, columnspan=5, pady=10)

        ttk.Button(btn_frame, text='Сформировать отчет',
                   command=self.generate_report).pack(side='left', padx=5)
        ttk.Button(btn_frame, text='Показать график',
                   command=self.show_chart).pack(side='left', padx=5)

        # Treeview для отчета
        cols = [
            ('Бригада', 150),
            ('Выполнено ремонтов', 120),
            ('Среднее время (часы)', 130),
            ('Стоимость работ', 120),
            ('Эффективность', 100),
            ('Рейтинг', 80)
        ]

        self.tree = ttk.Treeview(self.win, columns=[c[0] for c in cols], show='headings')
        for c, w in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor='center')
        self.tree.pack(fill='both', expand=True, padx=8, pady=8)

        # Статистика
        stats_frame = ttk.Frame(self.win)
        stats_frame.pack(fill='x', padx=8, pady=5)

        self.teams_label = ttk.Label(stats_frame, text="Бригад в отчете: 0")
        self.teams_label.pack(side='left', padx=10)

        self.total_repairs_label = ttk.Label(stats_frame, text="Всего ремонтов: 0")
        self.total_repairs_label.pack(side='left', padx=10)

        self.avg_hours_label = ttk.Label(stats_frame, text="Среднее время: 0.0 часов")
        self.avg_hours_label.pack(side='left', padx=10)

        # Статус бар
        self.status_var = tk.StringVar(value="Готов к формированию отчета")
        status_bar = ttk.Label(self.win, textvariable=self.status_var, relief='sunken')
        status_bar.pack(side='bottom', fill='x')

        self.generate_report()

    def generate_report(self):
        """Запуск формирования отчета"""
        threading.Thread(target=self.load_report, daemon=True).start()

    def load_report(self):
        """Формирование отчета с расчетом эффективности"""
        self.win.after(0, lambda: self.status_var.set("Формирование отчета..."))

        # Получаем параметры
        year = self.year_filter.get()
        min_repairs = int(self.min_repairs.get())
        sort_field = self.sort_field.get()
        sort_order = self.sort_order.get()
        show_eff = self.show_efficiency.get()

        # Базовый запрос из представления
        query = '''
            SELECT 
                team_code,
                team_name,
                total_repairs,
                ROUND(avg_repair_hours, 1) as avg_repair_hours,
                total_work_cost,
                -- Расчет эффективности: стоимость работ / количество ремонтов
                CASE 
                    WHEN total_repairs > 0 THEN 
                        ROUND(total_work_cost / total_repairs, 2)
                    ELSE 0
                END as efficiency_per_repair
            FROM team_performance
        '''

        conditions = []
        params = []

        # Фильтр по количеству ремонтов
        conditions.append("total_repairs >= %s")
        params.append(min_repairs)

        # Фильтр по году (если выбран)
        if year != 'Все годы':
            conditions.append(
                "EXTRACT(YEAR FROM (SELECT MAX(end_date) FROM repairs r WHERE r.team_code = team_performance.team_code)) = %s")
            params.append(int(year))

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        # Маппинг полей сортировки
        sort_mapping = {
            'team_name': 'team_name',
            'total_repairs': 'total_repairs',
            'avg_repair_hours': 'avg_repair_hours',
            'total_work_cost': 'total_work_cost',
            'efficiency': 'efficiency_per_repair'
        }

        sort_expr = sort_mapping.get(sort_field, 'total_repairs')
        query += f" ORDER BY {sort_expr} {sort_order}"

        try:
            rows = fetchall(query, params)

            # Вычисляем общую статистику
            total_teams = len(rows)
            total_all_repairs = sum(row['total_repairs'] for row in rows)
            avg_all_hours = 0
            if rows:
                avg_all_hours = sum(row['avg_repair_hours'] or 0 for row in rows) / total_teams

            # Добавляем рейтинг
            sorted_rows = sorted(rows, key=lambda x: x['total_repairs'], reverse=True)
            for i, row in enumerate(sorted_rows, 1):
                row['rating'] = i

            self.win.after(0, lambda: self._populate_table(sorted_rows, show_eff))
            self.win.after(0, lambda: self._update_stats(total_teams, total_all_repairs, avg_all_hours))
            self.win.after(0, lambda: self.status_var.set(
                f"Отчет сформирован. Бригад: {total_teams}, Всего ремонтов: {total_all_repairs}"
            ))

        except Exception as e:
            self.win.after(0, lambda: self.status_var.set(f"Ошибка: {str(e)}"))

    def _populate_table(self, rows, show_efficiency):
        """Заполнение таблицы"""
        self.tree.delete(*self.tree.get_children())

        for row in rows:
            efficiency_display = f"{row['efficiency_per_repair']:.2f} ₽/ремонт" if show_efficiency else "—"

            self.tree.insert('', 'end', values=(
                row['team_name'],
                row['total_repairs'],
                f"{row['avg_repair_hours']:.1f}" if row['avg_repair_hours'] else "-",
                f"{row['total_work_cost']:.2f} ₽" if row['total_work_cost'] else "0.00 ₽",
                efficiency_display,
                row.get('rating', '-')
            ))

    def _update_stats(self, total_teams, total_repairs, avg_hours):
        """Обновление статистики"""
        self.teams_label.config(text=f"Бригад в отчете: {total_teams}")
        self.total_repairs_label.config(text=f"Всего ремонтов: {total_repairs}")
        self.avg_hours_label.config(text=f"Среднее время: {avg_hours:.1f} часов")

    def show_chart(self):
        """Показать график производительности"""
        try:
            import matplotlib.pyplot as plt
            import numpy as np

            # Получаем данные из treeview
            teams = []
            repairs = []

            for item in self.tree.get_children():
                values = self.tree.item(item)['values']
                teams.append(values[0])
                repairs.append(values[1])

            if not teams:
                self.status_var.set("Нет данных для построения графика")
                return

            # Создаем график
            plt.figure(figsize=(10, 6))
            colors = plt.cm.Set3(np.linspace(0, 1, len(teams)))

            bars = plt.barh(teams, repairs, color=colors)
            plt.xlabel('Количество ремонтов')
            plt.title('Производительность бригад')
            plt.grid(axis='x', alpha=0.3)

            # Добавляем значения на столбцы
            for bar, repair in zip(bars, repairs):
                plt.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                         str(repair), va='center')

            plt.tight_layout()
            plt.show()

        except ImportError:
            self.status_var.set("Для построения графиков установите matplotlib")
        except Exception as e:
            self.status_var.set(f"Ошибка построения графика: {str(e)}")