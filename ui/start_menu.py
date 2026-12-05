"""Форма стартовой конфигурации миссии."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
from core.mission_config import load_config, save_config
from ui.main_window import MainWindow

class StartMenu:
    def __init__(self,root):
        self.root=root; root.title("Scarlett — Миссия Парадокс"); root.geometry("620x650")
        self.config=load_config(); self.vars={}
        frame=ttk.Frame(root,padding=14); frame.pack(fill="both",expand=True)
        ttk.Label(frame,text="НЕЙРОЯДРО «СКАРЛЕТТ»",font=("TkDefaultFont",16,"bold")).pack(pady=8)
        canvas=ttk.Frame(frame); canvas.pack(fill="both",expand=True)
        fields=[("mission_name","Название миссии"),("departure","Точка отправления"),("destination","Точка назначения"),("starting_mass_kg","Стартовая масса, кг"),("hull_length_m","Длина корпуса, м"),("hull_diameter_m","Диаметр корпуса, м"),("fuel_kg","Запас топлива, кг"),("max_speed_c","Макс. скорость, c"),("acceleration_years","Разгон, лет"),("cruise_years","Пассивный полёт, лет"),("archive_capsules","Архивных капсул"),("colonist_minds","Сознаний колонистов"),("library_bytes","Объём библиотеки, байт"),("factory_drones","Дронов-фабрик"),("terraformers","Терраформеров")]
        for key,label in fields:
            row=ttk.Frame(canvas); row.pack(fill="x",pady=2)
            ttk.Label(row,text=label,width=25).pack(side="left")
            var=tk.StringVar(value=str(self.config.get(key,""))); self.vars[key]=var
            ttk.Entry(row,textvariable=var).pack(side="left",fill="x",expand=True)
        buttons=ttk.Frame(frame); buttons.pack(fill="x",pady=10)
        ttk.Button(buttons,text="Загрузить конфиг",command=self.load).pack(side="left",padx=3)
        ttk.Button(buttons,text="Сохранить конфиг",command=self.save).pack(side="left",padx=3)
        ttk.Button(buttons,text="Старт миссии",command=self.start).pack(side="right",padx=3)
    def values(self):
        data={}
        for k,v in self.vars.items():
            raw=v.get().strip()
            if k in ("mission_name","departure","destination"): data[k]=raw
            else:
                try: data[k]=float(raw) if any(c in raw.lower() for c in (".","e")) else int(raw)
                except ValueError: raise ValueError(f"Поле «{k}» должно быть числом")
        return data
    def save(self):
        try: save_config(self.values()); messagebox.showinfo("Конфиг","Конфигурация сохранена.")
        except Exception as e: messagebox.showerror("Ошибка",str(e))
    def load(self):
        path=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if path:
            try:
                data=json.loads(open(path,encoding="utf-8").read()); self.config={**self.config,**data}
                for k,v in self.vars.items(): v.set(str(self.config.get(k,"")))
            except Exception as e: messagebox.showerror("Ошибка",str(e))
    def start(self):
        try: config=self.values()
        except ValueError as e: messagebox.showerror("Проверка данных",str(e)); return
        self.root.withdraw(); MainWindow(self.root,config)
