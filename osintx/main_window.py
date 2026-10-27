import json
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QComboBox,
 QPushButton,QProgressBar,QTableWidget,QTableWidgetItem,QTextEdit,QMessageBox,QFileDialog,QTabWidget,QListWidget,QListWidgetItem)
from osintx.worker import InvestigationWorker
from osintx.core.database import save_investigation,list_investigations,get_investigation
from osintx.core.reports import export_json,export_html

CSS = ("QWidget{background:#10141d;color:#e8edf5;font-size:13px}"
 "QLabel#Title{font-size:26px;font-weight:700;color:#65e6c2}"
 "QLineEdit,QComboBox,QTextEdit,QListWidget,QTableWidget{background:#171e2a;border:1px solid #30394a;padding:7px}"
 "QPushButton{background:#1d8b78;border:0;padding:9px;font-weight:600}"
 "QPushButton:disabled{background:#3b4655;color:#aaa}"
 "QHeaderView::section{background:#202838;padding:7px}"
 "QProgressBar::chunk{background:#1d8b78}")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OSINTX — Open Source Intelligence Workbench")
        self.resize(1080,720); self.setMinimumSize(820,560); self.setStyleSheet(CSS)
        self.current_results=[]; self.current_investigation=None; self.worker=None
        root=QWidget(); self.setCentralWidget(root); outer=QVBoxLayout(root)
        head=QHBoxLayout(); title=QLabel("OSINTX"); title.setObjectName("Title")
        head.addWidget(title); head.addWidget(QLabel("OPEN-SOURCE INTELLIGENCE WORKBENCH")); head.addStretch()
        self.status=QLabel("READY"); head.addWidget(self.status); outer.addLayout(head)
        form=QHBoxLayout(); self.kind=QComboBox(); self.kind.addItems(["Username","Email","Domain","IP address"])
        self.target=QLineEdit(); self.target.setPlaceholderText("Enter username, email, domain, or IP…")
        self.target.returnPressed.connect(self.start); self.run=QPushButton("▶ Start investigation"); self.run.clicked.connect(self.start)
        form.addWidget(self.kind); form.addWidget(self.target,4); form.addWidget(self.run); outer.addLayout(form)
        self.progress=QProgressBar(); self.progress.setRange(0,1); outer.addWidget(self.progress)
        self.tabs=QTabWidget(); outer.addWidget(self.tabs,1)
        tab=QWidget(); lay=QVBoxLayout(tab); self.table=QTableWidget(0,4)
        self.table.setHorizontalHeaderLabels(["Module","Status","Summary","Timestamp"])
        self.table.horizontalHeader().setStretchLastSection(True); self.table.setColumnWidth(0,180); self.table.setColumnWidth(2,400)
        self.table.itemSelectionChanged.connect(self.show_detail); lay.addWidget(self.table)
        row=QHBoxLayout(); self.json_btn=QPushButton("Export JSON"); self.html_btn=QPushButton("Export HTML")
        self.json_btn.clicked.connect(self.export_json_report); self.html_btn.clicked.connect(self.export_html_report)
        self.json_btn.setEnabled(False); self.html_btn.setEnabled(False); row.addWidget(self.json_btn); row.addWidget(self.html_btn); row.addStretch()
        lay.addLayout(row); self.tabs.addTab(tab,"Results")
        detail=QWidget(); dl=QVBoxLayout(detail); self.details=QTextEdit(); self.details.setReadOnly(True); dl.addWidget(self.details)
        self.tabs.addTab(detail,"Finding details")
        hist=QWidget(); hl=QVBoxLayout(hist); self.history=QListWidget(); self.history.itemDoubleClicked.connect(self.load_history)
        hl.addWidget(self.history); refresh=QPushButton("Refresh history"); refresh.clicked.connect(self.refresh_history); hl.addWidget(refresh)
        self.tabs.addTab(hist,"Local history")
        self.log=QTextEdit(); self.log.setReadOnly(True); self.log.setMaximumHeight(90); outer.addWidget(self.log)
        outer.addWidget(QLabel("Passive checks only • Verify findings manually • Use lawfully"))
        self.refresh_history()

    def logline(self,s): self.log.append(s)
    def start(self):
        target=self.target.text().strip(); kind=self.kind.currentText()
        if not target: QMessageBox.warning(self,"Missing target","Enter a target first."); return
        if self.worker and self.worker.isRunning(): return
        self.current_results=[]; self.current_investigation=None; self.table.setRowCount(0); self.details.clear()
        self.progress.setRange(0,0); self.run.setEnabled(False); self.status.setText("RUNNING")
        self.logline(f"Starting {kind}: {target}")
        self.worker=InvestigationWorker(kind,target); self.worker.progress.connect(self.logline)
        self.worker.result_ready.connect(self.add_result); self.worker.finished_all.connect(self.finish); self.worker.start()

    def add_result(self,r):
        self.current_results.append(r); row=self.table.rowCount(); self.table.insertRow(row)
        for col,val in enumerate([r.get("module",""),r.get("status",""),r.get("summary",""),r.get("timestamp","")]):
            item=QTableWidgetItem(str(val)); item.setFlags(item.flags() & ~Qt.ItemIsEditable); self.table.setItem(row,col,item)
        self.details.setPlainText(json.dumps(r,indent=2,ensure_ascii=False))

    def finish(self,results):
        self.progress.setRange(0,1); self.progress.setValue(1); self.run.setEnabled(True); self.status.setText("COMPLETE")
        try:
            ident=save_investigation(self.kind.currentText(),self.target.text().strip(),results)
            self.current_investigation={"id":ident,"target_type":self.kind.currentText(),"target":self.target.text().strip(),"results":results}
            self.logline(f"Saved local investigation #{ident}."); self.refresh_history()
            self.json_btn.setEnabled(bool(results)); self.html_btn.setEnabled(bool(results))
        except Exception as e: self.logline(f"History save failed: {e}")
        self.logline("Investigation finished.")

    def show_detail(self):
        row=self.table.currentRow()
        if 0<=row<len(self.current_results):
            self.details.setPlainText(json.dumps(self.current_results[row],indent=2,ensure_ascii=False)); self.tabs.setCurrentIndex(1)

    def refresh_history(self):
        self.history.clear()
        for rec in list_investigations():
            item=QListWidgetItem(f"#{rec['id']} [{rec['target_type']}] {rec['target']} — {rec['created_at']}")
            item.setData(Qt.UserRole,rec["id"]); self.history.addItem(item)

    def load_history(self,item):
        rec=get_investigation(item.data(Qt.UserRole))
        if not rec:return
        self.current_investigation=rec; self.current_results=rec["results"]; self.table.setRowCount(0)
        for r in self.current_results:
            row=self.table.rowCount(); self.table.insertRow(row)
            for col,val in enumerate([r.get("module",""),r.get("status",""),r.get("summary",""),r.get("timestamp","")]):
                cell=QTableWidgetItem(str(val)); cell.setFlags(cell.flags() & ~Qt.ItemIsEditable); self.table.setItem(row,col,cell)
        self.target.setText(rec["target"]); self.kind.setCurrentText(rec["target_type"])
        self.json_btn.setEnabled(bool(self.current_results)); self.html_btn.setEnabled(bool(self.current_results)); self.tabs.setCurrentIndex(0)

    def _payload(self):
        if not self.current_investigation:
            QMessageBox.information(self,"No report","Run an investigation or load history first."); return None
        return self.current_investigation

    def export_json_report(self):
        rec=self._payload()
        if rec:
            path,_=QFileDialog.getSaveFileName(self,"Export JSON","osintx-report.json","JSON (*.json)")
            if path:
                try:self.logline("Exported "+export_json(rec,path))
                except Exception as e:QMessageBox.critical(self,"Export failed",str(e))

    def export_html_report(self):
        rec=self._payload()
        if rec:
            path,_=QFileDialog.getSaveFileName(self,"Export HTML","osintx-report.html","HTML (*.html)")
            if path:
                try:self.logline("Exported "+export_html(rec,path))
                except Exception as e:QMessageBox.critical(self,"Export failed",str(e))
