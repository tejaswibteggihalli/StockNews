"""StockScope main window (Person 1).

Expected data interface (from data_provider.fetch_history):
    {"symbol", "period", "currency", "latest_close", "change", "change_pct",
     "latest_volume", "records": [{"date","open","high","low","close","volume"}],
     "fetched_at"}
"""
from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox, QPushButton,
    QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from . import data_provider
from .chart_widget import PriceChart

from .exporter import export_csv, export_json, validate_records
from .storage import add_symbol, list_symbols, remove_symbol

PERIODS = ["1W", "1M", "3M", "6M", "1Y", "5Y"]
DEFAULT_WATCHLIST = ["AAPL", "MSFT", "TCS.NS", "INFY.NS"]
CURRENCY = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"}
COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]

STYLE = """
QWidget { background:#0f141b; color:#d7e0ea; font-family:'Segoe UI','Helvetica Neue',sans-serif; font-size:13px; }
QFrame#panel { background:#151c26; border:1px solid #243040; border-radius:6px; }
QLabel#brand { font-size:20px; font-weight:700; letter-spacing:1px; color:#4cc9f0; }
QLabel#subtitle, QLabel#statLabel { color:#7d8fa3; }
QLabel#statValue { font-size:20px; font-weight:600; }
QLabel#error { color:#ff6b6b; }
QLineEdit, QComboBox { background:#0f141b; border:1px solid #2c3a4d; border-radius:4px; padding:6px 8px; }
QLineEdit:focus, QComboBox:focus { border-color:#4cc9f0; }
QPushButton { background:#1d2735; border:1px solid #2c3a4d; border-radius:4px; padding:6px 14px; }
QPushButton:hover { background:#26344a; }
QPushButton:focus { border-color:#4cc9f0; }
QPushButton#primary { background:#4cc9f0; color:#08121a; font-weight:600; border:none; }
QPushButton#primary:disabled { background:#2c3a4d; color:#7d8fa3; }
QListWidget, QTableWidget { background:#151c26; border:1px solid #243040; gridline-color:#1f2a3a; alternate-background-color:#121923; }
QListWidget::item:selected, QTableWidget::item:selected { background:#24425a; color:#ffffff; }
QHeaderView::section { background:#1d2735; color:#9fb0c3; border:none; padding:6px; }
"""


class _NumItem(QTableWidgetItem):
    """Table cell that sorts by number but shows formatted text."""

    def __init__(self, text: str, value: float):
        super().__init__(text)
        self._value = value
        self.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

    def __lt__(self, other):
        if isinstance(other, _NumItem):
            return self._value < other._value
        return super().__lt__(other)


