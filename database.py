"""SQLite storage and Excel backup/restore."""
import os
import shutil
import sqlite3
import sys

import xlsxwriter

from config import APP_DATA_DIR, DB_NAME

ITEM_COUNT = 10
ITEM_COLUMNS = [f"item{i}" for i in range(1, ITEM_COUNT + 1)]


class DB:
    def __init__(self):
        appdata = os.getenv("APPDATA") or os.getcwd()
        self.folder = os.path.join(appdata, APP_DATA_DIR)
        if not os.path.exists(self.folder):
            os.makedirs(self.folder)

        self.db_path = os.path.join(self.folder, DB_NAME)
        if not os.path.exists(self.db_path):
            if getattr(sys, 'frozen', False):
                bundle_dir = sys._MEIPASS
            else:
                bundle_dir = os.path.dirname(os.path.abspath(__file__))
            src_db = os.path.join(bundle_dir, DB_NAME)
            if os.path.exists(src_db):
                shutil.copy(src_db, self.db_path)

        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db()
        self._ensure_day_column()

    def _init_db(self):
        c = self.conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS months (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )''')

        # ستون‌های item1..item10
        fields = ",".join([f"item{i} TEXT" for i in range(1, ITEM_COUNT + 1)])

        # ستون day اضافه نشده در نسخه‌های قدیمی — با _ensure_day_column رسیدگی می‌کنیم
        c.execute(f'''CREATE TABLE IF NOT EXISTS person_month (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month_id INTEGER NOT NULL,
            day INTEGER DEFAULT 0,
            person_id INTEGER NOT NULL,
            {fields},
            UNIQUE(month_id, day, person_id)
        )''')

        self.conn.commit()

    def _ensure_day_column(self):
        """اگر ستون day وجود نداشت اضافه کن (مهاجرت پایگاه‌داده)"""
        c = self.conn.cursor()
        c.execute("PRAGMA table_info(person_month)")
        cols = [r["name"] for r in c.fetchall()]
        if "day" not in cols:
            c.execute("ALTER TABLE person_month ADD COLUMN day INTEGER DEFAULT 0")
            self.conn.commit()

    def add_month(self, name):
        try:
            c = self.conn.cursor()
            c.execute("INSERT INTO months(name) VALUES(?)", (name.strip(),))
            self.conn.commit()
            return c.lastrowid
        except sqlite3.IntegrityError:
            return None

    def list_months(self):
        c = self.conn.cursor()
        c.execute("SELECT id, name FROM months ORDER BY id")
        return c.fetchall()

    def get_month(self, month_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM months WHERE id=?", (month_id,))
        return c.fetchone()

    def add_person(self, name):
        c = self.conn.cursor()
        c.execute("INSERT INTO persons(name) VALUES(?)", (name.strip(),))
        self.conn.commit()
        return c.lastrowid

    def update_person_name(self, person_id, name):
        c = self.conn.cursor()
        c.execute("UPDATE persons SET name=? WHERE id=?", (name.strip(), person_id))
        self.conn.commit()

    def add_person_to_month_day(self, month_id, day, person_id, items):
        """افزودن (یا آپدیت اگر ترکیب month+day+person تکراری است)"""
        c = self.conn.cursor()
        placeholders = ",".join(["?"] * ITEM_COUNT)
        columns = ",".join([f'item{i}' for i in range(1, ITEM_COUNT + 1)])
        try:
            c.execute(
                f"INSERT INTO person_month (month_id, day, person_id, {columns}) VALUES (?, ?, ?, {placeholders})",
                (month_id, day, person_id, *items)
            )
            self.conn.commit()
            return c.lastrowid
        except sqlite3.IntegrityError:
            assign = ",".join([f"item{i}=?" for i in range(1, ITEM_COUNT + 1)])
            c.execute(f"UPDATE person_month SET {assign} WHERE month_id=? AND day=? AND person_id=?",
                      (*items, month_id, day, person_id))
            self.conn.commit()
            c.execute("SELECT id FROM person_month WHERE month_id=? AND day=? AND person_id=?", (month_id, day, person_id))
            r = c.fetchone()
            return r["id"] if r else None
        except Exception:
            return None

    def list_persons_in_month(self, month_id):
        """همان لیست قدیمی: تمام افراد مربوط به آن ماه (برای سازگاری)"""
        c = self.conn.cursor()
        cols = ",".join([f'pm.item{i}' for i in range(1, ITEM_COUNT + 1)])
        c.execute(f'''
            SELECT pm.id AS pm_id, pm.day AS day, p.id AS person_id, p.name, {cols}
            FROM person_month pm 
            JOIN persons p ON p.id = pm.person_id
            WHERE pm.month_id=?
            ORDER BY pm.day, p.name
        ''', (month_id,))
        return c.fetchall()

    def list_persons_in_day(self, month_id, day):
        """فقط ردیف‌هایی که برای month_id و day مشخص ثبت شده‌اند"""
        c = self.conn.cursor()
        cols = ",".join([f'pm.item{i}' for i in range(1, ITEM_COUNT + 1)])
        c.execute(f'''
            SELECT pm.id AS pm_id, pm.day AS day, p.id AS person_id, p.name, {cols}
            FROM person_month pm 
            JOIN persons p ON p.id = pm.person_id
            WHERE pm.month_id=? AND pm.day=?
            ORDER BY pm.id
        ''', (month_id, day))
        return c.fetchall()

    def update_person_month(self, pm_id, items, day=None):
        """آپدیت سلول‌های item1..item10 و در صورت نیاز روز را نیز تغییر می‌دهیم"""
        c = self.conn.cursor()
        assign = ",".join([f'item{i}=?' for i in range(1, ITEM_COUNT + 1)])
        params = list(items)
        sql = f"UPDATE person_month SET {assign}"
        if day is not None:
            sql += ", day=?"
            params.append(day)
        sql += " WHERE id=?"
        params.append(pm_id)
        c.execute(sql, tuple(params))
        self.conn.commit()

    def delete_person_month(self, pm_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM person_month WHERE id=?", (pm_id,))
        self.conn.commit()

    def search_person_across_months(self, name):
        c = self.conn.cursor()
        pattern = f"%{name}%"
        cols = ",".join([f'pm.item{i}' for i in range(1, ITEM_COUNT + 1)])
        c.execute(f'''
            SELECT m.name AS month_name, pm.day AS day, p.name AS person_name, pm.id AS pm_id, {cols}
            FROM person_month pm
            JOIN months m ON m.id = pm.month_id
            JOIN persons p ON p.id = pm.person_id
            WHERE p.name LIKE ? COLLATE NOCASE
            ORDER BY m.id, pm.day
        ''', (pattern,))
        return c.fetchall()

    # ----- Export / Import (Excel) -----
    def export_all_to_excel(self, path="backup.xlsx"):
        c = self.conn.cursor()
        columns = ", ".join(ITEM_COLUMNS)
        c.execute(f'''
            SELECT m.name AS Month, pm.day AS Day, p.name AS Person, {columns}
            FROM person_month pm
            JOIN months m ON m.id = pm.month_id
            JOIN persons p ON p.id = pm.person_id
            ORDER BY m.id, pm.day, pm.id
        ''')
        rows = c.fetchall()

        wb = xlsxwriter.Workbook(path)
        ws = wb.add_worksheet("Data")
        ws.write_row(0, 0, ["Month", "Day", "Person"] + ITEM_COLUMNS)
        for ridx, row in enumerate(rows, start=1):
            for cidx, value in enumerate(row):
                # write_string keeps text such as "=..." or phone numbers as-is
                if isinstance(value, str):
                    ws.write_string(ridx, cidx, value)
                else:
                    ws.write(ridx, cidx, value)
        wb.close()

    def import_from_excel(self, path):
        """Replace all data with the backup. Nothing changes if any row fails."""
        import pandas as pd

        df = pd.read_excel(path, dtype=str, keep_default_na=False)
        required = ["Month", "Day", "Person"] + ITEM_COLUMNS
        if not all(col in df.columns for col in required):
            raise ValueError("فایل باید ستون‌های Month, Day, Person و item1..item10 را داشته باشد.")

        columns = ", ".join(ITEM_COLUMNS)
        marks = ", ".join(["?"] * ITEM_COUNT)
        month_ids, person_ids, used = {}, {}, set()

        with self.conn:  # one transaction
            c = self.conn.cursor()
            c.execute("DELETE FROM person_month")
            c.execute("DELETE FROM persons")
            c.execute("DELETE FROM months")

            for _, row in df.iterrows():
                month, name = row["Month"], row["Person"]
                day = int(float(row["Day"] or 0))
                if month not in month_ids:
                    c.execute("INSERT INTO months(name) VALUES(?)", (month,))
                    month_ids[month] = c.lastrowid
                month_id = month_ids[month]

                # Two bookings with the same name on the same day must both survive.
                person_id = person_ids.get(name)
                if person_id is None or (month_id, day, person_id) in used:
                    c.execute("INSERT INTO persons(name) VALUES(?)", (name,))
                    person_id = person_ids[name] = c.lastrowid
                used.add((month_id, day, person_id))

                c.execute(
                    f"INSERT INTO person_month (month_id, day, person_id, {columns}) "
                    f"VALUES (?, ?, ?, {marks})",
                    (month_id, day, person_id, *[row[col] for col in ITEM_COLUMNS]),
                )
