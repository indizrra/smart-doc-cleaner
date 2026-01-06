from __future__ import annotations

import copy
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QTabWidget,
    QComboBox, QDoubleSpinBox, QSpinBox, QCheckBox, QPushButton, QLabel
)
from PySide6.QtGui import QFontDatabase

LINE_SPACING_OPTIONS = [1.0, 1.15, 1.5, 2.0]


class StyleDialog(QDialog):
    def __init__(self, profile: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Style")
        self.resize(520, 420)

        self._profile = copy.deepcopy(profile)

        root = QVBoxLayout(self)
        root.addWidget(QLabel("Edit document style settings. Click Save to apply."))

        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)

        self.tabs.addTab(self._build_body_tab(), "Body")
        self.tabs.addTab(self._build_heading_tab("h1", "Heading 1"), "H1")
        self.tabs.addTab(self._build_heading_tab("h2", "Heading 2"), "H2")
        self.tabs.addTab(self._build_heading_tab("h3", "Heading 3"), "H3")

        btn_row = QHBoxLayout()
        root.addLayout(btn_row)
        btn_row.addStretch(1)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_save = QPushButton("Save")
        btn_row.addWidget(self.btn_cancel)
        btn_row.addWidget(self.btn_save)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_save.clicked.connect(self._on_save)

        self._load_into_widgets()

    def get_profile(self) -> dict:
        return self._profile

    def _font_combo(self) -> QComboBox:
        cb = QComboBox()
        cb.addItems(QFontDatabase.families())
        cb.setEditable(True)
        return cb

    def _build_body_tab(self):
        w = QDialog()
        layout = QVBoxLayout(w)
        form = QFormLayout()
        layout.addLayout(form)

        self.body_font = self._font_combo()
        self.body_size = QSpinBox(); self.body_size.setRange(8, 36)

        self.body_line = QComboBox()
        for v in LINE_SPACING_OPTIONS:
            self.body_line.addItem(str(v), v)

        self.body_after = QSpinBox(); self.body_after.setRange(0, 48)

        self.body_indent = QDoubleSpinBox()
        self.body_indent.setRange(0.0, 3.0)
        self.body_indent.setSingleStep(0.25)
        self.body_indent.setDecimals(2)

        self.body_align = QComboBox()
        self.body_align.addItem("Left", "left")
        self.body_align.addItem("Justify", "justify")
        self.body_align.addItem("Center", "center")
        self.body_align.addItem("Right", "right")

        form.addRow("Body font", self.body_font)
        form.addRow("Body size (pt)", self.body_size)
        form.addRow("Line spacing", self.body_line)
        form.addRow("Space after (pt)", self.body_after)
        form.addRow("First line indent (cm)", self.body_indent)
        form.addRow("Alignment", self.body_align)

        layout.addStretch(1)
        return w

    def _build_heading_tab(self, key: str, title: str):
        w = QDialog()
        layout = QVBoxLayout(w)
        form = QFormLayout()
        layout.addLayout(form)

        font = self._font_combo()
        size = QSpinBox(); size.setRange(8, 60)
        bold = QCheckBox("Bold")
        before = QSpinBox(); before.setRange(0, 60)
        after = QSpinBox(); after.setRange(0, 60)

        setattr(self, f"{key}_font", font)
        setattr(self, f"{key}_size", size)
        setattr(self, f"{key}_bold", bold)
        setattr(self, f"{key}_before", before)
        setattr(self, f"{key}_after", after)

        form.addRow(f"{title} font", font)
        form.addRow(f"{title} size (pt)", size)
        form.addRow("", bold)
        form.addRow("Space before (pt)", before)
        form.addRow("Space after (pt)", after)

        layout.addStretch(1)
        return w

    def _load_into_widgets(self):
        body = self._profile.get("body", {})
        self.body_font.setCurrentText(body.get("font", "Times New Roman"))
        self.body_size.setValue(int(body.get("size_pt", 12)))

        self._set_combo_by_data(self.body_line, float(body.get("line_spacing", 1.5)))
        self.body_after.setValue(int(body.get("space_after_pt", 6)))
        self.body_indent.setValue(float(body.get("first_line_indent_cm", 1.0)))
        self._set_combo_by_data(self.body_align, body.get("align", "justify"))

        headings = self._profile.get("headings", {})
        for key in ["h1", "h2", "h3"]:
            h = headings.get(key, {})
            getattr(self, f"{key}_font").setCurrentText(h.get("font", "Times New Roman"))
            getattr(self, f"{key}_size").setValue(int(h.get("size_pt", 14)))
            getattr(self, f"{key}_bold").setChecked(bool(h.get("bold", True)))
            getattr(self, f"{key}_before").setValue(int(h.get("space_before_pt", 10)))
            getattr(self, f"{key}_after").setValue(int(h.get("space_after_pt", 4)))

    def _on_save(self):
        body = self._profile.setdefault("body", {})
        body["font"] = self.body_font.currentText()
        body["size_pt"] = int(self.body_size.value())
        body["line_spacing"] = float(self.body_line.currentData())
        body["space_after_pt"] = int(self.body_after.value())
        body["first_line_indent_cm"] = float(self.body_indent.value())
        body["align"] = self.body_align.currentData()

        headings = self._profile.setdefault("headings", {})
        for key in ["h1", "h2", "h3"]:
            h = headings.setdefault(key, {})
            h["font"] = getattr(self, f"{key}_font").currentText()
            h["size_pt"] = int(getattr(self, f"{key}_size").value())
            h["bold"] = bool(getattr(self, f"{key}_bold").isChecked())
            h["space_before_pt"] = int(getattr(self, f"{key}_before").value())
            h["space_after_pt"] = int(getattr(self, f"{key}_after").value())

        self.accept()

    def _set_combo_by_data(self, combo: QComboBox, value):
        for i in range(combo.count()):
            if combo.itemData(i) == value:
                combo.setCurrentIndex(i)
                return
        # fallback: keep current
