"""Application-wide Qt stylesheet."""

STYLE = """
/* Background and main window */
QWidget {
  background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
    stop:0 #f6f0fa, stop:1 #fff0f8);
  font-family: "Segoe UI", "Tahoma", "Arial";
}

/* Buttons */
QPushButton {
  background-color: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #7b4bb0, stop:1 #d16ba5);
  color: white;
  border: none;
  padding: 10px 14px;
  border-radius: 8px;
  min-height: 36px;
}
QPushButton:hover {
  background-color: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #6a3fa0, stop:1 #c55a98);
}
QPushButton:pressed {
  background-color: #5a337f;
}

/* Small secondary buttons (search) */
QPushButton#search_btn {
  padding: 6px 8px;
  min-height: 30px;
  min-width: 80px;
  font-size: 13px;
}

/* List widget (months) */
QListWidget {
  background: rgba(255,255,255,0.9);
  border: 1px solid rgba(120,80,140,0.25);
  padding: 6px;
  border-radius: 8px;
}
QListWidget::item {
  padding: 8px;
  margin: 2px;
}
QListWidget::item:selected {
  background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #e7d6f6, stop:1 #f6d8ec);
  color: #330033;
}

/* Table header */
QHeaderView::section {
  background-color: #6b2ea0;
  color: white;
  padding: 6px;
  border: none;
  font-weight: bold;
}

/* Table cells */
QTableWidget {
  background: rgba(255,255,255,0.95);
  gridline-color: rgba(160,120,180,0.2);
  border: 1px solid rgba(120,80,140,0.15);
  selection-background-color: #f4c5ea;
  selection-color: #2b0030;
}
QTableWidget::item {
  padding: 8px;
}

/* Dialogs */
QDialog {
  background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #fff2fb, stop:1 #fff6ff);
}

/* Scrollbars (subtle) */
QScrollBar:vertical {
  background: transparent;
  width: 10px;
}
QScrollBar::handle:vertical {
  background: rgba(120,80,140,0.4);
  border-radius: 5px;
}
"""
