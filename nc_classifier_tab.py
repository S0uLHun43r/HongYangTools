import os
import shutil
import xml.etree.ElementTree as ET
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QFileDialog, QTextEdit
)
from PyQt5.QtGui import QFont

class NcClassifierTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        # 创建一个垂直布局
        layout = QVBoxLayout(self)

        # 创建一个标签
        self.label = QLabel("选择一个包含 NC 文件的文件夹，并选择 XML 文件：")
        # 设置标签的字体
        self.label.setFont(QFont("Microsoft YaHei", 11))
        # 将标签添加到布局中
        layout.addWidget(self.label)

        # 创建一个按钮，用于选择 NC 文件目录
        self.nc_button = QPushButton("📁 选择 NC 文件目录")
        # 设置按钮的字体
        self.nc_button.setFont(QFont("Microsoft YaHei", 11))
        # 连接按钮点击事件到选择 NC 文件目录的函数
        self.nc_button.clicked.connect(self.select_nc_folder)
        # 将按钮添加到布局中
        layout.addWidget(self.nc_button)

        # 创建一个按钮，用于选择 XML 文件
        self.xml_button = QPushButton("🧾 选择 XML 文件")
        # 设置按钮的字体
        self.xml_button.setFont(QFont("Microsoft YaHei", 11))
        # 连接按钮点击事件到选择 XML 文件的函数
        self.xml_button.clicked.connect(self.select_xml_file)
        # 将按钮添加到布局中
        layout.addWidget(self.xml_button)

        # 创建一个按钮，用于开始处理
        self.start_button = QPushButton("▶️ 开始处理")
        # 设置按钮的字体
        self.start_button.setFont(QFont("Microsoft YaHei", 12))
        # 连接按钮点击事件到处理所有文件的函数
        self.start_button.clicked.connect(self.process_all)
        # 将按钮添加到布局中
        layout.addWidget(self.start_button)

        # 创建一个文本编辑框，用于显示输出
        self.output = QTextEdit()
        # 设置文本编辑框的字体
        self.output.setFont(QFont("Consolas", 10))
        # 设置文本编辑框为只读
        self.output.setReadOnly(True)
        # 将文本编辑框添加到布局中
        layout.addWidget(self.output)

        # 初始化 NC 文件目录和 XML 文件路径为空字符串
        self.nc_folder = ""
        self.xml_path = ""


    def log(self, msg):
        self.output.append(msg)

    def select_nc_folder(self):
        # 弹出文件选择对话框，让用户选择包含 NC 文件的目录
        folder = QFileDialog.getExistingDirectory(self, "选择包含 NC 文件的目录")
        # 判断用户是否选择了目录
        if folder:
            # 将选择的目录赋值给类的 nc_folder 属性
            self.nc_folder = folder
            # 记录日志，显示选择的 NC 目录
            self.log(f"✅ 选择 NC 目录：{folder}")


    def select_xml_file(self):
        file, _ = QFileDialog.getOpenFileName(self, "选择 XML 文件", filter="XML Files (*.xml)")
        if file:
            self.xml_path = file
            self.log(f"✅ 选择 XML 文件：{file}")

    def process_all(self):
        # 检查是否选择了 NC 目录和 XML 文件
        if not self.nc_folder or not self.xml_path:
            # 输出日志信息并返回
            self.log("❌ 请先选择 NC 目录和 XML 文件！")
            return

        # 获取 NC 文件列表
        nc_files = [f for f in os.listdir(self.nc_folder) if f.endswith(".nc")]
        # 检查是否存在 NC 文件
        if not nc_files:
            # 输出日志信息并返回
            self.log("⚠️ 选中文件夹中未找到任何 .nc 文件")
            return

        # 创建正面和反面文件夹
        front_dir = os.path.join(self.nc_folder, "正面")
        back_dir = os.path.join(self.nc_folder, "反面")
        os.makedirs(front_dir, exist_ok=True)
        os.makedirs(back_dir, exist_ok=True)

        # 初始化变量
        thin_front_count, thin_back_exists = 0, []
        thick_front_count, thick_back_count = 0, 0
        thick_groups = {}
        skip_count = 0
        thin_moved_files = []
        thick_front_files = []
        thick_back_files = []

        # 遍历 NC 文件
        for f in nc_files:
            # 去除 .nc 后按 _ 分隔
            parts = f[:-3].split('_')
            # 检查文件格式是否正确
            if len(parts) < 4:
                # 输出日志信息并跳过该文件
                self.log(f"⚠️ 跳过格式异常的文件：{f}")
                skip_count += 1
                continue
            try:
                # 获取厚度和模型键
                thickness = float(parts[1])
                model_key = '_'.join(parts[:3])
                side = parts[-1].upper()
            except Exception:
                # 输出日志信息并跳过该文件
                self.log(f"⚠️ 跳过无法识别厚度的文件：{f}")
                skip_count += 1
                continue

            if thickness > 18:
                # 厚度大于18的文件按正反面移动到对应文件夹
                if side == 'Z':
                    shutil.move(os.path.join(self.nc_folder, f), os.path.join(front_dir, f))
                    thick_front_count += 1
                    thick_front_files.append(f)
                elif side == 'F':
                    shutil.move(os.path.join(self.nc_folder, f), os.path.join(back_dir, f))
                    thick_back_count += 1
                    thick_back_files.append(f)
            elif thickness < 10:
                shutil.move(os.path.join(self.nc_folder, f), os.path.join(front_dir, f))
                thin_front_count += 1
                thin_moved_files.append(f)
                if side == 'F':
                    thin_back_exists.append(model_key)
            else:
                # 记录 thickness 在 10~18 范围内的厚板，后续判断是否同时存在正反面
                thick_groups.setdefault(model_key, {})[side] = f

        # 处理厚板文件
        for model_key, files in thick_groups.items():
            # 检查是否存在正面和反面文件
            if 'Z' in files and 'F' in files:
                shutil.move(os.path.join(self.nc_folder, files['Z']), os.path.join(front_dir, files['Z']))
                shutil.move(os.path.join(self.nc_folder, files['F']), os.path.join(back_dir, files['F']))
                thick_front_count += 1
                thick_back_count += 1
                thick_front_files.append(files['Z'])
                thick_back_files.append(files['F'])

        # 输出薄板数量
        self.log(f"✅ 薄板正面数量：{thin_front_count}")
        # 输出薄板移动的文件
        if thin_moved_files:
            self.log("➡️ 薄板移动的文件：")
            for f in thin_moved_files:
                self.log(f"    {f}")
        # 输出存在反面文件的薄板型号
        if thin_back_exists:
            for m in thin_back_exists:
                self.log(f"⚠️ 薄板型号 {m} 存在反面文件")

        # 输出厚板数量
        self.log(f"✅ 厚板正面：{thick_front_count}，反面：{thick_back_count}")
        # 输出厚板正面文件
        if thick_front_files:
            self.log("➡️ 厚板正面文件：")
            for f in thick_front_files:
                self.log(f"    {f}")
        # 输出厚板反面文件
        if thick_back_files:
            self.log("➡️ 厚板反面文件：")
            for f in thick_back_files:
                self.log(f"    {f}")

        # 输出跳过的异常文件数
        self.log(f"🔁 跳过异常文件数：{skip_count}")

        # XML 清理
        front_files = set(os.listdir(front_dir))
        try:
            # 解析 XML 文件
            tree = ET.parse(self.xml_path)
            root = tree.getroot()
            removed = 0
            plate_id = ""
            for cycle in list(root.findall("Cycle")):
                for field in cycle.findall("Field"):
                    # 获取 Name为PlateID 字段的值
                    if field.get("Name") == "PlateID":
                        plate_id = field.get("Value")
                        if field.get("Value") in front_files:
                        # 删除 Cycle 节点
                            root.remove(cycle)
                            removed += 1
                            break
                    # # 如何Color字段的值中包含生态板或多层板，则删除并获取PlateID，移动对应文件到正面文件夹
                    # elif field.get("Name") == "Color" and ("生态板" in field.get("Value") or "多层板" in field.get("Value")):
                    #
                    #     shutil.move(os.path.join(self.nc_folder, plate_id), os.path.join(front_dir, plate_id))
                    #     self.log(f"➡️ 发现生态板和多层板：" + plate_id + ",移动至正面文件夹")
                    #     root.remove(cycle)
                    #     removed += 1
                    #     break

            # 保存清理后的 XML 文件
            xml_output = self.xml_path.replace(".xml", "_cleaned.xml")
            tree.write(xml_output, encoding="utf-8", xml_declaration=True)
            self.log(f"✅ XML 处理完成，删除节点数：{removed}")
            self.log(f"📄 新文件保存为：{xml_output}")
        except Exception as e:
            # 输出 XML 处理错误
            self.log(f"❌ XML 处理出错：{str(e)}")
