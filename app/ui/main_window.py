from __future__ import annotations

import shutil
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QTextEdit, QComboBox, QMessageBox
)

from app.core.profiles import load_profile, save_profile
from app.core.formatter import clean_docx_with_profile
from app.core.report import simple_report
from app.ui.style_dialog import StyleDialog

# HTML preview with ML labels
from app.core.preview_html import build_preview_html


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Document Cleaner")
        self.resize(1100, 720)

        self.current_docx_path: str | None = None
        self.cleaned_docx_path: str | None = None

        # Presets (Custom only shown if exists; added automatically after saving)
        self.presets = [
            ("Default", "profiles/default.json"),
            ("Custom", "profiles/custom.json"),
        ]

        self.profile_path = "profiles/default.json"
        self.profile = load_profile(self.profile_path)

        # -------- UI --------
        root = QWidget()
        self.setCentralWidget(root)
        main = QHBoxLayout(root)

        # Left panel
        left = QVBoxLayout()
        main.addLayout(left, 1)

        left.addWidget(QLabel("Input"))

        self.lbl_file = QLabel("No file selected")
        self.lbl_file.setWordWrap(True)
        left.addWidget(self.lbl_file)

        left.addSpacing(8)
        left.addWidget(QLabel("Preset"))

        self.preset = QComboBox()
        for name, path in self.presets:
            if path == "profiles/custom.json":
                try:
                    load_profile(path)
                    self.preset.addItem(name, path)
                except Exception:
                    # custom not available yet
                    continue
            else:
                self.preset.addItem(name, path)

        left.addWidget(self.preset)
        left.addSpacing(8)

        self.btn_open = QPushButton("Open DOCX")
        self.btn_style = QPushButton("Edit Style…")
        self.btn_clean = QPushButton("Clean & Preview")
        self.btn_export = QPushButton("Export Cleaned DOCX")
        self.btn_export.setEnabled(False)

        left.addWidget(self.btn_open)
        left.addWidget(self.btn_style)
        left.addWidget(self.btn_clean)
        left.addWidget(self.btn_export)
        left.addStretch(1)

        # Right panel
        right = QVBoxLayout()
        main.addLayout(right, 2)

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

        # -------- events --------
        self.btn_open.clicked.connect(self.open_docx)
        self.btn_style.clicked.connect(self.open_style_editor)
        self.btn_clean.clicked.connect(self.clean_and_preview)
        self.btn_export.clicked.connect(self.export_cleaned)
        self.preset.currentIndexChanged.connect(self.on_preset_change)

    # -------- handlers --------
    def on_preset_change(self):
        path = self.preset.currentData()
        try:
            self.profile = load_profile(path)
            self.profile_path = path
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

        # ML-labeled HTML preview
        try:
            self.before.setHtml(build_preview_html(path))
        except Exception as e:
            # fallback simple message
            self.before.setPlainText(f"Preview failed:\n{e}")

        self.after.clear()
        self.rep.clear()

    def open_style_editor(self):
        dlg = StyleDialog(self.profile, self)
        if dlg.exec():  # user clicked Save
            self.profile = dlg.get_profile()

            # Save as Custom profile
            try:
                save_profile("profiles/custom.json", self.profile)
            except Exception as e:
                QMessageBox.critical(self, "Save failed", str(e))
                return

            # Ensure Custom exists in preset dropdown
            custom_path = "profiles/custom.json"
            has_custom = any(self.preset.itemData(i) == custom_path for i in range(self.preset.count()))
            if not has_custom:
                self.preset.addItem("Custom", custom_path)

            # Auto select Custom
            for i in range(self.preset.count()):
                if self.preset.itemData(i) == custom_path:
                    self.preset.setCurrentIndex(i)
                    break

            QMessageBox.information(self, "Saved", "Custom style saved to profiles/custom.json")

    def clean_and_preview(self):
        if not self.current_docx_path:
            QMessageBox.information(self, "No file", "Please open a DOCX file first.")
            return

        try:
            out_path = clean_docx_with_profile(self.current_docx_path, self.profile)
            self.cleaned_docx_path = out_path
            self.btn_export.setEnabled(True)

            # ML-labeled HTML preview (after cleaning)
            try:
                self.after.setHtml(build_preview_html(out_path))
            except Exception as e:
                self.after.setPlainText(f"Preview failed:\n{e}")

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

        try:
            shutil.copyfile(self.cleaned_docx_path, save_path)
            QMessageBox.information(self, "Saved", f"Saved to:\n{save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Export failed", str(e))
