import sys
import pandas as pd
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QFileDialog, QComboBox, QSpinBox, QMessageBox,
    QGroupBox, QSplitter, QHeaderView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from solver import solve_assignment

def apply_light_style(app: QApplication):
    app.setStyleSheet("""
        QWidget {
            background: #f0f4f8;
            color: #1e293b;
            font-family: Segoe UI;
            font-size: 14px;
        }
        QGroupBox {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 14px;
            margin-top: 18px;
            padding: 14px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 6px;
            color: #0f172a;
            font-weight: 700;
        }
        QPushButton {
            background: #3b82f6;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 8px 16px;
        }
        QPushButton:hover { background: #2563eb; }
        QPushButton:pressed { background: #1d4ed8; }
        QComboBox, QSpinBox {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            padding: 8px 10px;
            min-height: 40px;
            min-width: 120px;
        }
        QSpinBox::up-button, QSpinBox::down-button { width: 24px; }
        QTableWidget {
            background: #ffffff;
            alternate-background-color: #f8fafc;
            gridline-color: #e2e8f0;
            selection-background-color: #3b82f6;
            selection-color: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
        }
        QHeaderView::section {
            background: #eff6ff;
            color: #0f172a;
            border: 1px solid #cbd5e1;
            padding: 8px;
            font-weight: 700;
        }
        QLabel#Title {
            color: #1e40af;
            font-size: 26px;
            font-weight: 800;
            letter-spacing: .2px;
        }
        QLabel#Result { font-size: 15px; font-weight: 700; color: #0f172a; }
        *:focus { outline: none; }
    """)

class AssignmentGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Método de Asignación – Minimización / Maximización")
        self.resize(1280, 800)
        self.setFont(QFont("Segoe UI", 12))
        apply_light_style(QApplication.instance())

        self.btn_new = QPushButton("Nueva")
        self.btn_load_xlsx = QPushButton("Cargar Excel")
        self.btn_save_xlsx = QPushButton("Guardar Excel")
        self.mode_combo = QComboBox(); self.mode_combo.addItems(["Minimizar", "Maximizar"])
        self.btn_solve = QPushButton("Resolver")
        self.btn_clear = QPushButton("Limpiar")

        self.btn_new.setShortcut("Ctrl+N")
        self.btn_load_xlsx.setShortcut("Ctrl+O")
        self.btn_save_xlsx.setShortcut("Ctrl+S")
        self.btn_solve.setShortcut("Ctrl+R")
        self.btn_clear.setShortcut("Ctrl+L")

        top = QHBoxLayout()
        top.addWidget(self.btn_new)
        top.addWidget(self.btn_load_xlsx)
        top.addWidget(self.btn_save_xlsx)
        top.addStretch(1)
        top.addWidget(QLabel("Modo:"))
        top.addWidget(self.mode_combo)
        top.addWidget(self.btn_solve)
        top.addWidget(self.btn_clear)

        cfg_box = QGroupBox("Configuración")
        cfg = QHBoxLayout(cfg_box)
        cfg.setSpacing(24)
        cfg.setContentsMargins(20, 12, 20, 12)

        self.rows_spin = QSpinBox(); self.rows_spin.setRange(1, 300); self.rows_spin.setValue(5)
        self.cols_spin = QSpinBox(); self.cols_spin.setRange(1, 300); self.cols_spin.setValue(5)

        left_widget = QWidget()
        left_widget.setStyleSheet("background: transparent;")
        left = QHBoxLayout(left_widget)
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(10)
        left.addWidget(QLabel("Filas (R):"))
        left.addWidget(self.rows_spin)

        right_widget = QWidget()
        right_widget.setStyleSheet("background: transparent;")
        right = QHBoxLayout(right_widget)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(10)
        right.addWidget(QLabel("Columnas (C):"))
        right.addWidget(self.cols_spin)

        cfg.addWidget(left_widget)
        cfg.addSpacing(40)
        cfg.addWidget(right_widget)
        cfg.addStretch(1)

        input_box = QGroupBox("Matriz (costos para MIN, beneficios para MAX)")
        self.table = QTableWidget(5, 5); self._prep_table(self.table, 46, 95, 15)
        input_layout = QVBoxLayout(input_box); input_layout.addWidget(self.table)

        result_box = QGroupBox("Resultado")
        self.result_label = QLabel("—"); self.result_label.setObjectName("Result"); self.result_label.setWordWrap(True)
        self.assign_table = QTableWidget(5, 5); self._prep_table(self.assign_table, 46, 95, 15)

        res_layout = QVBoxLayout(result_box)
        res_layout.addWidget(self.result_label)
        res_layout.addWidget(QLabel("Matriz de asignación (1 = asignado)"))
        res_layout.addWidget(self.assign_table)

        split = QSplitter(); split.setOrientation(Qt.Horizontal)
        split.addWidget(input_box); split.addWidget(result_box); split.setSizes([760, 520])

        root = QVBoxLayout(self)
        title = QLabel("Método de Asignación  Minimización / Maximización")
        title.setObjectName("Title"); title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("margin: 10px 0 6px 0;")
        root.addWidget(title)
        root.addLayout(top)
        root.addWidget(cfg_box)
        root.addWidget(split)

        self.btn_new.clicked.connect(self.new_matrix)
        self.btn_load_xlsx.clicked.connect(self.load_excel)
        self.btn_save_xlsx.clicked.connect(self.save_excel)
        self.btn_solve.clicked.connect(self.solve)
        self.btn_clear.clicked.connect(self.clear_assign)
        self.rows_spin.valueChanged.connect(self.update_matrix_size)
        self.cols_spin.valueChanged.connect(self.update_matrix_size)

        self.new_matrix()

    def _prep_table(self, tbl: QTableWidget, row_h=42, col_w=90, font_size=14):
        tbl.setAlternatingRowColors(True)
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl.verticalHeader().setDefaultSectionSize(row_h)
        tbl.horizontalHeader().setDefaultSectionSize(col_w)
        tbl.setFont(QFont("Segoe UI", font_size))

    def _refresh_headers(self):
        r, c = self.table.rowCount(), self.table.columnCount()
        self.table.setHorizontalHeaderLabels([f"C{j+1}" for j in range(c)])
        self.table.setVerticalHeaderLabels([f"R{i+1}" for i in range(r)])
        self.assign_table.setHorizontalHeaderLabels([f"C{j+1}" for j in range(c)])
        self.assign_table.setVerticalHeaderLabels([f"R{i+1}" for i in range(r)])

    def _reset_assign_table(self):
        r, c = self.assign_table.rowCount(), self.assign_table.columnCount()
        for i in range(r):
            for j in range(c):
                it = self.assign_table.item(i, j)
                if not it:
                    it = QTableWidgetItem("0")
                    it.setTextAlignment(Qt.AlignCenter)
                    self.assign_table.setItem(i, j, it)
                it.setText("0")
                it.setTextAlignment(Qt.AlignCenter)
                it.setBackground(Qt.white)

    def new_matrix(self):
        r = self.rows_spin.value(); c = self.cols_spin.value()
        self.table.setRowCount(r); self.table.setColumnCount(c)
        for i in range(r):
            for j in range(c):
                it = QTableWidgetItem("0"); it.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j, it)
        self.assign_table.setRowCount(r); self.assign_table.setColumnCount(c)
        self._reset_assign_table(); self._refresh_headers(); self.result_label.setText("—")

    def update_matrix_size(self):
        r = self.rows_spin.value(); c = self.cols_spin.value()
        self.table.setRowCount(r); self.table.setColumnCount(c)
        self.assign_table.setRowCount(r); self.assign_table.setColumnCount(c)
        self._reset_assign_table(); self._refresh_headers()

    def clear_assign(self):
        self._reset_assign_table(); self.result_label.setText("—")

    def load_excel(self):
        path, _ = QFileDialog.getOpenFileName(self, "Cargar Excel", "", "Excel (*.xlsx)")
        if not path: return
        try:
            df = pd.read_excel(path, header=None)
            matrix = df.fillna(0).values.tolist()
            r, c = len(matrix), len(matrix[0])
            self.rows_spin.setValue(r); self.cols_spin.setValue(c)
            self.table.setRowCount(r); self.table.setColumnCount(c)
            for i in range(r):
                for j in range(c):
                    val = str(matrix[i][j])
                    it = QTableWidgetItem(val); it.setTextAlignment(Qt.AlignCenter)
                    self.table.setItem(i, j, it)
            self._refresh_headers()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo leer el Excel:\n{e}")

    def save_excel(self):
        path, _ = QFileDialog.getSaveFileName(self, "Guardar Excel", "resultado.xlsx", "Excel (*.xlsx)")
        if not path: return
        try:
            M = self.get_matrix(); df_matrix = pd.DataFrame(M)
            r, c = self.assign_table.rowCount(), self.assign_table.columnCount()
            assign_data = []
            for i in range(r):
                row = []
                for j in range(c):
                    row.append(self.assign_table.item(i, j).text() if self.assign_table.item(i, j) else "0")
                assign_data.append(row)
            df_assign = pd.DataFrame(assign_data)
            with pd.ExcelWriter(path, engine="openpyxl") as writer:
                df_matrix.to_excel(writer, sheet_name="Matriz", index=False, header=False)
                df_assign.to_excel(writer, sheet_name="Asignación", index=False, header=False)
                pd.DataFrame([[self.result_label.text()]]).to_excel(writer, sheet_name="Resultado", index=False, header=False)
            QMessageBox.information(self, "Listo", f"Archivo guardado en:\n{path}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo guardar el Excel:\n{e}")

    def get_matrix(self):
        r, c = self.table.rowCount(), self.table.columnCount()
        M = []
        for i in range(r):
            row = []
            for j in range(c):
                it = self.table.item(i, j)
                try:
                    row.append(float(it.text()) if it else 0.0)
                except:
                    row.append(0.0)
                self.table.item(i, j).setTextAlignment(Qt.AlignCenter)
            M.append(row)
        return M

    def solve(self):
        M = self.get_matrix()
        mode = "min" if self.mode_combo.currentText().startswith("Min") else "max"
        res = solve_assignment(M, mode=mode)
        r, c = self.table.rowCount(), self.table.columnCount()
        self.assign_table.setRowCount(r); self.assign_table.setColumnCount(c)
        self._refresh_headers(); self._reset_assign_table()
        for (i, j, _) in res["assignment"]:
            if i < r and j < c:
                self.assign_table.item(i, j).setText("1")
                self.assign_table.item(i, j).setBackground(QColor("#86efac"))
        objective = res["objective"]
        goal = "Costo mínimo" if mode == "min" else "Beneficio máximo"
        pares = [(i+1, j+1) for (i, j, _) in res["assignment"]]
        self.result_label.setText(f"{goal}:  <b>{objective}</b>  |  Asignaciones: <b>{pares}</b>")

def main():
    app = QApplication(sys.argv)
    w = AssignmentGUI()
    w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
