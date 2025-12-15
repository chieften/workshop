# main.py
import tkinter as tk
from tkinter import ttk
from forms.workshop_form import WorkshopForm
from forms.team_form import TeamForm
from forms.car_form import CarForm
from forms.malfunction_form import MalfunctionForm
from forms.staff_form import StaffForm
from forms.repair_form import RepairForm
from forms.car_repairs_form import CarRepairsForm

# Импортируем новые отчеты (те, что мы создали с фильтрами)
from reports.report_repair_costs import ReportRepairCosts
from reports.report_active_repairs import ReportActiveRepairs
from reports.report_team_performance import ReportTeamPerformance


def main():
    root = tk.Tk()
    root.title('Система управления автосервисом')
    root.geometry('1920x1080')

    frm = ttk.Frame(root, padding=20)
    frm.pack(expand=True, fill='both')

    ttk.Label(frm, text='Автосервис - Главное меню', font=('Segoe UI', 16, 'bold')).pack(pady=15)

    ttk.Label(frm, text='Управление данными', font=('Segoe UI', 12, 'bold')).pack(pady=(10, 5))

    ttk.Button(frm, text='Мастерские', width=35,
               command=lambda: WorkshopForm(root)).pack(pady=3)
    ttk.Button(frm, text='Бригады', width=35,
               command=lambda: TeamForm(root)).pack(pady=3)
    ttk.Button(frm, text='Машины', width=35,
               command=lambda: CarForm(root)).pack(pady=3)
    ttk.Button(frm, text='Неисправности', width=35,
               command=lambda: MalfunctionForm(root)).pack(pady=3)
    ttk.Button(frm, text='Сотрудники', width=35,
               command=lambda: StaffForm(root)).pack(pady=3)
    ttk.Button(frm, text='Ремонты', width=35,
               command=lambda: RepairForm(root)).pack(pady=3)

    ttk.Separator(frm).pack(fill='x', pady=12)
    ttk.Label(frm, text='Связи 1:М', font=('Segoe UI', 12, 'bold')).pack(pady=5)

    ttk.Button(frm, text='Машина → Ремонты (1:М)', width=35,
               command=lambda: CarRepairsForm(root)).pack(pady=3)

    ttk.Separator(frm).pack(fill='x', pady=12)
    ttk.Label(frm, text='Отчёты и аналитика', font=('Segoe UI', 12, 'bold')).pack(pady=5)

    # Отчеты с фильтрами и сортировкой
    ttk.Button(frm, text='Стоимость ремонтов', width=35,
               command=lambda: ReportRepairCosts(root)).pack(pady=3)
    ttk.Button(frm, text='Текущие ремонты', width=35,
               command=lambda: ReportActiveRepairs(root)).pack(pady=3)
    ttk.Button(frm, text='Производительность бригад', width=35,
               command=lambda: ReportTeamPerformance(root)).pack(pady=3)

    root.mainloop()


if __name__ == '__main__':
    main()