"""Устойчивый разбор телеметрии TIMESTAMP|SENSOR_ID|VALUE|UNIT|STATUS."""
from pathlib import Path

PREFIX_MAP = {
 "THERM":"Node_Thermal","RAD":"Node_Radiation","NAV":"Node_Navigation",
 "RITEG":"Node_RITEG","ARCHIVE":"Node_Archives","ENGINE":"Node_Engines",
 "DAMP":"Node_Dampers","SAIL":"Node_Sail","STRUCT":"Node_Structure",
 "DRONE":"Node_Drones","ASSEMBLY":"Node_Assembly"
}
def route_sensor(sensor_id):
    sensor=sensor_id.upper()
    for prefix,node_id in PREFIX_MAP.items():
        if sensor.startswith(prefix): return node_id
    return "Node_ScarlettCore"
def parse_lines(lines):
    records=[]; errors=[]
    for number,line in enumerate(lines,1):
        line=line.strip()
        if not line or line.startswith("#"): continue
        parts=line.split("|")
        if len(parts)!=5:
            errors.append(f"Строка {number}: ожидалось 5 полей"); continue
        timestamp,sensor,value,unit,status=parts
        try: numeric=float(value)
        except ValueError:
            errors.append(f"Строка {number}: VALUE не число"); continue
        records.append({"timestamp":timestamp,"sensor_id":sensor.strip(),"value":numeric,"unit":unit.strip(),"status":status.strip().upper(),"node_id":route_sensor(sensor.strip())})
    return records,errors
def parse_file(path):
    try: return parse_lines(Path(path).read_text(encoding="utf-8-sig").splitlines())
    except (OSError,UnicodeError) as exc: return [],[f"Не удалось прочитать файл: {exc}"]
