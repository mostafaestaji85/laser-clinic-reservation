"""Dialogs for adding a booking and viewing its details."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QPushButton, QTextEdit,
    QVBoxLayout,
)

from config import FIELD_LABELS


class AddPersonDialog(QDialog):
    def __init__(self, parent=None, default_name=""):
        super().__init__(parent)
        self.setWindowTitle("افزودن فرد")
        self.resize(700, 700)
        self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout()
        form = QFormLayout()
        form.setFormAlignment(Qt.AlignRight)

        self.name_edit = QLineEdit()
        self.name_edit.setMinimumWidth(400)
        self.name_edit.setText(default_name)
        form.addRow("نام و نام خانوادگی:", self.name_edit)

        self.item_edits = []
        for label in FIELD_LABELS:
            e = QLineEdit()
            e.setPlaceholderText(label)
            e.setLayoutDirection(Qt.RightToLeft)
            form.addRow(f"{label}:", e)
            self.item_edits.append(e)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addLayout(form)
        layout.addWidget(buttons, alignment=Qt.AlignCenter)
        self.setLayout(layout)

    def get_data(self):
        return self.name_edit.text().strip(), [e.text().strip() for e in self.item_edits]


class PersonInfoDialog(QDialog):
    def __init__(self, person_data, parent=None):
        super().__init__(parent)
        title = person_data.get('person_name', 'جزئیات')
        self.setWindowTitle(f"اطلاعات: {title}")
        self.resize(600, 600)
        self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout()
        text = f"نام: {person_data.get('person_name','')}\nماه: {person_data.get('month_name','')}\nروز: {person_data.get('day','')}\n\n"

        for i in range(1, 11):
            text += f"{i}. {person_data.get(f'item{i}','')}\n"

        te = QTextEdit()
        te.setReadOnly(True)
        te.setPlainText(text)
        te.setLayoutDirection(Qt.RightToLeft)

        btn = QPushButton("بستن")
        btn.clicked.connect(self.accept)

        layout.addWidget(te)
        layout.addWidget(btn, alignment=Qt.AlignCenter)
        self.setLayout(layout)
