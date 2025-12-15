import tkinter as tk
from tkinter import ttk
from db.connection import fetchall
import threading


class ReportRepairCosts:
    """Отчет: стоимость ремонтов (использует представление repair_costs)"""

    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title('Отчёт: стоимость ремонтов')
        self.win.geometry('1000x600')

        # Фрейм параметров
        param_frame = ttk.LabelFrame(self.win, text="Параметры отчета", padding=10)
        param_frame.pack(fill='x', padx=8, pady=8)

        # Параметры фильтрации
        ttk.Label(param_frame, text='Марка авто:').grid(row=0, column=0, sticky='w', padx=5)
        self.brand_filter = ttk.Entry(param_frame, width=15)
        self.brand_filter.grid(row=0, column=1, padx=5)

        ttk.Label(param_frame, text='Минимальная стоимость:').grid(row=0, column=2, sticky='w', padx=5)
        self.min_cost = ttk.Entry(param_frame, width=10)
        self.min_cost.grid(row=0, column=3, padx=5)

        ttk.Label(param_frame, text='Максимальная стоимость:').grid(row=0, column=4, sticky='w', padx=5)
        self.max_cost = ttk.Entry(param_frame, width=10)
        self.max_cost.grid(row=0, column=5, padx=5)

        # Параметры сортировки
        ttk.Label(param_frame, text='Сортировка:').grid(row=1, column=0, sticky='w', pady=10, padx=5)
        self.sort_field = ttk.Combobox(param_frame,
                                       values=['repair_id', 'brand', 'model', 'labor_cost',
                                               'parts_cost', 'total_cost'],
                                       width=12, state='readonly')
        self.sort_field.set('total_cost')
        self.sort_field.grid(row=1, column=1, pady=10, padx=5)

        self.sort_order = ttk.Combobox(param_frame,
                                       values=['ASC', 'DESC'],
                                       width=8, state='readonly')
        self.sort_order.set('DESC')
        self.sort_order.grid(row=1, column=2, pady=10, padx=5)

        # Кнопки
        btn_frame = ttk.Frame(param_frame)
        btn_frame.grid(row=2, column=0, columnspan=6, pady=10)

        ttk.Button(btn_frame, text='Сформировать отчет',
                   command=self.generate_report).pack(side='left', padx=5)
        ttk.Button(btn_frame, text='Экспорт в CSV',
                   command=self.export_csv).pack(side='left', padx=5)

        # Treeview для отчета
        cols = [
            ('ID ремонта', 80),
            ('Марка', 120),
            ('Модель', 120),
            ('Номер', 100),
            ('Стоимость работ', 120),
            ('Стоимость запчастей', 130),
            ('Общая стоимость', 120)
        ]

        self.tree = ttk.Treeview(self.win, columns=[c[0] for c in cols], show='headings')
        for c, w in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor='center' if c != 'Марка' else 'w')
        self.tree.pack(fill='both', expand=True, padx=8, pady=8)

        # Статистика
        stats_frame = ttk.Frame(self.win)
        stats_frame.pack(fill='x', padx=8, pady=5)

        self.total_label = ttk.Label(stats_frame, text="Всего записей: 0")
        self.total_label.pack(side='left', padx=10)

        self.cost_label = ttk.Label(stats_frame, text="Общая стоимость: 0.00 ₽")
        self.cost_label.pack(side='left', padx=10)

        # Статус бар
        self.status_var = tk.StringVar(value="Готов к формированию отчета")
        status_bar = ttk.Label(self.win, textvariable=self.status_var, relief='sunken')
        status_bar.pack(side='bottom', fill='x')

        self.generate_report()

    def generate_report(self):
        """Запуск формирования отчета в отдельном потоке"""
        threading.Thread(target=self.load_report, daemon=True).start()

    def load_report(self):
        """Формирование отчета с учетом фильтров и сортировки"""
        self.win.after(0, lambda: self.status_var.set("Формирование отчета..."))

        # Получаем параметры
        brand = self.brand_filter.get().strip()
        min_cost = self.min_cost.get().strip()
        max_cost = self.max_cost.get().strip()
        sort_field = self.sort_field.get()
        sort_order = self.sort_order.get()

        # Строим запрос
        query = "SELECT * FROM repair_costs"
        conditions = []
        params = []

        if brand:
            conditions.append("brand ILIKE %s")
            params.append(f"%{brand}%")

        if min_cost:
            try:
                min_val = float(min_cost)
                conditions.append("total_cost >= %s")
                params.append(min_val)
            except ValueError:
                pass

        if max_cost:
            try:
                max_val = float(max_cost)
                conditions.append("total_cost <= %s")
                params.append(max_val)
            except ValueError:
                pass

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        # Добавляем сортировку
        query += f" ORDER BY {sort_field} {sort_order}"

        try:
            rows = fetchall(query, params)

            # Вычисляем итоги
            total_cost = sum(row['total_cost'] for row in rows)

            self.win.after(0, lambda: self._populate_table(rows))
            self.win.after(0, lambda: self._update_stats(len(rows), total_cost))
            self.win.after(0, lambda: self.status_var.set(
                f"Отчет сформирован. Записей: {len(rows)}"
            ))

        except Exception as e:
            self.win.after(0, lambda: self.status_var.set(f"Ошибка: {str(e)}"))

    def _populate_table(self, rows):
        """Заполнение таблицы данными"""
        self.tree.delete(*self.tree.get_children())

        for row in rows:
            self.tree.insert('', 'end', values=(
                row['repair_id'],
                row['brand'],
                row['model'],
                row['license_plate'],
                f"{row['labor_cost']:.2f} ₽",
                f"{row['parts_cost']:.2f} ₽",
                f"{row['total_cost']:.2f} ₽"
            ))

    def _update_stats(self, total_records, total_cost):
        """Обновление статистики"""
        self.total_label.config(text=f"Всего записей: {total_records}")
        self.cost_label.config(text=f"Общая стоимость: {total_cost:.2f} ₽")

    def export_csv(self):
        """Экспорт отчета в CSV"""
        try:
            import csv
            from tkinter import filedialog

            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )

            if file_path:
                # Получаем данные из treeview
                data = []
                headers = [self.tree.heading(col)['text'] for col in self.tree['columns']]

                for item in self.tree.get_children():
                    values = self.tree.item(item)['values']
                    data.append(values)

                with open(file_path, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(headers)
                    writer.writerows(data)

                self.status_var.set(f"Отчет сохранен в {file_path}")

        except Exception as e:
            self.status_var.set(f"Ошибка экспорта: {str(e)}")