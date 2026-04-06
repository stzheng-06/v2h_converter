"""
CatalogMatrix - 竖版转横版目录转换器
PyQt6 Modern GUI Version
"""

import sys
import csv
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QSpinBox, QCheckBox, QPushButton, QTableWidget,
    QTableWidgetItem, QFileDialog, QMessageBox, QStatusBar, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont


def matrix_builder(letter_list, n_rows, column_n, with_separation=True, header_row_n=0, empty_rows_between_groups=0):
    """构建矩阵"""
    matrix = []
    for row_n in range(1, n_rows, column_n):
        for letter in letter_list:
            if letter != "":
                row = []
                for n in range(column_n):
                    row.append(f"{letter}{row_n + n + header_row_n}")
                    if with_separation:
                        row.append("")
                matrix.append(row)
            else:
                matrix.append(["" for _ in range(column_n)])

        if empty_rows_between_groups > 0 and row_n + column_n <= n_rows:
            for _ in range(empty_rows_between_groups):
                matrix.append(["" for _ in range(column_n)])

    return matrix


def write_to_csv(filename, matrix):
    """写入CSV文件"""
    with open(filename, "w", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerows(matrix)


def create_icon():
    """加载应用图标"""
    import os

    # 搜索图标文件的位置
    possible_paths = [
        os.path.join(os.path.dirname(__file__), 'v2h_logo.png'),
        os.path.join(os.path.dirname(__file__), '_internal', 'v2h_logo.png'),
    ]

    for icon_path in possible_paths:
        if os.path.exists(icon_path):
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                return pixmap

    # 如果加载失败，使用默认图标
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor("#4a90d9"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 8, 8)
    painter.setBrush(Qt.GlobalColor.white)
    font = QFont("Arial", 28, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "V2H")
    painter.end()
    return pixmap


class LetterTagButton(QPushButton):
    """字母标签按钮"""
    def __init__(self, letter, parent=None):
        super().__init__(letter, parent)
        self.setStyleSheet("""
            QPushButton {
                background-color: #e8f0fe;
                border: 1px solid #4a90d9;
                border-radius: 4px;
                padding: 4px 8px;
                color: #333;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #d4e4fc;
            }
        """)


class MatrixGeneratorThread(QThread):
    """后台生成线程"""
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, letter_list, n_rows, column_n, with_separation, header_row_n, empty_rows_between_groups):
        super().__init__()
        self.letter_list = letter_list
        self.n_rows = n_rows
        self.column_n = column_n
        self.with_separation = with_separation
        self.header_row_n = header_row_n
        self.empty_rows_between_groups = empty_rows_between_groups

    def run(self):
        try:
            matrix = matrix_builder(
                self.letter_list, self.n_rows, self.column_n,
                self.with_separation, self.header_row_n, self.empty_rows_between_groups
            )
            self.finished.emit(matrix)
        except Exception as e:
            self.error.emit(str(e))


