from abc import ABC, abstractmethod
from datetime import datetime, timezone

class BaseModule(ABC):
    name = "Base module"
    def result(self, status, summary, data=None):
        return {"module": self.name, "status": status, "summary": summary,
                "data": data or {}, "timestamp": datetime.now(timezone.utc).isoformat()}
    @abstractmethod
    def run(self, target): ...
