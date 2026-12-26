"""Main window: months, day picker, daily bookings and search."""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QDialog, QFileDialog, QGridLayout, QHBoxLayout, QHeaderView, QInputDialog,
    QLineEdit, QListWidget, QMainWindow, QMessageBox, QPushButton, QScrollArea,
    QSizePolicy, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)

from config import FIELD_LABELS
from database import DB, ITEM_COUNT
from dialogs import AddPersonDialog, PersonInfoDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DB()

        self.setWindowTitle("مدیریت ماه‌ها")
        self.resize(1000, 720)
        self.setLayoutDirection(Qt.RightToLeft)

        font = QFont()
        font.setPointSize(14)

        central = QWidget()
        central.setLayoutDirection(Qt.RightToLeft)
        v = QVBoxLayout()
        v.setAlignment(Qt.AlignRight)

        # Search
        h = QHBoxLayout()
        h.setAlignment(Qt.AlignRight)

        self.search_edit = QLineEdit()
        self.search_edit.setFont(font)
        self.search_edit.setFixedWidth(260)
        self.search_edit.setPlaceholderText("جستجوی نام فرد")
        self.search_edit.setLayoutDirection(Qt.RightToLeft)

        self.search_btn = QPushButton("جستجو")
        self.search_btn.setObjectName("search_btn")
        self.search_btn.setFont(font)
        self.search_btn.setFixedWidth(110)
        self.search_btn.clicked.connect(self.on_search)

        spacer_widget = QWidget()
        spacer_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        h.addWidget(self.search_btn)
        h.addWidget(self.search_edit)
        h.addWidget(spacer_widget)
        v.addLayout(h)

        # ماه‌ها
        self.months_list = QListWidget()
        self.months_list.setFont(font)
        self.months_list.setLayoutDirection(Qt.RightToLeft)
        self.months_list.itemDoubleClicked.connect(self.open_selected_month)
        v.addWidget(self.months_list)

        # دکمه‌ها
        b = QHBoxLayout()
        b.setAlignment(Qt.AlignRight)
        self.delete_month_btn = QPushButton("حذف ماه")
        self.delete_month_btn.setFont(font)
        self.delete_month_btn.clicked.connect(self.delete_selected_month)
        b.addWidget(self.delete_month_btn)

        self.add_month_btn = QPushButton("افزودن ماه")
        self.add_month_btn.setFont(font)
        self.add_month_btn.clicked.connect(self.on_add_month)

        self.open_month_btn = QPushButton("باز کردن ماه")
        self.open_month_btn.setFont(font)
        self.open_month_btn.clicked.connect(self.open_selected_month)

        self.export_btn = QPushButton("پشتیبان‌گیری (Excel)")
        self.export_btn.setFont(font)
        self.export_btn.clicked.connect(self.export_excel)

        self.import_btn = QPushButton("بازیابی بکاپ (Import Excel)")
        self.import_btn.setFont(font)
        self.import_btn.clicked.connect(self.import_excel)

        b.addWidget(self.add_month_btn)
        b.addWidget(self.open_month_btn)
        b.addWidget(self.export_btn)
        b.addWidget(self.import_btn)

        v.addLayout(b)
        central.setLayout(v)
        self.setCentralWidget(central)
        self.populate_months()

    def populate_months(self):
        self.months_list.clear()
        rows = self.db.list_months()
        for r in rows:
            self.months_list.addItem(f"{r['id']}: {r['name']}")

    def on_add_month(self):
        text, ok = QInputDialog.getText(self, "افزودن ماه", "نام ماه:")
        if ok and text.strip():
            self.db.add_month(text.strip())
            self.populate_months()

    def delete_selected_month(self):
        item = self.months_list.currentItem()
        if not item:
            QMessageBox.warning(self, "خطا", "هیچ ماهی انتخاب نشده است.")
            return
        mid = int(item.text().split(":")[0])
        reply = QMessageBox.question(self, "حذف ماه", "آیا مطمئن هستید؟", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.No:
            return
        try:
            c = self.db.conn.cursor()
            c.execute("DELETE FROM person_month WHERE month_id=?", (mid,))
            c.execute("DELETE FROM months WHERE id=?", (mid,))
            self.db.conn.commit()
            QMessageBox.information(self, "حذف", "ماه و اطلاعات آن حذف شد.")
            self.populate_months()
        except Exception as e:
            QMessageBox.warning(self, "خطا", str(e))

    def open_selected_month(self):
        item = self.months_list.currentItem()
        if not item:
            return
        month_id = int(item.text().split(":")[0])
        m = self.db.get_month(month_id)
        if not m:
            return

        # دیالوگ روزها
        dlg = QDialog(self)
        dlg.setWindowTitle(f"روزهای ماه: {m['name']}")
        dlg.setLayoutDirection(Qt.RightToLeft)
        dlg.resize(640, 420)

        grid = QGridLayout()
        for day in range(1, 32):
            btn = QPushButton(str(day))
            btn.setFixedSize(80, 48)
            # هر دکمه روز را باز می‌کند — lambdas باید مقدار روز را قفل کنند
            btn.clicked.connect(lambda _, d=day, mid=month_id, name=m['name']: self.open_day_table(mid, name, d))
            grid.addWidget(btn, (day - 1) // 7, (day - 1) % 7)
        dlg.setLayout(grid)
        dlg.exec_()

    def open_day_table(self, month_id, month_name, day):
        """پنجره روز مشخص: فقط رکوردهای month_id+day"""
        dlg = QDialog(self)
        dlg.setWindowTitle(f"{month_name} - روز {day}")
        dlg.setLayoutDirection(Qt.RightToLeft)
        dlg.resize(1200, 800)
        dlg.setModal(True)
        dlg.showMaximized()  # فول‌اسکرین پنجره روز

        layout = QVBoxLayout()
        h = QHBoxLayout()

        font = QFont()
        font.setPointSize(14)

        back_btn = QPushButton("بازگشت")
        back_btn.setFont(font)
        back_btn.clicked.connect(dlg.close)

        add_person_btn = QPushButton("افزودن فرد")
        add_person_btn.setFont(font)

        refresh_btn = QPushButton("بروزرسانی")
        refresh_btn.setFont(font)

        h.addWidget(back_btn)
        h.addWidget(add_person_btn)
        h.addWidget(refresh_btn)
        h.setAlignment(Qt.AlignRight)
        layout.addLayout(h)

        table = QTableWidget()
        table.setFont(font)
        table.setLayoutDirection(Qt.RightToLeft)
        # ستونی: pm_id(hidden), person_id(hidden), name, phone? (we use item cols) ... item1..item10
        table.setColumnCount(2 + 1 + 10)  # pm_id, person_id, name, item1..item10
        headers = ["pm_id", "person_id", "نام و نام خانوادگی"] + [f"item{i}" for i in range(1, ITEM_COUNT + 1)]
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setDefaultSectionSize(48)
        table.setEditTriggers(QTableWidget.AllEditTriggers)
        table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout.addWidget(table)
        dlg.setLayout(layout)
                
        def populate_table():
            table.blockSignals(True)
            rows = self.db.list_persons_in_day(month_id, day)

            # --- مرتب‌سازی بر اساس ستون ساعت (index 1 از labels یعنی item2) ---
            def extract_hour(row):
                try:
                    hour, _, minute = (row["item2"] or "").strip().partition(":")
                    return float(hour) + float(minute or 0) / 60
                except ValueError:
                    return -999999

            sorted_rows = sorted(rows, key=extract_hour)

            table.setRowCount(0)

            for r in sorted_rows:
                row_idx = table.rowCount()
                table.insertRow(row_idx)
                table.setItem(row_idx, 0, QTableWidgetItem(str(r["pm_id"])))
                table.setItem(row_idx, 1, QTableWidgetItem(str(r["person_id"])))
                table.setItem(row_idx, 2, QTableWidgetItem(r["name"] or ""))

                # ستون‌های items با نام واقعی
                for i in range(10):
                    val = r[f"item{i+1}"] or ""
                    table.setItem(row_idx, 3 + i, QTableWidgetItem(val))

            table.setColumnHidden(0, True)
            table.setColumnHidden(1, True)
            table.blockSignals(False)

            # تنظیم نام هدرها
            headers = ["نام و نام خانوادگی"] + FIELD_LABELS
            for col, h in enumerate(headers):
                table.setHorizontalHeaderItem(col + 2, QTableWidgetItem(h))

        def on_item_changed(item):
            try:
                row = item.row()
                pm_id = int(table.item(row, 0).text())
                person_id = int(table.item(row, 1).text())
                new_name = table.item(row, 2).text()
                # آپدیت نام در جدول persons
                self.db.update_person_name(person_id, new_name)
                # خواندن آیتم‌ها
                items = []
                for i in range(1, ITEM_COUNT + 1):
                    cell = table.item(row, 2 + i)
                    items.append(cell.text() if cell else "")
                # روز از این پنجره معلوم است (day)
                self.db.update_person_month(pm_id, items, day=day)
            except Exception as e:
                QMessageBox.warning(dlg, "خطا", str(e))

        table.itemChanged.connect(on_item_changed)

        def on_add_person():
            dlg_add = AddPersonDialog(dlg)
            if dlg_add.exec_() == QDialog.Accepted:
                name, items = dlg_add.get_data()
                if not name:
                    QMessageBox.warning(dlg, "خطا", "نام وارد نشده است")
                    return
                person_id = self.db.add_person(name)
                self.db.add_person_to_month_day(month_id, day, person_id, items)
                populate_table()

        def on_row_double_click(row_idx, col):
            pm_id = int(table.item(row_idx, 0).text())
            c = self.db.conn.cursor()
            cols = ",".join([f"item{i}" for i in range(1, ITEM_COUNT + 1)])
            c.execute(f'''
                SELECT pm.id AS pm_id, pm.day AS day, p.name AS person_name, m.name AS month_name, {cols}
                FROM person_month pm
                JOIN persons p ON p.id = pm.person_id
                JOIN months m ON m.id = pm.month_id
                WHERE pm.id=?
            ''', (pm_id,))
            data = c.fetchone()
            if data:
                PersonInfoDialog(dict(data), dlg).exec_()

        add_person_btn.clicked.connect(on_add_person)
        refresh_btn.clicked.connect(populate_table)
        table.cellDoubleClicked.connect(on_row_double_click)

        populate_table()
        dlg.exec_()

    def on_search(self):
        text = self.search_edit.text().strip()
        if not text:
            return
        rows = self.db.search_person_across_months(text)
        if not rows:
            QMessageBox.information(self, "جستجو", "نتیجه‌ای یافت نشد.")
            return

        dlg = QDialog(self)
        dlg.setWindowTitle("نتایج جستجو")
        dlg.setLayoutDirection(Qt.RightToLeft)
        dlg.resize(800, 600)
        outer = QVBoxLayout(dlg)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        results = QWidget()
        v = QVBoxLayout(results)

        for r in rows:
            msg = f"ماه: {r['month_name']} | روز: {r['day']} | نام: {r['person_name']}\n"
            for i in range(1, ITEM_COUNT + 1):
                msg += f"{i}. {r[f'item{i}'] or ''}\n"
            te = QTextEdit()
            te.setReadOnly(True)
            te.setPlainText(msg)
            te.setLayoutDirection(Qt.RightToLeft)
            te.setFixedHeight(140)
            v.addWidget(te)

        btn = QPushButton("بستن")
        btn.clicked.connect(dlg.accept)
        scroll.setWidget(results)
        outer.addWidget(scroll)
        outer.addWidget(btn, alignment=Qt.AlignCenter)
        dlg.exec_()

    def export_excel(self):
        path, _ = QFileDialog.getSaveFileName(self, "ذخیره فایل Excel", "backup.xlsx", "Excel Files (*.xlsx)")
        if not path:
            return
        try:
            self.db.export_all_to_excel(path)
            QMessageBox.information(self, "پشتیبان‌گیری", f"فایل با موفقیت ذخیره شد: {path}")
        except Exception as e:
            QMessageBox.warning(self, "خطا", str(e))

    def import_excel(self):
        path, _ = QFileDialog.getOpenFileName(self, "انتخاب فایل Excel", "", "Excel Files (*.xlsx)")
        if not path:
            return
        try:
            self.db.import_from_excel(path)
            QMessageBox.information(self, "بازیابی", "ایمپورت با موفقیت انجام شد.")
            self.populate_months()
        except Exception as e:
            QMessageBox.warning(self, "خطا", str(e))
