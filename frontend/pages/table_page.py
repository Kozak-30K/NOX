from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
                               QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)

from frontend.widgets.animations import Tag


def make_table(headers):
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.verticalHeader().hide()
    table.verticalHeader().setDefaultSectionSize(36)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    table.horizontalHeader().setStretchLastSection(True)
    return table


def fill(table, rows):
    """A cell given as (text, bool) is drawn as a status tag."""
    table.setRowCount(0)
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            if isinstance(value, tuple):
                table.setCellWidget(r, c, Tag(*value))
            else:
                text = "—" if value in (None, "") else str(value)
                table.setItem(r, c, QTableWidgetItem(text))


class TablePage(QWidget):

    def __init__(self, title, headers, filter_column=None, default=None):
        super().__init__()
        self.filter_column, self.default, self.rows = filter_column, default, []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(QLabel(title, objectName="page_heading"))
        controls = QHBoxLayout()
        self.search = QLineEdit(placeholderText="Search")
        self.choice = QComboBox()
        self.search.textChanged.connect(self._filter)
        self.choice.currentTextChanged.connect(self._filter)
        controls.addWidget(self.search)
        controls.addWidget(self.choice)
        controls.addStretch()
        self.choice.setVisible(filter_column is not None)
        self.search.setVisible(title != "DNS")
        layout.addLayout(controls)
        self.table = make_table(headers)
        self.note = QLabel(objectName="overview_label")
        layout.addWidget(self.table)
        layout.addWidget(self.note)

    def set_rows(self, rows):
        self.rows = rows
        fill(self.table, rows)
        if self.filter_column is not None:
            values = sorted({str(row[self.filter_column]) for row in rows})
            self.choice.clear()
            self.choice.addItems(["All"] + values)
            if self.default in values:
                self.choice.setCurrentText(self.default)
        self._filter()

    def _filter(self):
        query, choice, shown = self.search.text().lower(), self.choice.currentText(), 0
        for r, row in enumerate(self.rows):
            text = " ".join(str(v[0] if isinstance(v, tuple) else v) for v in row).lower()
            visible = query in text and (choice in ("", "All") or str(row[self.filter_column]) == choice)
            self.table.setRowHidden(r, not visible)
            shown += visible
        self.note.setText(f"{shown} of {len(self.rows)} entries")