class _FetchThread(QThread):
    succeeded = Signal(dict)
    failed = Signal(str)

    def __init__(self, symbol: str, period: str):
        super().__init__()
        self.symbol, self.period = symbol, period

    def run(self):
        try:
            self.succeeded.emit(data_provider.fetch_history(self.symbol, self.period))
        except Exception as exc:  # surface any provider error to the UI
            self.failed.emit(str(exc) or exc.__class__.__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("StockScope")
        self.resize(1200, 780)
        self.setStyleSheet(STYLE)
        self._thread: _FetchThread | None = None
        self._data: dict | None = None
        self._build_ui()
        self._load_watchlist()

    # ---------- layout ----------
    def _build_ui(self):
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(14, 12, 14, 12)

        header = QHBoxLayout()
        brand = QLabel("StockScope"); brand.setObjectName("brand")
        sub = QLabel("Market data dashboard"); sub.setObjectName("subtitle")
        header.addWidget(brand); header.addWidget(sub); header.addStretch()
        outer.addLayout(header)

        split = QSplitter(Qt.Horizontal)
        split.addWidget(self._build_watchlist())
        split.addWidget(self._build_main())
        split.setStretchFactor(1, 1)
        split.setSizes([220, 980])
        outer.addWidget(split, 1)
        self.setCentralWidget(root)
        self.statusBar().showMessage("Ready")

    def _panel(self) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame(); frame.setObjectName("panel")
        lay = QVBoxLayout(frame); lay.setContentsMargins(12, 12, 12, 12)
        return frame, lay

    def _build_watchlist(self) -> QWidget:
        frame, lay = self._panel()
        lay.addWidget(QLabel("Watchlist"))
        self.watch = QListWidget()
        self.watch.itemClicked.connect(lambda it: self._select_symbol(it.text()))
        self.watch.itemDoubleClicked.connect(lambda it: self._select_symbol(it.text(), fetch=True))
        lay.addWidget(self.watch, 1)
        row = QHBoxLayout()
        add = QPushButton("Add"); add.clicked.connect(self.add_to_watchlist)
        rem = QPushButton("Remove"); rem.clicked.connect(self.remove_from_watchlist)
        row.addWidget(add); row.addWidget(rem)
        lay.addLayout(row)
        return frame

    def _build_main(self) -> QWidget:
        wrap = QWidget()
        col = QVBoxLayout(wrap); col.setContentsMargins(0, 0, 0, 0)

        # search + stats
        top, tl = self._panel()
        row = QHBoxLayout()
        self.search = QLineEdit(); self.search.setPlaceholderText("Ticker, e.g. RELIANCE.NS")
        self.search.returnPressed.connect(self.fetch)
        self.period = QComboBox(); self.period.addItems(PERIODS); self.period.setCurrentText("1M")
        self.fetch_btn = QPushButton("Fetch"); self.fetch_btn.setObjectName("primary")
        self.fetch_btn.clicked.connect(self.fetch)
        row.addWidget(self.search, 1); row.addWidget(self.period); row.addWidget(self.fetch_btn)
        tl.addLayout(row)

        self.error = QLabel(""); self.error.setObjectName("error"); self.error.setWordWrap(True)
        self.error.hide(); tl.addWidget(self.error)

        stats = QHBoxLayout()
        self.v_price, self.v_change, self.v_volume = (self._stat(stats, n) for n in ("Price", "Change", "Volume"))
        tl.addLayout(stats)
        col.addWidget(top)

        # chart
        chart_frame, cl = self._panel()
        opts = QHBoxLayout()
        self.avg_box = QCheckBox("Show 20 / 50-day averages"); self.avg_box.setChecked(True)
        self.avg_box.toggled.connect(self._redraw_chart)
        opts.addStretch(); opts.addWidget(self.avg_box)
        cl.addLayout(opts)
        self.chart = PriceChart()
        cl.addWidget(self.chart, 1)
        col.addWidget(chart_frame, 3)

        # table
        table_frame, bl = self._panel()
        frow = QHBoxLayout()
        self.filter_text = QLineEdit(); self.filter_text.setPlaceholderText("Filter by date, e.g. 2026-10")
        self.filter_text.textChanged.connect(self._fill_table)
        self.filter_dir = QComboBox(); self.filter_dir.addItems(["All days", "Up days", "Down days"])
        self.filter_dir.currentIndexChanged.connect(self._fill_table)
        self.row_count = QLabel(""); self.row_count.setObjectName("statLabel")
        frow.addWidget(self.filter_text, 1); frow.addWidget(self.filter_dir); frow.addWidget(self.row_count)
        self.csv_btn = QPushButton("Export CSV"); self.json_btn = QPushButton("Export JSON")
        for btn, kind in ((self.csv_btn, "csv"), (self.json_btn, "json")):
            btn.setEnabled(False)
            btn.clicked.connect(lambda _=False, k=kind: self._export(k))
            frow.addWidget(btn)
        bl.addLayout(frow)
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        bl.addWidget(self.table, 1)
        col.addWidget(table_frame, 3)
        return wrap

    def _stat(self, layout: QHBoxLayout, name: str) -> QLabel:
        box = QVBoxLayout()
        label = QLabel(name); label.setObjectName("statLabel")
        value = QLabel("–"); value.setObjectName("statValue")
        box.addWidget(label); box.addWidget(value)
        layout.addLayout(box)
        return value

    # ---------- watchlist (Person 3's storage API) ----------
    def _load_watchlist(self):
        if not list_symbols():  # first launch: seed defaults
            for sym in DEFAULT_WATCHLIST:
                add_symbol(sym)
        self._refresh_watchlist()

    def _refresh_watchlist(self):
        self.watch.clear()
        self.watch.addItems(list_symbols())

    def add_to_watchlist(self):
        sym = self.search.text().strip()
        if not sym:
            self._show_error("Type a ticker in the search box, then press Add.")
            return
        if add_symbol(sym):
            self._hide_error()
            self._refresh_watchlist()
        else:
            self.statusBar().showMessage(f"{sym.upper()} is already in the watchlist", 4000)

    def remove_from_watchlist(self):
        item = self.watch.currentItem()
        if item is None:
            self._show_error("Select a ticker in the watchlist to remove it.")
            return
        remove_symbol(item.text())
        self._refresh_watchlist()

    def _select_symbol(self, symbol: str, fetch: bool = False):
        self.search.setText(symbol)
        if fetch:
            self.fetch()

    # ---------- fetching ----------
    def fetch(self):
        symbol = self.search.text().strip().upper()
        if not symbol:
            self._show_error("Enter a ticker symbol first, such as RELIANCE.NS or AAPL.")
            return
        if self._thread is not None and self._thread.isRunning():
            return
        self._hide_error()
        self.fetch_btn.setEnabled(False)
        self.statusBar().showMessage(f"Fetching {symbol}…")
        self._thread = _FetchThread(symbol, self.period.currentText())
        self._thread.succeeded.connect(self._on_data)
        self._thread.failed.connect(self._on_error)
        self._thread.finished.connect(lambda: self.fetch_btn.setEnabled(True))
        self._thread.start()

    def _on_error(self, message: str):
        sym = self.search.text().strip().upper()
        self._show_error(f"Could not load {sym}: {message}. Check the symbol (Indian stocks end in .NS or .BO) and your connection.")
        self.statusBar().showMessage("Fetch failed", 5000)

    def _on_data(self, data: dict):
        if not data or not data.get("records"):
            self._show_error(f"No data found for {data.get('symbol', 'that ticker') if data else 'that ticker'}. Check the symbol and try another period.")
            self.statusBar().showMessage("No data", 5000)
            return
        self._data = data
        cur = CURRENCY.get(str(data.get("currency", "")).upper(), "")
        self.v_price.setText(_fmt(data.get("latest_close"), cur))
        pct = data.get("change_pct")
        chg = data.get("change")
        if pct is not None:
            color = "#2ecc71" if pct >= 0 else "#ff6b6b"
            self.v_change.setText(f"{pct:+.2f}%" + (f"  ({chg:+,.2f})" if chg is not None else ""))
            self.v_change.setStyleSheet(f"color:{color};")
        else:
            self.v_change.setText("–"); self.v_change.setStyleSheet("")
        vol = data.get("latest_volume")
        self.v_volume.setText(f"{int(vol):,}" if vol is not None else "–")
        self._redraw_chart()
        self._fill_table()
        self.csv_btn.setEnabled(True); self.json_btn.setEnabled(True)
        self.statusBar().showMessage(
            f"{data.get('symbol')} · {len(data['records'])} rows · fetched {data.get('fetched_at', '')}", 8000)

    # ---------- display ----------
    def _redraw_chart(self):
        if self._data:
            self.chart.plot_records(self._data["records"], self._data.get("symbol", ""),
                                    self.avg_box.isChecked())

    def _fill_table(self, *_):
        if not self._data:
            return
        needle = self.filter_text.text().strip()
        mode = self.filter_dir.currentText()
        rows = []
        for r in self._data["records"]:
            r = {str(k).lower(): v for k, v in r.items()}
            date = str(r.get("date", ""))[:10]
            if needle and needle not in date:
                continue
            o, c = _num(r.get("open")), _num(r.get("close"))
            if mode == "Up days" and not (c >= o):
                continue
            if mode == "Down days" and not (c < o):
                continue
            rows.append((date, o, _num(r.get("high")), _num(r.get("low")), c, _num(r.get("volume"))))

        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for i, (date, o, h, l, c, v) in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(date))
            for j, val in enumerate((o, h, l, c), start=1):
                self.table.setItem(i, j, _NumItem(f"{val:,.2f}", val))
            self.table.setItem(i, 5, _NumItem(f"{int(v):,}", v))
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(0, Qt.DescendingOrder)
        self.row_count.setText(f"{len(rows)} of {len(self._data['records'])} rows")

    # ---------- export (Person 3's exporter API) ----------
    def _export(self, kind: str):
        if not self._data:
            return
        records = self._data["records"]
        ok, msg = validate_records(records)
        if not ok:
            self._show_error(f"Nothing to export: {msg}")
            return
        symbol, period = self._data.get("symbol", "stock"), self._data.get("period", "")
        default = f"{symbol}_{period}.{kind}".replace("..", ".")
        label = "CSV files (*.csv)" if kind == "csv" else "JSON files (*.json)"
        path, _ = QFileDialog.getSaveFileName(self, f"Export {kind.upper()}", default, label)
        if not path:
            return
        try:
            if kind == "csv":
                out = export_csv(symbol, records, path)
            else:
                out = export_json(symbol, records, path,
                                  meta={"period": period, "currency": self._data.get("currency", "")})
        except Exception as exc:
            self._show_error(f"Export failed: {exc}")
            return
        self._hide_error()
        self.statusBar().showMessage(f"Saved {out}", 8000)

    def _show_error(self, text: str):
        self.error.setText(text); self.error.show()

    def _hide_error(self):
        self.error.hide()


def _num(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def _fmt(value, prefix: str = "") -> str:
    return "–" if value is None else f"{prefix}{float(value):,.2f}"
