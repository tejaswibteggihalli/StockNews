from datetime import datetime
from PySide6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import matplotlib.dates as mdates

class PriceChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(8, 4), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

    def plot_result(self, result):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        pairs = []
        for row in result.get("records", []):
            try:
                date = datetime.fromisoformat(row["date"].replace("Z", "+00:00"))
                close = row["close"]
                if close is not None:
                    pairs.append((date, close))
            except (ValueError, TypeError, KeyError):
                continue
        if pairs:
            dates, closes = zip(*pairs)
            ax.plot(dates, closes, linewidth=1.8)
            ax.set_title(f"{result.get('symbol', '')} closing price")
            ax.set_ylabel(f"Price ({result.get('currency', '')})")
            ax.grid(True, alpha=0.25)
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
            self.figure.autofmt_xdate()
        else:
            ax.text(0.5, 0.5, "No chart data", ha="center", va="center", transform=ax.transAxes)
        self.canvas.draw_idle()
