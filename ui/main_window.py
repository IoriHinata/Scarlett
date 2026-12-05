"""Рабочая панель миссии."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from core.scarlett_core import ScarlettCore
from telemetry.parser import parse_file,parse_lines

class MainWindow:
    def __init__(self,root,config):
        self.root=root; self.window=tk.Toplevel(root); self.window.title("Scarlett — Центр управления"); self.window.geometry("1120x700")
        self.core=ScarlettCore(config); self.selected=None
        self.window.protocol("WM_DELETE_WINDOW",self.close)
        layout=ttk.Panedwindow(self.window,orient="horizontal"); layout.pack(fill="both",expand=True,padx=8,pady=8)
        left=ttk.Frame(layout,width=230); center=ttk.Frame(layout); right=ttk.Frame(layout,width=270)
        layout.add(left,weight=1); layout.add(center,weight=3); layout.add(right,weight=2)
        ttk.Label(left,text="УЗЛЫ НЕЙРОЯДРА",font=("TkDefaultFont",11,"bold")).pack()
        self.node_list=tk.Listbox(left,height=24); self.node_list.pack(fill="both",expand=True,pady=5)
        self.node_list.bind("<<ListboxSelect>>",self.select_node)
        ttk.Button(left,text="Отключить узел",command=self.disable).pack(fill="x")
        ttk.Button(left,text="Восстановить узел",command=self.restore).pack(fill="x",pady=3)
        ttk.Label(center,text="ЖУРНАЛ СКАРЛЕТТ",font=("TkDefaultFont",11,"bold")).pack()
        self.log_text=tk.Text(center,state="disabled",wrap="word"); self.log_text.pack(fill="both",expand=True,pady=5)
        actions=ttk.Frame(center); actions.pack(fill="x")
        ttk.Button(actions,text="Инициировать пробуждение",command=self.awake).pack(side="left")
        ttk.Button(actions,text="Запросить анализ",command=self.analyze).pack(side="left",padx=3)
        ttk.Button(actions,text="Сохранить журнал",command=self.export).pack(side="left",padx=3)
        ttk.Button(actions,text="Сбросить",command=self.reset).pack(side="left",padx=3)
        ttk.Label(right,text="ТЕЛЕМЕТРИЯ",font=("TkDefaultFont",11,"bold")).pack()
        self.telemetry=tk.Text(right,state="disabled",wrap="word"); self.telemetry.pack(fill="both",expand=True,pady=5)
        ttk.Button(right,text="Загрузить TXT",command=self.load_telemetry).pack(fill="x")
        ttk.Button(right,text="Ввод телеметрии",command=self.manual).pack(fill="x",pady=3)
        self.refresh()
    def refresh(self):
        self.node_list.delete(0,"end")
        for node in self.core.nodes.values(): self.node_list.insert("end",f"{node.node_id} [{node.get_state()}]")
        self.log_text.configure(state="normal"); self.log_text.delete("1.0","end")
        for e in self.core.journal.entries: self.log_text.insert("end",f"[{e['timestamp']}] {e['level']}: {e['event']}\\n")
        self.log_text.configure(state="disabled"); self.telemetry.configure(state="normal"); self.telemetry.delete("1.0","end")
        for node in self.core.nodes.values():
            for sensor,d in node.telemetry.items(): self.telemetry.insert("end",f"{node.node_id} / {sensor}: {d['value']} {d['unit']} — {d['status']}\\n")
        self.telemetry.configure(state="disabled")
    def select_node(self,event=None):
        sel=self.node_list.curselection()
        if sel: self.selected=list(self.core.nodes)[sel[0]]
    def disable(self):
        if not self.selected: messagebox.showwarning("Узел","Выбери узел в списке."); return
        self.core.nodes[self.selected].shutdown(); self.core.handle_contingency(self.selected); self.refresh()
    def restore(self):
        if self.selected: self.core.nodes[self.selected].restore(); self.core.log(f"Узел {self.selected} восстановлен."); self.refresh()
    def awake(self): self.core.awake(); self.refresh()
    def analyze(self): self.core.analyze(); self.refresh()
    def load_telemetry(self):
        path=filedialog.askopenfilename(filetypes=[("TXT","*.txt"),("Все файлы","*.*")])
        if path:
            records,errors=parse_file(path); self.core.ingest(records)
            for err in errors: self.core.log(err,"WARN")
            self.refresh()
    def manual(self):
        dialog=tk.Toplevel(self.window); dialog.title("Ручная телеметрия"); dialog.geometry("520x250")
        ttk.Label(dialog,text="Строка формата TIMESTAMP|SENSOR_ID|VALUE|UNIT|STATUS").pack(padx=8,pady=8)
        entry=ttk.Entry(dialog); entry.pack(fill="x",padx=8); entry.insert(0,"349:05:13:00:00|THERM_NOSE|480|K|WARN")
        def submit():
            records,errors=parse_lines([entry.get()]);
            if errors: messagebox.showerror("Ошибка",errors[0],parent=dialog); return
            self.core.ingest(records); dialog.destroy(); self.refresh()
        ttk.Button(dialog,text="Применить",command=submit).pack(pady=12)
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json"),("TXT","*.txt")])
        if path:
            try: self.core.journal.export(path); messagebox.showinfo("Журнал","Экспорт завершён.")
            except Exception as e: messagebox.showerror("Ошибка",str(e))
    def reset(self):
        if messagebox.askyesno("Сброс","Сбросить состояния, телеметрию и журнал?"): self.core.reset(); self.refresh()
    def close(self): self.window.destroy(); self.root.deiconify()
