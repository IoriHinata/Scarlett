"""Узлы ковчега: специализации задаются классами для расширяемости."""
from .base_node import BaseNode

NODE_DEFS = [
 ("Node_RITEG","Энергосеть РИТЭГа",9),("Node_Thermal","Термоконтроль",8),
 ("Node_Navigation","Навигация",8),("Node_Archives","Архивные капсулы",10),
 ("Node_Engines","Двигательные камеры",6),("Node_Dampers","Магнитные демпферы",5),
 ("Node_Sail","Солнечный парус",5),("Node_Structure","Структура корпуса",9),
 ("Node_Radiation","Радиационный мониторинг",8),("Node_Drones","Дроны-фабрики",4),
 ("Node_Assembly","Сборка ОСП",4),("Node_ScarlettCore","Ядро Скарлетт",10)]

class MissionNode(BaseNode):
    """Узел с меткой назначения и собственным обработчиком телеметрии."""
    def __init__(self, node_id, label, priority=5):
        super().__init__(node_id, label, priority)
        self.last_update = None
    def update_telemetry(self, data):
        super().update_telemetry(data)
        self.last_update = data.get("timestamp")
    def negotiate(self, request):
        result = super().negotiate(request)
        result["label"] = self.label
        result["priority"] = self.priority
        return result

def create_nodes():
    return {nid: MissionNode(nid, label, priority) for nid, label, priority in NODE_DEFS}
