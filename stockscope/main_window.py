import json
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem, QTextEdit,
    QMessageBox, QFileDialog, QProgressBar, QSplitter, QListWidget,
    QListWidgetItem, QTabWidget
)
from stockscope.worker import FetchWorker
from stockscope.storage import load_watchlist, save_watchlist
from stockscope.exporter import export_csv
from stockscope.chart_widget import PriceChart

STYLE = (
    "QWidget{background:#10141d;color:#e8edf5;font-size:13px}"
    "QLabel#Title{font-size:26px;font-weight:700;color:#65e6c2}"
    "QLabel#Muted{color:#aab5c7}"
    "QLineEdit,QComboBox,QTextEdit,QListWidget,QTableWidget{background:#171e2a;border:1px solid #30394a;border-radius:6px;padding:7px}"
    "QPushButton{background:#1d8b78;border:0;border-radius:6px;padding:9px 14px;font-weight:600}"
    "QPushButton:hover{background:#27a58f}"
    "QPushButton:disabled{background:#3b4655;color:#aaa}"
    "QHeaderView::section{background:#202838;padding:7px;border:0}"
    "QTabWidget::pane{border:1px solid #30394a}"
    "QTabBar::tab{background:#171e2a;padding:9px 14px}"
    "QTabBar::tab:selected{background:#286b60}"
    "QProgressBar{border:1px solid #30394a;border-radius:5px;text-align:center}"
    "QProgressBar::chunk{background:#1d8b78;border-radius:4px}"
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("StockScope — Stock Market Scraper")
        self.resize(1180, 780)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(STYLE)
        self.results = {}
        self.worker = None
        self.watchlist = load_watchlist()

        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(20, 16, 20, 16)
        header = QHBoxLayout()
        title = QLabel("STOCKSCOPE"); title.setObjectName("Title")
        tagline = QLabel("MARKET DATA  •  WATCHLIST  •  PRICE HISTORY"); tagline.setObjectName("Muted")
        self.status = QLabel("READY")
        header.addWidget(title); header.addWidget(tagline); header.addStretch(); header.addWidget(self.status)
        outer.addLayout(header)

        search = QHBoxLayout()
        self.symbol_input = QLineEdit()
        self.symbol_input.setPlaceholderText("Tickers separated by commas: AAPL, RELIANCE.NS, TCS.NS")
        self.symbol_input.returnPressed.connect(self.fetch)
        self.period = QComboBox(); self.period.addItems(["1D", "5D", "1M", "3M", "6M", "1Y", "5Y"])
        self.period.setCurrentText("1M")
        self.fetch_button = QPushButton("Fetch prices"); self.fetch_button.clicked.connect(self.fetch)
        search.addWidget(self.symbol_input, 4); search.addWidget(self.period); search.addWidget(self.fetch_button)
        outer.addLayout(search)
        self.progress = QProgressBar(); self.progress.setRange(0, 1); outer.addWidget(self.progress)

        splitter = QSplitter(Qt.Horizontal)
        left = QWidget(); left_layout = QVBoxLayout(left)
        left_layout.addWidget(QLabel("WATCHLIST"))
        self.watchlist_widget = QListWidget()
        self.watchlist_widget.itemDoubleClicked.connect(self.fetch_watchlist_item)
        left_layout.addWidget(self.watchlist_widget, 1)
        buttons = QHBoxLayout()
        add = QPushButton("Add"); remove = QPushButton("Remove")
        add.clicked.connect(self.add_watchlist); remove.clicked.connect(self.remove_watchlist)
        buttons.addWidget(add); buttons.addWidget(remove); left_layout.addLayout(buttons)
        fetch_watch = QPushButton("Fetch watchlist"); fetch_watch.clicked.connect(self.fetch_watchlist)
        left_layout.addWidget(fetch_watch)
        splitter.addWidget(left)

        right = QWidget(); right_layout = QVBoxLayout(right)
        self.tabs = QTabWidget(); right_layout.addWidget(self.tabs)
        overview = QWidget(); overview_layout = QVBoxLayout(overview)
        self.summary = QLabel("Fetch a ticker to view its latest available data.")
        self.summary.setWordWrap(True); overview_layout.addWidget(self.summary)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Date/time", "Open", "High", "Low", "Close", "Volume"])
        self.table.horizontalHeader().setStretchLastSection(True)
        overview_layout.addWidget(self.table, 1)
        export = QPushButton("Export displayed ticker to CSV"); export.clicked.connect(self.export_selected)
        overview_layout.addWidget(export)
        self.tabs.addTab(overview, "Price history")
        chart_page = QWidget(); chart_layout = QVBoxLayout(chart_page)
        self.chart = PriceChart(); chart_layout.addWidget(self.chart)
        self.tabs.addTab(chart_page, "Chart")
        self.raw = QTextEdit(); self.raw.setReadOnly(True); self.tabs.addTab(self.raw, "Raw data")
        splitter.addWidget(right); splitter.setSizes([230, 900])
        outer.addWidget(splitter, 1)

        self.log = QTextEdit(); self.log.setReadOnly(True); self.log.setMaximumHeight(85)
        self.log.setPlaceholderText("Activity log…"); outer.addWidget(self.log)
        note = QLabel("Educational market-data viewer • Data may be delayed • Not investment advice")
        note.setObjectName("Muted"); outer.addWidget(note)
        self.refresh_watchlist()

    def log_line(self, message):
        self.log.append(message)

    def refresh_watchlist(self):
        self.watchlist_widget.clear()
        for symbol in self.watchlist:
            self.watchlist_widget.addItem(QListWidgetItem(symbol))

    def add_watchlist(self):
        symbols = [x.strip().upper() for x in self.symbol_input.text().split(",") if x.strip()]
        if not symbols:
            QMessageBox.information(self, "Ticker required", "Enter a ticker first."); return
        self.watchlist = sorted(set(self.watchlist + symbols))
        save_watchlist(self.watchlist); self.refresh_watchlist()

    def remove_watchlist(self):
        item = self.watchlist_widget.currentItem()
        if not item: return
        self.watchlist = [x for x in self.watchlist if x != item.text()]
        save_watchlist(self.watchlist); self.refresh_watchlist()

    def fetch_watchlist_item(self, item):
        self.symbol_input.setText(item.text()); self.fetch()

    def fetch_watchlist(self):
        self.symbol_input.setText(", ".join(self.watchlist)); self.fetch()

    def fetch(self):
        symbols = list(dict.fromkeys(x.strip().upper() for x in self.symbol_input.text().split(",") if x.strip()))
        if not symbols:
            QMessageBox.warning(self, "Missing ticker", "Enter one or more ticker symbols."); return
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "Busy", "A fetch is already running."); return
        self.results = {}; self.table.setRowCount(0); self.raw.clear()
        self.summary.setText("Fetching market data…")
        self.progress.setRange(0, 0); self.fetch_button.setEnabled(False); self.status.setText("FETCHING")
        self.log_line(f"Fetching {', '.join(symbols)} for {self.period.currentText()}.")
        self.worker = FetchWorker(symbols, self.period.currentText())
        self.worker.progress.connect(self.log_line)
        self.worker.result_ready.connect(self.show_result)
        self.worker.error_ready.connect(self.show_error)
        self.worker.finished_all.connect(self.fetch_finished)
        self.worker.start()

    def show_result(self, result):
        symbol = result["symbol"]; self.results[symbol] = result
        change, pct = result.get("change"), result.get("change_pct")
        change_text = "n/a" if change is None else f"{change:+.3f} ({pct:+.2f}%)"
        self.summary.setText(
            f"{symbol} | Latest available close: {result.get('latest_close')} {result.get('currency','')} "
            f"| Previous-bar change: {change_text} | Volume: {result.get('latest_volume')} "
            f"| Fetched: {result.get('fetched_at')}"
        )
        self.table.setRowCount(0)
        for data in reversed(result.get("records", [])):
            row = self.table.rowCount(); self.table.insertRow(row)
            vals = [data.get("date"), data.get("open"), data.get("high"),
                    data.get("low"), data.get("close"), data.get("volume")]
            for col, value in enumerate(vals):
                cell = QTableWidgetItem("" if value is None else str(value))
                cell.setFlags(cell.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, col, cell)
        self.chart.plot_result(result)
        self.raw.setPlainText(json.dumps(result, indent=2, ensure_ascii=False))
        self.log_line(f"Loaded {len(result.get('records', []))} rows for {symbol}.")

    def show_error(self, symbol, message):
        self.log_line(f"ERROR {symbol}: {message}")
        self.summary.setText(f"Could not fetch {symbol}: {message}")

    def fetch_finished(self):
        self.progress.setRange(0, 1); self.progress.setValue(1)
        self.fetch_button.setEnabled(True); self.status.setText("READY")
        self.log_line("Fetch job finished.")

    def export_selected(self):
        if not self.results:
            QMessageBox.information(self, "No data", "Fetch a ticker first."); return
        symbol = list(self.results)[-1]
        path, _ = QFileDialog.getSaveFileName(self, "Export CSV", f"{symbol}-history.csv", "CSV files (*.csv)")
        if path:
            try: self.log_line("Exported " + export_csv(self.results[symbol], path))
            except Exception as exc: QMessageBox.critical(self, "Export failed", str(exc))
