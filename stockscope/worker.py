from PySide6.QtCore import QThread, Signal
from stockscope.data_provider import fetch_history

class FetchWorker(QThread):
    progress = Signal(str)
    result_ready = Signal(dict)
    error_ready = Signal(str, str)
    finished_all = Signal()

    def __init__(self, symbols, period):
        super().__init__()
        self.symbols, self.period = symbols, period

    def run(self):
        for i, symbol in enumerate(self.symbols, 1):
            self.progress.emit(f"[{i}/{len(self.symbols)}] Fetching {symbol}...")
            try:
                self.result_ready.emit(fetch_history(symbol, self.period))
            except Exception as exc:
                self.error_ready.emit(symbol, f"{type(exc).__name__}: {exc}")
        self.finished_all.emit()
