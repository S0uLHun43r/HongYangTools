import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QStackedWidget, QSizePolicy
)
from PyQt5.QtGui import QFont, QIcon
import qdarktheme
from nc_classifier_tab import NcClassifierTab
from nc_convert import NcConvert

class HongYangToolBox(QWidget):
    def __init__(self):
        """
        初始化鸿扬工具箱的主窗口。
        Args:
            无
        Returns:
            无
        """
        super().__init__()
        self.setWindowTitle("鸿扬工具箱")
        self.setWindowIcon(QIcon(self.resource_path("hongyang_logo.ico")))
        self.resize(1440, 900)
        self.init_ui()

    def resource_path(self, relative_path):
        try:
            # PyInstaller 提取临时目录
            base_path = sys._MEIPASS  # PyInstaller 提取临时目录
        except Exception:
            # 如果没有异常，则使用当前工作目录的绝对路径
            base_path = os.path.abspath(".")
        # 将基本路径和相对路径连接起来
        return os.path.join(base_path, relative_path)


    def init_ui(self):
        layout = QHBoxLayout(self)

        # 左侧导航按钮区域
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(20)
        nav_layout.setContentsMargins(10, 20, 10, 10)

        self.buttons = []
        self.stack = QStackedWidget()

        # 这里添加所有功能模块
        tab_names = [
            "翻面及薄板件文件提取",
            "NC代码格式转换(暂不可用)"
            # 其他模块名称可以继续添加
        ]
        tab_widgets = [
            NcClassifierTab(),
            NcConvert()
            # 对应的组件实例
        ]

        for i, name in enumerate(tab_names):
            # 创建按钮
            btn = QPushButton(name)
            # 设置按钮大小策略
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
            # 设置按钮字体
            btn.setFont(QFont("Microsoft YaHei", 15))
            # 设置按钮为可选中状态
            btn.setCheckable(True)
            # 连接按钮点击事件到切换标签页的方法
            btn.clicked.connect(lambda _, index=i: self.switch_tab(index))
            # 将按钮添加到导航布局中
            nav_layout.addWidget(btn)
            # 将按钮添加到按钮列表中
            self.buttons.append(btn)
            # 将对应组件添加到堆叠部件中
            self.stack.addWidget(tab_widgets[i])

        # 默认选中第一个按钮
        self.buttons[0].setChecked(True)

        # 将导航布局添加到主布局中，并设置其拉伸因子为1
        layout.addLayout(nav_layout, 1)
        # 将堆叠部件添加到主布局中，并设置其拉伸因子为5
        layout.addWidget(self.stack, 5)


    def switch_tab(self, index):
        # 遍历按钮列表
        for i, btn in enumerate(self.buttons):
            # 设置按钮的选中状态，如果按钮索引等于传入的索引，则选中该按钮
            btn.setChecked(i == index)
        # 设置标签页的当前索引
        self.stack.setCurrentIndex(index)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    qdarktheme.setup_theme("auto")
    window = HongYangToolBox()
    window.show()
    sys.exit(app.exec_())
