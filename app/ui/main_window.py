from __future__ import annotations

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QTextEdit, QComboBox, QMessageBox
)
from PySide6.QtCore import Qt

from app.core.profiles import load_profile
from app.core.docx_parser import extract_plaintext_preview
from app.core.formatter import clean_docx_with_profile
from app.core.report import simple_report


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Document Cleaner")
        self.resize(1100, 700)

        self.current_docx_path: str | None = None
        self.cleaned_docx_path: str | None = None

        self.profile = load_profile("profiles/default.json")

        # --- UI
        root = QWidget()
        self.setCentralWidget(root)

        main = QHBoxLayout(root)

        left = QVBoxLayout()
        right = QVBoxLayout()
        main.addLayout(left, 1)
        main.addLayout(right, 2)

        self.lbl_file = QLabel("No file selected")
        self.lbl_file.setWordWrap(True)

        self.preset = QComboBox()
        self.preset.addItem("Default", "profiles/default.json")
        # nanti bisa tambah: tugas_kampus.json, dll

        self.btn_open = QPushButton("Open DOCX")
        self.btn_clean = QPushButton("Clean & Preview")
        self.btn_export = QPushButton("Export Cleaned DOCX")
        self.btn_export.setEnabled(False)

        left.addWidget(QLabel("Input"))
        left.addWidget(self.lbl_file)
        left.addSpacing(8)
        left.addWidget(QLabel("Preset"))
        left.addWidget(self.preset)
        left.addSpacing(8)
        left.addWidget(self.btn_open)
        left.addWidget(self.btn_clean)
        left.addWidget(self.btn_export)
        left.addStretch(1)

        self.before = QTextEdit()
        self.before.setReadOnly(True)
        self.after = QTextEdit()
        self.after.setReadOnly(True)
        self.rep = QTextEdit()
        self.rep.setReadOnly(True)

        right.addWidget(QLabel("Before (preview)"))
        right.addWidget(self.before, 3)
        right.addWidget(QLabel("After (preview)"))
        right.addWidget(self.after, 3)
        right.addWidget(QLabel("Report"))
        right.addWidget(self.rep, 2)

        # --- events
        self.btn_open.clicked.connect(self.open_docx)
        self.btn_clean.clicked.connect(self.clean_and_preview)
        self.btn_export.clicked.connect(self.export_cleaned)
        self.preset.currentIndexChanged.connect(self.on_preset_change)

    def on_preset_change(self):
        path = self.preset.currentData()
        try:
            self.profile = load_profile(path)
        except Exception as e:
            QMessageBox.critical(self, "Profile error", str(e))

    def open_docx(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open DOCX", "", "Word Document (*.docx)")
        if not path:
            return
        self.current_docx_path = path
        self.cleaned_docx_path = None
        self.btn_export.setEnabled(False)
        self.lbl_file.setText(path)
        self.before.setPlainText(extract_plaintext_preview(path))
        self.after.clear()
        self.rep.clear()

    def clean_and_preview(self):
        if not self.current_docx_path:
            QMessageBox.information(self, "No file", "Please open a DOCX file first.")
            return

        try:
            out_path = clean_docx_with_profile(self.current_docx_path, self.profile)
            self.cleaned_docx_path = out_path
            self.btn_export.setEnabled(True)

            self.after.setPlainText(extract_plaintext_preview(out_path))
            self.rep.setPlainText(simple_report(self.current_docx_path, out_path))
        except Exception as e:
            QMessageBox.critical(self, "Clean failed", str(e))

    def export_cleaned(self):
        if not self.cleaned_docx_path:
            return
        save_path, _ = QFileDialog.getSaveFileName(self, "Save Cleaned DOCX", "", "Word Document (*.docx)")
        if not save_path:
            return
        if not save_path.lower().endswith(".docx"):
            save_path += ".docx"

        # copy file
        import shutil
        shutil.copyfile(self.cleaned_docx_path, save_path)
        QMessageBox.information(self, "Saved", f"Saved to:\n{save_path}")
