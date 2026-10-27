"""Closing-price chart widget for StockScope (Person 1)."""
from __future__ import annotations

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import QSizePolicy

BG = "#0f141b"
PANEL = "#151c26"
GRID = "#243040"
TEXT = "#9fb0c3"
LINE = "#4cc9f0"
MA20 = "#ffd166"
MA50 = "#ef476f"


class PriceChart(FigureCanvasQTAgg):
    """Draws closing prices (plus optional 20/50-day averages) from `records`."""

    def __init__(self, parent=None):
        self.figure = Figure(figsize=(6, 3), facecolor=PANEL, tight_layout=True)
        super().__init__(self.figure)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ax = self.figure.add_subplot(111)
        self.clear("Fetch a ticker to see its price history")

    def _style_axes(self):
        ax = self.ax
        ax.set_facecolor(PANEL)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.tick_params(colors=TEXT, labelsize=8)
        ax.grid(True, color=GRID, linewidth=0.6, alpha=0.7)

    def clear(self, message: str = ""):
        self.ax.clear()
        self._style_axes()
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        if message:
            self.ax.text(0.5, 0.5, message, ha="center", va="center",
                         color=TEXT, transform=self.ax.transAxes, fontsize=10)
        self.draw_idle()

    def plot_records(self, records: list[dict], symbol: str = "",
                     show_averages: bool = True):
        df = _to_frame(records)
        if df.empty:
            self.clear("No price data to chart")
            return

        self.ax.clear()
        self._style_axes()
        self.ax.plot(df["date"], df["close"], color=LINE, linewidth=1.8, label="Close")
        self.ax.fill_between(df["date"], df["close"], df["close"].min(),
                             color=LINE, alpha=0.08)

        if show_averages:
            for window, color in ((20, MA20), (50, MA50)):
                if len(df) >= window:
                    self.ax.plot(df["date"], df["close"].rolling(window).mean(),
                                 color=color, linewidth=1.1, label=f"{window}-day avg")

        if symbol:
            self.ax.set_title(symbol, color=TEXT, fontsize=10, loc="left")
        leg = self.ax.legend(loc="upper left", fontsize=8, frameon=False)
        for t in leg.get_texts():
            t.set_color(TEXT)
        self.figure.autofmt_xdate(rotation=0, ha="center")
        self.draw_idle()


def _to_frame(records: list[dict]) -> pd.DataFrame:
    """Accepts records with 'date'/'close' keys in any capitalisation."""
    if not records:
        return pd.DataFrame(columns=["date", "close"])
    df = pd.DataFrame(records)
    df.columns = [str(c).lower() for c in df.columns]
    if "date" not in df or "close" not in df:
        return pd.DataFrame(columns=["date", "close"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    return df.dropna(subset=["date", "close"]).sort_values("date").reset_index(drop=True)
