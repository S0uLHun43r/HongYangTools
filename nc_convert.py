import os
import re
import shutil
import xml.etree.ElementTree as ET
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QFileDialog, QTextEdit, QHBoxLayout, QFrame,
    QMessageBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt


class NcConvert(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NC文件转换工具")
        self.setGeometry(100, 100, 800, 600)

        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)

        # 标题
        title_label = QLabel("NC文件转换工具")
        title_label.setFont(QFont('微软雅黑', 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(separator)

        # 输入文件夹选择
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("输入文件夹:"))

        self.input_folder_edit = QTextEdit()
        self.input_folder_edit.setMaximumHeight(30)
        input_layout.addWidget(self.input_folder_edit)

        input_btn = QPushButton("浏览...")
        input_btn.clicked.connect(self.select_input_folder)
        input_layout.addWidget(input_btn)

        main_layout.addLayout(input_layout)

        # 输出文件夹选择
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("输出文件夹:"))

        self.output_folder_edit = QTextEdit()
        self.output_folder_edit.setMaximumHeight(30)
        output_layout.addWidget(self.output_folder_edit)

        output_btn = QPushButton("浏览...")
        output_btn.clicked.connect(self.select_output_folder)
        output_layout.addWidget(output_btn)

        main_layout.addLayout(output_layout)

        # 转换按钮
        convert_btn = QPushButton("开始转换")
        convert_btn.setMinimumHeight(40)
        convert_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        convert_btn.clicked.connect(self.convert_files)
        main_layout.addWidget(convert_btn)

        # 分隔线
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setFrameShadow(QFrame.Sunken)
        main_layout.addWidget(separator2)

        # 日志区域
        log_label = QLabel("转换日志:")
        main_layout.addWidget(log_label)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont('Consolas', 10))
        main_layout.addWidget(self.log_text)

        self.setLayout(main_layout)

    def select_input_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输入文件夹")
        if folder:
            self.input_folder_edit.setPlainText(folder)

    def select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if folder:
            self.output_folder_edit.setPlainText(folder)

    def convert_nc_file(self, input_content):
        """转换NC文件格式的类方法

        Args:
            input_content (str): 原始NC文件内容

        Returns:
            str: 转换后的NC文件内容
        """
        # 初始化输出内容
        output_lines = []

        # 预处理：按行处理并移除注释/特殊指令
        cleaned_lines = self._preprocess_content(input_content)

        # 主转换逻辑
        i = 0
        while i < len(cleaned_lines):
            line = cleaned_lines[i]

            # 处理文件头（保留原始G90起始结构）
            if i == 0 and line == 'G90':
                output_lines.extend([
                    "G90",
                    "M100",
                    "M67",
                    "M167",
                    "M78",
                    ""
                ])
                i += 1
                continue

            # 处理刀具指令（Txx）
            if self._is_tool_change(line):
                output_lines.append(self._format_tool_line(line))
                i += 1
                continue

            # 标准化控制指令
            line = self._standardize_commands(line)

            # 跳过机床特定指令
            if self._is_machine_specific(line):
                i += 1
                continue

            # 有效内容添加到输出
            if line or (output_lines and output_lines[-1] != ""):
                output_lines.append(line)
            i += 1

        # 添加标准结束符
        return self._add_footer(output_lines)

    def _preprocess_content(self, content):
        """预处理内容：移除注释和特殊指令"""
        cleaned = []
        for line in content.split('\n'):
            line = line.strip()
            if not self._should_skip_line(line):
                cleaned.append(line)
        return cleaned

    def _should_skip_line(self, line):
        """判断是否应该跳过该行"""
        skip_patterns = [
            r'^%@', r'^//', r'@\d+:=',
            r'WAIT\(\)', r'^M153', r'^M155',
            r'^M141', r'^M143', r'^M300'
        ]
        return any(re.search(p, line) for p in skip_patterns)

    def _is_tool_change(self, line):
        """检测是否为刀具更换指令"""
        return re.match(r'^T\d+;?$', line) is not None

    def _format_tool_line(self, line):
        """格式化刀具行"""
        # 确保刀具块前有空行
        formatted = []
        if not line.endswith(';'):
            return line
        return line.rstrip(';')

    def _standardize_commands(self, line):
        """标准化控制指令"""
        replacements = [
            (r'M3\b', 'M03'),
            (r'M5\b', 'M05'),
            (r'S\d+\.\d+M03', 'S18000.0M03'),
            (r';', '')  # 移除所有分号
        ]
        for pattern, repl in replacements:
            line = re.sub(pattern, repl, line)
        return line

    def _is_machine_specific(self, line):
        """检测是否为机床特定指令"""
        machine_cmds = [
            'G53Z0', 'M195', 'G49', 'M24',
            'G90G0G53', 'M23', 'M19', 'M21',
            'M41', 'M43', '%'
        ]
        return any(cmd in line for cmd in machine_cmds)

    def _add_footer(self, lines):
        """添加标准文件结束符"""
        if lines and lines[-1] != "":
            lines.append("")
        lines.extend(["M05", "M30"])
        return '\n'.join(lines)

    def log_message(self, message):
        """记录日志信息"""
        self.log_text.append(message)
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )

    def convert_files(self):
        """批量转换文件"""
        input_folder = self.input_folder_edit.toPlainText().strip()
        output_folder = self.output_folder_edit.toPlainText().strip()

        if not input_folder or not output_folder:
            QMessageBox.warning(self, "警告", "请指定输入和输出文件夹")
            return

        if not os.path.exists(input_folder):
            QMessageBox.critical(self, "错误", "输入文件夹不存在")
            return

        # 创建输出文件夹（如果不存在）
        os.makedirs(output_folder, exist_ok=True)

        # 获取所有.nc文件
        nc_files = [f for f in os.listdir(input_folder) if f.lower().endswith('.nc')]

        if not nc_files:
            QMessageBox.warning(self, "警告", "输入文件夹中没有找到.nc文件")
            return

        self.log_message(f"开始转换 {len(nc_files)} 个文件...")
        success_count = 0

        for filename in nc_files:
            input_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, filename)

            try:
                with open(input_path, 'r') as f:
                    input_content = f.read()

                converted_content = self.convert_nc_file(input_content)

                with open(output_path, 'w') as f:
                    f.write(converted_content)

                self.log_message(f"✅ 成功转换: {filename}")
                success_count += 1
            except Exception as e:
                self.log_message(f"❌ 转换失败 {filename}: {str(e)}")

        self.log_message(f"转换完成! 成功转换 {success_count}/{len(nc_files)} 个文件")
        QMessageBox.information(self, "完成", f"转换完成!\n成功转换 {success_count}/{len(nc_files)} 个文件")