class CatalogMatrixApp(QWidget):
    """主应用窗口"""

    def __init__(self):
        super().__init__()
        self.matrix = []
        self.letter_tags = []
        self.init_ui()
        self.load_defaults()

    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("V2H Converter - 矩阵工")
        self.setGeometry(100, 100, 900, 500)

        main_layout = QHBoxLayout()
        main_layout.setSpacing(10)
        self.setLayout(main_layout)

        # ====左侧设置栏 ====
        left_widget = QFrame()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)
        left_widget.setLayout(left_layout)
        left_widget.setFixedWidth(280)

        # 标题
        title = QLabel("目录转换器")
        title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)

        # 字母列表
        letter_frame = QFrame()
        letter_layout = QVBoxLayout()
        letter_layout.setSpacing(8)
        letter_frame.setLayout(letter_layout)

        # 字母 + 帮助按钮
        letter_header = QHBoxLayout()
        letter_header.addWidget(QLabel("字母 (最多10组)"))

        help_btn = QPushButton("?")
        help_btn.setFixedWidth(24)
        help_btn.setToolTip("输入单个字母后按回车或点击+添加\n多个字母用逗号分隔")
        help_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        letter_header.addWidget(help_btn)
        letter_layout.addLayout(letter_header)

        # 输入框 + 添加按钮
        input_layout = QHBoxLayout()
        input_layout.setSpacing(5)
        self.letter_input = QLineEdit()
        self.letter_input.setPlaceholderText("输入字母后回车添加")
        self.letter_input.setToolTip("输入单个字母后按回车或点击+添加")
        self.letter_input.returnPressed.connect(self.add_letter)
        input_layout.addWidget(self.letter_input)

        add_btn = QPushButton("+")
        add_btn.setFixedWidth(30)
        add_btn.clicked.connect(self.add_letter)
        input_layout.addWidget(add_btn)
        letter_layout.addLayout(input_layout)

        # 标签容器
        self.tag_widget = QFrame()
        self.tag_layout = QHBoxLayout()
        self.tag_layout.setSpacing(5)
        self.tag_widget.setLayout(self.tag_layout)
        letter_layout.addWidget(self.tag_widget)

        hint = QLabel("点击标签删除")
        hint.setStyleSheet("color: #888; font-size: 10px;")
        letter_layout.addWidget(hint)

        left_layout.addWidget(letter_frame)

        # 参数
        param_layout = QVBoxLayout()
        param_layout.setSpacing(8)

        # 行数
        row_layout = QHBoxLayout()
        row_layout.addWidget(QLabel("行数"))
        self.n_rows_spin = QSpinBox()
        self.n_rows_spin.setRange(1, 10000)
        self.n_rows_spin.setValue(3610)
        self.n_rows_spin.setToolTip("数据总行数，1-10000")
        row_layout.addWidget(self.n_rows_spin)
        param_layout.addLayout(row_layout)

        # 列数
        col_layout = QHBoxLayout()
        col_layout.addWidget(QLabel("列数"))
        self.column_n_spin = QSpinBox()
        self.column_n_spin.setRange(1, 100)
        self.column_n_spin.setValue(8)
        self.column_n_spin.setToolTip("每组的列数，1-100")
        col_layout.addWidget(self.column_n_spin)
        param_layout.addLayout(col_layout)

        # 表头
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("表头"))
        self.header_row_n_spin = QSpinBox()
        self.header_row_n_spin.setRange(0, 1000)
        self.header_row_n_spin.setValue(0)
        self.header_row_n_spin.setToolTip("Excel表头行数，无表头填0")
        header_layout.addWidget(self.header_row_n_spin)
        param_layout.addLayout(header_layout)

        # 前缀
        prefix_layout = QHBoxLayout()
        prefix_layout.addWidget(QLabel("前缀"))
        self.prefix_edit = QLineEdit()
        self.prefix_edit.setText("=")
        self.prefix_edit.setFixedWidth(60)
        self.prefix_edit.setToolTip("添加到字母前的字符，可为空")
        prefix_layout.addWidget(self.prefix_edit)
        param_layout.addLayout(prefix_layout)

        # 间隔行
        empty_layout = QHBoxLayout()
        empty_layout.addWidget(QLabel("间隔行"))
        self.empty_rows_spin = QSpinBox()
        self.empty_rows_spin.setRange(0, 10)
        self.empty_rows_spin.setValue(0)
        self.empty_rows_spin.setFixedWidth(60)
        self.empty_rows_spin.setToolTip("每组数据之后的空行数")
        empty_layout.addWidget(self.empty_rows_spin)
        param_layout.addLayout(empty_layout)

        # 分隔列
        self.separation_check = QCheckBox("分隔列")
        self.separation_check.setToolTip("在每列数据后添加空列")
        param_layout.addWidget(self.separation_check)

        param_frame = QFrame()
        param_frame.setLayout(param_layout)
        left_layout.addWidget(param_frame)

        # 按钮 - 同样大小
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(8)

        # 三个按钮同样大小
        btn_hbox = QHBoxLayout()
        btn_hbox.setSpacing(8)

        self.generate_btn = QPushButton("生成")
        self.generate_btn.setFixedHeight(35)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a90d9;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #3a7bc8; }
        """)
        self.generate_btn.clicked.connect(self.generate_matrix)
        btn_hbox.addWidget(self.generate_btn)

        self.copy_btn = QPushButton("复制")
        self.copy_btn.setFixedHeight(35)
        self.copy_btn.setEnabled(False)
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #e67e22;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #d35400; }
            QPushButton:disabled { background-color: #bdc3c7; }
        """)
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        btn_hbox.addWidget(self.copy_btn)

        self.export_btn = QPushButton("导出")
        self.export_btn.setFixedHeight(35)
        self.export_btn.setEnabled(False)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #218838; }
            QPushButton:disabled { background-color: #ced4da; }
        """)
        self.export_btn.clicked.connect(self.export_csv)
        btn_hbox.addWidget(self.export_btn)

        btn_layout.addLayout(btn_hbox)

        left_layout.addLayout(btn_layout)

        # ====右侧预览 ====
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(5)
        right_widget.setLayout(right_layout)

        self.preview_label = QLabel("预览")
        self.preview_label.setStyleSheet("font-weight: bold;")
        right_layout.addWidget(self.preview_label)

        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        right_layout.addWidget(self.table, 1)

        self.status_bar = QStatusBar()
        self.status_bar.showMessage("就绪")
        right_layout.addWidget(self.status_bar)

        # 添加到主布局
        main_layout.addWidget(left_widget)
        main_layout.addWidget(right_widget, 1)

    def add_letter(self):
        """添加单个字母"""
        letter = self.letter_input.text().strip()
        if not letter:
            return

        # 验证字母
        if not letter.isalpha():
            QMessageBox.warning(self, "错误", "请输入字母！")
            return

        if len(self.letter_tags) >= 10:
            QMessageBox.warning(self, "��误", "最多10组字母！")
            return

        if letter in self.letter_tags:
            return

        self.letter_tags.append(letter)
        self.letter_input.clear()
        self.update_tag_widget()

    def remove_letter(self, letter):
        """删除字母"""
        if letter in self.letter_tags:
            self.letter_tags.remove(letter)
            self.update_tag_widget()

    def update_tag_widget(self):
        """更新标签"""
        while self.tag_layout.count():
            item = self.tag_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for letter in self.letter_tags:
            btn = LetterTagButton(letter)
            btn.clicked.connect(lambda checked, l=letter: self.remove_letter(l))
            self.tag_layout.addWidget(btn)

        self.tag_layout.addStretch()

    def load_defaults(self):
        """加载默认值"""
        self.letter_tags = ["d", "c", "b"]
        self.n_rows_spin.setValue(3610)
        self.column_n_spin.setValue(8)
        self.header_row_n_spin.setValue(0)
        self.prefix_edit.setText("=")
        self.empty_rows_spin.setValue(0)
        self.separation_check.setChecked(False)
        self.update_tag_widget()

    def show_help(self):
        help_text = """帮助：

1. 字母：输入后回车或点击+添加，最多10组
2. 行数：1-10000
3. 列数：每组列数 1-100
4. 表头：表头行数，无填0
5. 前缀：可为空
6. 间隔行：组间空行数"""
        QMessageBox.information(self, "帮助", help_text)

    def generate_matrix(self):
        if not self.letter_tags:
            QMessageBox.warning(self, "错误", "请添加字母！")
            return

        letter_list = self.letter_tags.copy()
        n_rows = self.n_rows_spin.value()
        column_n = self.column_n_spin.value()

        if n_rows > 10000:
            QMessageBox.warning(self, "错误", "行数不能超过10000！")
            return
        if column_n > 100:
            QMessageBox.warning(self, "错误", "列数不能超过100！")
            return

        header_row_n = self.header_row_n_spin.value()
        with_separation = self.separation_check.isChecked()
        empty_rows = self.empty_rows_spin.value()

        prefix = self.prefix_edit.text().strip()
        if prefix:
            letter_list = [prefix + letter for letter in letter_list]

        self.status_bar.showMessage("生成中...")
        self.generate_btn.setEnabled(False)

        self.thread = MatrixGeneratorThread(
            letter_list, n_rows, column_n, with_separation, header_row_n, empty_rows
        )
        self.thread.finished.connect(self.on_generated)
        self.thread.error.connect(self.on_error)
        self.thread.start()

    def on_generated(self, matrix):
        self.matrix = matrix
        self.update_preview()
        self.generate_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)
        self.export_btn.setEnabled(True)
        total_rows = len(matrix)
        total_cols = len(matrix[0]) if matrix else 0
        self.status_bar.showMessage(f"已生成 {total_rows}x{total_cols}")

    def on_error(self, error_msg):
        self.generate_btn.setEnabled(True)
        self.status_bar.showMessage("生成失败")
        QMessageBox.critical(self, "错误", f"生成失败：{error_msg}")

    def update_preview(self):
        if not self.matrix:
            return

        num_cols = len(self.matrix[0])
        self.table.setColumnCount(num_cols)
        self.table.setHorizontalHeaderLabels([str(i+1) for i in range(num_cols)])

        display_rows = len(self.matrix)
        self.table.setRowCount(display_rows)

        for row in range(display_rows):
            for col in range(num_cols):
                item = QTableWidgetItem(self.matrix[row][col])
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)

        self.table.resizeColumnsToContents()
        total_rows = len(self.matrix)
        total_cols = len(self.matrix[0])
        self.preview_label.setText(f"预览 ({total_rows}x{total_cols})")

    def copy_to_clipboard(self):
        if not self.matrix:
            return
        try:
            lines = []
            for row in self.matrix:
                lines.append('\t'.join(str(cell) for cell in row))
            QApplication.clipboard().setText('\n'.join(lines))
            self.status_bar.showMessage(f"已复制 {len(self.matrix)} 行")
            QMessageBox.information(self, "成功", "已复制到剪贴板！")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"复制失败：{str(e)}")

    def export_csv(self):
        if not self.matrix:
            return
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出CSV", "matrix.csv", "CSV文件 (*.csv)"
            )
            if file_path:
                write_to_csv(file_path, self.matrix)
                self.status_bar.showMessage("已导出")
                QMessageBox.information(self, "成功", "导出成功！")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败：{str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    pixmap = create_icon()
    app.setWindowIcon(QIcon(pixmap))
    window = CatalogMatrixApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()