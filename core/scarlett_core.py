"""Детерминированное ядро: FSM, анализ, переговоры и contingency."""
import math
from .journal import MissionJournal
from nodes.nodes import create_nodes

class ScarlettCore:
    MODES=("Пассивный полёт","Пробуждение","Анализ","Управление","Contingency")
    def __init__(self, config=None):
        self.config=config or {}; self.nodes=create_nodes(); self.journal=MissionJournal(); self.mode=self.MODES[0]; self.awake_state=False
    def log(self,event,level="INFO"): return self.journal.add(event,level)
    def awake(self, triggers=(True,True,True), filter_hours=24):
        if not all(triggers) or filter_hours < 24:
            self.log("Триггер пробуждения не подтверждён: требуется свет/тепло/гравитация и 24-часовой фильтр.","WARN"); return False
        energy=self.negotiate_with(self.nodes["Node_RITEG"],{"action":"минимальное питание ядра","risk":10})
        if energy["decision"]!="accept": self.log("Пробуждение отменено: питание не согласовано.","CRIT"); return False
        self.awake_state=True; self.mode="Пробуждение"; self.log("Тройной триггер и 24-часовой фильтр подтверждены. Минимальное ядро запущено.")
        self.log("Диагностика: Где я? Что происходит?"); return True
    def analyze(self):
        self.mode="Анализ"
        # Формулы иллюстративны: расчёт требует измеренных r и r_s, которые пока задаются в форме.
        r=float(self.config.get("analysis_radius_m",1e9)); rs=float(self.config.get("schwarzschild_radius_m",1e6))
        ratio=1-(1.5*rs/r) if r>0 else -1
        dilation=math.sqrt(ratio) if ratio>=0 else None
        self.log(f"Анализ завершён. Оценка dτ/dt={dilation if dilation is not None else 'не определена (r ≤ 1.5 r_s)'}.")
        self.log("Гипотеза по объекту: требуется сопоставление со звездным каталогом; каталог в автономной сборке не подключён.","WARN")
        return {"d_tau_dt":dilation,"radius_m":r,"schwarzschild_radius_m":rs}
    def negotiate_with(self,node,request):
        try:
            result=node.negotiate(request); self.log(f"Переговоры {node.node_id}: {result['decision']} — {result['reason']}", "WARN" if result["decision"]!="accept" else "INFO"); return result
        except Exception as exc:
            self.log(f"Ошибка переговоров с {node.node_id}: {exc}","CRIT"); return {"decision":"reject","reason":str(exc)}
    def handle_contingency(self,node_id):
        self.mode="Contingency"; node=self.nodes.get(node_id)
        if not node: self.log(f"Неизвестный узел {node_id}","WARN"); return
        self.log(f"Потеря узла {node_id}. Запущен contingency-план.","CRIT")
        if node_id=="Node_Thermal":
            self.negotiate_with(self.nodes["Node_RITEG"],{"action":"перераспределить энергию на резервное термонаблюдение","risk":20})
            self.log("Тепловой контроль переведён на резервные датчики и сниженный энергоприоритет.","WARN")
        elif node_id=="Node_Archives": self.log("Архивный резерв нарушен: любые рискованные операции запрещены.","CRIT")
        else: self.log("Ресурсы перераспределены; операция деградирует до безопасного режима.","WARN")
    def ingest(self,records):
        for record in records:
            node=self.nodes.get(record["node_id"],self.nodes["Node_ScarlettCore"])
            if not node.enabled:
                self.log(f"Телеметрия от отключённого узла {node.node_id} получена; запись изолирована.","WARN"); continue
            node.update_telemetry(record)
            status=record["status"]
            if status in ("WARN","CRIT"):
                self.log(f"{status}: {record['sensor_id']}={record['value']} {record['unit']} ({record['timestamp']})",status)
                self.negotiate_with(node,{"action":"обработать отклонение","risk":50 if status=="CRIT" else 20,"threatens_archives":record["sensor_id"].startswith("THERM_CAPSULE") and status=="CRIT"})
                if status=="CRIT": self.handle_contingency(node.node_id)
    def reset(self):
        for node in self.nodes.values(): node.restore(); node.telemetry.clear()
        self.journal.entries.clear(); self.mode=self.MODES[0]; self.awake_state=False
