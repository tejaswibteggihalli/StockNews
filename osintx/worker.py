from PySide6.QtCore import QThread, Signal
from osintx.modules.registry import get_modules

class InvestigationWorker(QThread):
    progress = Signal(str)
    result_ready = Signal(dict)
    finished_all = Signal(list)

    def __init__(self, target_type, target):
        super().__init__()
        self.target_type, self.target = target_type, target

    def run(self):
        results = []
        modules = get_modules(self.target_type)
        for i, module in enumerate(modules, 1):
            self.progress.emit(f"[{i}/{len(modules)}] {module.name}")
            try:
                result = module.run(self.target)
            except Exception as exc:
                from datetime import datetime, timezone
                result = {"module": module.name, "status": "error",
                          "summary": f"{type(exc).__name__}: {exc}", "data": {},
                          "timestamp": datetime.now(timezone.utc).isoformat()}
            results.append(result)
            self.result_ready.emit(result)
        self.finished_all.emit(results)
