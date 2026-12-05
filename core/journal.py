"""Журнал событий миссии с экспортом."""
import json
from datetime import datetime
from pathlib import Path

class MissionJournal:
    def __init__(self): self.entries = []
    def add(self, event, level="INFO"):
        item = {"timestamp": datetime.now().astimezone().isoformat(timespec="seconds"), "level": level, "event": str(event)}
        self.entries.append(item)
        return item
    def export(self, path, fmt=None):
        path = Path(path); fmt = fmt or path.suffix.lower().lstrip(".")
        path.parent.mkdir(parents=True, exist_ok=True)
        if fmt == "json": path.write_text(json.dumps(self.entries, ensure_ascii=False, indent=2), encoding="utf-8")
        else: path.write_text("\\n".join(f"[{e['timestamp']}] {e['level']}: {e['event']}" for e in self.entries), encoding="utf-8")
