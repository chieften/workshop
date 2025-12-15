# base_form.py
import tkinter as tk
from tkinter import ttk, messagebox
from db.connection import fetchall, execute


class BaseForm:

    def __init__(self, parent, title, geometry='900x600'):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry(geometry)

        # Конфигурация формы
        self.table_name = None
        self.columns_config = []
        self.search_fields = []
        self.filter_fields = []
        self.sort_fields = []
        self.edit_fields = []

        # Инициализация переменных
        self.current_position = 0
        self.total_records = 0
        self.all_records = []

        # Виджеты
        self.tree = None
        self.position_label = None
        self.edit_widgets = {}
        self.search_entry = None
        self.search_field_combo = None
        self.filter_combo = None
        self.filter_value_combo = None
        self.sort_combo = None
        self.sort_order_var = None

    def initialize_form(self):
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        pass

    def load_data(self, search_text="", filter_field=None, filter_value=None, sort_field=None, sort_order="ASC"):
        pass

    def add_record(self):
        """Добавляет запись - должен быть переопределен"""
        raise NotImplementedError("Метод add_record должен быть реализован в дочернем классе")

    def update_record(self):
        """Обновляет запись - должен быть переопределен"""
        raise NotImplementedError("Метод update_record должен быть реализован в дочернем классе")

    def delete_record(self):
        """Удаляет запись - должен быть переопределен"""
        raise NotImplementedError("Метод delete_record должен быть реализован в дочернем классе")

    def search_data(self):
        """Поиск данных"""
        if not hasattr(self, 'search_entry') or not self.search_entry:
            return

        search_text = self.search_entry.get().strip()
        search_field = self.search_field_combo.get() if hasattr(self,
                                                                'search_field_combo') and self.search_field_combo else None

        # Получаем параметры фильтрации и сортировки
        filter_field = self.filter_combo.get() if hasattr(self, 'filter_combo') and self.filter_combo else None
        filter_value = self.filter_value_combo.get() if hasattr(self,
                                                                'filter_value_combo') and self.filter_value_combo else None
        sort_field = self.sort_combo.get() if hasattr(self, 'sort_combo') and self.sort_combo else None
        sort_order = "DESC" if self.sort_order_var.get() == "убыв." else "ASC" if hasattr(self,
                                                                                          'sort_order_var') else "ASC"

        self.load_data(search_text, filter_field, filter_value, sort_field, sort_order)

    def on_filter_field_change(self, event):
        """Обработчик изменения поля фильтрации"""
        if not hasattr(self, 'filter_combo') or not self.filter_combo:
            return

        field = self.filter_combo.get()
        if not field or field == "нет":
            if hasattr(self, 'filter_value_combo'):
                self.filter_value_combo['values'] = []
                self.filter_value_combo.set('')
                self.filter_value_combo.config(state='disabled')
            return

        # Получаем уникальные значения для выбранного поля
        try:
            query = f"SELECT DISTINCT {field} FROM {self.table_name} WHERE {field} IS NOT NULL ORDER BY {field}"
            values = fetchall(query)

            if hasattr(self, 'filter_value_combo'):
                value_list = [str(v[field]) for v in values]
                self.filter_value_combo['values'] = value_list
                self.filter_value_combo.config(state='readonly')
                if value_list:
                    self.filter_value_combo.set(value_list[0])
        except Exception as e:
            print(f"Ошибка при загрузке значений фильтра: {e}")

    def on_record_select(self, event):
        """Обработчик выбора записи в таблице"""
        selection = self.tree.selection()
        if selection:
            index = self.tree.index(selection[0])
            self.current_position = index
            self.update_position_label()

            # Заполняем поля редактирования
            record = self.all_records[index]
            for field_name, widget in self.edit_widgets.items():
                if isinstance(widget, ttk.Entry):
                    widget.delete(0, tk.END)
                    value = record.get(field_name, '')
                    if value is not None:
                        widget.insert(0, str(value))

    def update_position_label(self):
        """Обновляет метку позиции"""
        if self.total_records > 0:
            self.position_label.config(text=f"Запись {self.current_position + 1} из {self.total_records}")
        else:
            self.position_label.config(text="Нет записей")

    def first_record(self):
        """Первая запись"""
        if self.total_records > 0:
            self.tree.selection_set(self.tree.get_children()[0])
            self.current_position = 0
            self.update_position_label()

    def prev_record(self):
        """Предыдущая запись"""
        if self.current_position > 0:
            self.current_position -= 1
            self.tree.selection_set(self.tree.get_children()[self.current_position])
            self.update_position_label()

    def next_record(self):
        """Следующая запись"""
        if self.current_position < self.total_records - 1:
            self.current_position += 1
            self.tree.selection_set(self.tree.get_children()[self.current_position])
            self.update_position_label()

    def last_record(self):
        """Последняя запись"""
        if self.total_records > 0:
            self.current_position = self.total_records - 1
            self.tree.selection_set(self.tree.get_children()[self.current_position])
            self.update_position_label()

    def clear_edit_fields(self):
        """Очищает поля редактирования"""
        for widget in self.edit_widgets.values():
            if isinstance(widget, ttk.Entry):
                widget.delete(0, tk.END)

    def clear_filters(self):
        """Очищает все фильтры"""
        if hasattr(self, 'search_entry'):
            self.search_entry.delete(0, tk.END)

        if hasattr(self, 'search_field_combo') and self.search_field_combo:
            self.search_field_combo.set('все поля')

        if hasattr(self, 'filter_combo') and self.filter_combo:
            self.filter_combo.set('нет')

        if hasattr(self, 'filter_value_combo') and self.filter_value_combo:
            self.filter_value_combo.set('')
            self.filter_value_combo.config(state='disabled')

        if hasattr(self, 'sort_combo') and self.sort_combo:
            self.sort_combo.set('по умолчанию')

        if hasattr(self, 'sort_order_var'):
            self.sort_order_var.set('возр.')

        self.load_data()