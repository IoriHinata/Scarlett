"""Общий контракт узлов нейроядра."""
class BaseNode:
    def __init__(self, node_id, label, priority=5):
        self.node_id=node_id; self.label=label; self.priority=priority
        self.state="OK"; self.telemetry={}; self.enabled=True
    def get_state(self): return "OFFLINE" if not self.enabled else self.state
    def negotiate(self, request):
        if not self.enabled: return {"decision":"reject","reason":"Узел отключён","node":self.node_id}
        if request.get("risk",0) > self.priority * 10:
            return {"decision":"counter_proposal","reason":"Снизить риск или повысить приоритет","node":self.node_id}
        if request.get("threatens_archives") and self.node_id == "Node_Archives":
            return {"decision":"reject","reason":"Вето: угроза архивным капсулам","node":self.node_id}
        return {"decision":"accept","reason":"Запрос согласован","node":self.node_id}
    def update_telemetry(self, data):
        self.telemetry[data["sensor_id"]] = data
        status=data.get("status","OK").upper()
        if status in ("WARN","CRIT"): self.state=status
        elif self.state not in ("WARN","CRIT"): self.state="OK"
    def shutdown(self): self.enabled=False; self.state="OFFLINE"
    def restore(self): self.enabled=True; self.state="OK"
