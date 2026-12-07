import json
import re
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox, QTextEdit
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt
import pdfplumber
import sys
import os


def resource_path(relative_path):
    """获取打包后的资源文件路径"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# 定义保存设置的文件名
SAVED_SETTINGS_FILE = "saved_settings.json"


def extract_pdf_content(pdf_path):
    """
    提取 PDF 文件中的文本内容
    :param pdf_path: PDF 文件路径
    :return: 提取的文本内容
    """
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text()
    return text


def parse_pdf_content(text):
    """
    解析 PDF 文件中的文本内容，提取关键信息
    :param text: 提取的文本内容
    :return: 解析后的信息字典
    """
    info = {}

    # 添加这行调试代码
    print("=== 提取的PDF文本内容 ===")
    print(text[:500])  # 打印前500个字符
    print("========================")

    patent_number_match = re.search(r"申请号或专利号：(\b[A-Za-z0-9.-]+\b)|"
                                            r"申请号：(\b[A-Za-z0-9.-]+\b)"
                                            , text)

    invention_name_match = re.search(r"("
                                            r"?:发明创造名称|"
                                            r"实\s用\s新\s型\s名\s称|"
                                            r"发\s明\s名\s称|"
                                            r"外\s观\s设\s计\s名\s称|"
                                            r"实用新型名称|"
                                            r"外观设计名称)[:：]\s*(.+)"
                                            , text)
    if invention_name_match:
        info['发明创造名称'] = invention_name_match.group(1).strip()

    applicant_match = re.search(r"(?:申请人或专利权人|专\s*利\s*权\s*人|申请人)[:：]\s*(.+)", text)
    if applicant_match: info['申请人或专利权人'] = applicant_match.group(1).strip()

    serial_number_match = re.search(r"发文序号[:：]\s*(\d+)", text)

    notice_type_pattern = (
        # 受理阶段
        r"专 利 申 请 受 理 通 知 书|"
        r"缴 纳 申 请 费 通 知 书|"
        r"收 费 减 缴 审 批 通 知 书|"
        # 发明专利特殊阶段
        r"发 明 专 利 申 请 初 步 审 查 合 格 通 知 书|"
        r"发 明 专 利 申 请 公 布 通 知 书|"
        r"发 明 专 利 申 请 进 入 实 质 审 查 阶 段 通 知 书|"
        # 授权阶段
        r"办 理 手 续 补 正 通 知 书|"
        r"办 理 登 记 手 续 通 知 书|"
        r"授 予 外 观 设 计 专 利 权 通 知 书|"
        r"授 予 实 用 新 型 专 利 权 通 知 书|"
        r"授 予 发 明 专 利 权 通 知 书|"
        r"检 索 报 告|"
        # 中间文件
        r"第 一 次 审 查 意 见 通 知 书|"
        r"第 二 次 审 查 意 见 通 知 书|"
        r"第 三 次 审 查 意 见 通 知 书|"
        r"补 正 通 知 书|"
        r"第 一 次 补 正 通 知 书|"
        r"第 二 次 补 正 通 知 书|"
        r"第 三 次 补 正 通 知 书|"
        r"恢 复 权 利 请 求 审 批 通 知 书|"
        r"驳 回 决 定|"
        # 非正常申请
        r"审 查 业 务 专 用 函|"
        # 授权后
        r"缴 费 通 知 书|"
        r"专 利 权 终 止 通 知 书|"
        # 其他
        r"视 为 放 弃 取 得 专 利 权 通 知 书|"
        r"视 为 撤 回 通 知 书|"
        r"视 为 未 提 出 通 知 书|"
        r"电 子 申 请 回 执|"
        # 手续办理
        r"外观设计专利权评价报告|"
        r"手 续 合 格 通 知 书|"
        # 无效宣告相关
        r"无 效 宣 告 请 求 受 理 通 知 书|"
        r"无 效 宣 告 请 求 审 查 决 定 书|"
        r"无 效 宣 告 案 件 结 案 通 知 书|"
        r"转 送 文 件 通 知 书|"
        r"无 效 宣 告 请 求 口 头 审 理 通 知 书|"
        r"复 审 、 无 效 宣 告 程 序 中 电 子 文 件 提 交 回 执|"
        # 下证书
        r"外观设计专利证书|"
        r"外 观 设 计 专 利 证 书|"
        r"实用新型专利证书|"
        r"实 用 新 型 专 利 证 书|"
        r"发明专利证书|"
        r"发 明 专 利 证 书|"
        # 其它
        r"实用新型专利权评价报告|"
        r"外观设计专利权评价报告|"
        r"批 量 著 录 项 目 变 更 审 批 通 知 书|"
        r"专 利 财 产 保 全 / 冻 结 程 序 开 始 通 知 书"

    )

    notice_type_matches = re.findall(notice_type_pattern, text, re.IGNORECASE)

    if patent_number_match:
        # 优先匹配“申请号或专利号：”，如果没有则匹配“申请号：”
        info['申请号或专利号'] = patent_number_match.group(1) or patent_number_match.group(2)
    if invention_name_match:
        info['发明创造名称'] = invention_name_match.group(1).strip()
    if applicant_match:
        # 优先匹配“申请人或专利权人：”，如果没有则匹配“申请人：”
        info['申请人或专利权人'] = applicant_match.group(1) or applicant_match.group(2)
    if notice_type_matches:
        # 清除可能的不可见字符或空格，并选择第一个匹配项
        notice_type = re.sub(r'\s+', '', notice_type_matches[0])
        info['通知书类型'] = notice_type
    if serial_number_match:
        info['发文序号'] = serial_number_match.group(1)

    return info


def generate_new_filename(info, template):
    """
    根据解析的信息生成新的文件名
    :param info: 解析后的信息字典
    :param template: 文件名模板
    :return: 新的文件名
    """
    new_filename = template.format(
        申请号或专利号=info.get('申请号或专利号', ''),
        通知书类型=info.get('通知书类型', '未知通知书类型'),
        发明创造名称=info.get('发明创造名称', '未知发明创造名称'),
        申请人或专利权人=info.get('申请人或专利权人', '') ,
        发文序号 = info.get('发文序号', '')
    )
    return new_filename


def batch_rename_files(directory, template, save_settings=False):
    """
    批量重命名目录中的 PDF 文件
    :param directory: 文件所在的目录路径
    :param template: 文件名模板
    :param save_settings: 是否保存设置
    """
    if not os.path.exists(directory):
        QMessageBox.critical(None, "错误", f"路径 {directory} 不存在，请检查路径是否正确。")
        return

    files = os.listdir(directory)
    for filename in files:
        if filename.endswith(".pdf"):
            # 构造原始文件路径
            old_file_path = os.path.join(directory, filename)

            # 提取PDF内容并解析
            text = extract_pdf_content(old_file_path)
            info = parse_pdf_content(text)

            # 根据模板生成新的文件名
            new_filename = generate_new_filename(info, template)

            # 移除文件名中的所有"."
            new_filename = new_filename.replace(".", "") + ".pdf"

            # 过滤Windows非法字符
            invalid_chars = r'\/:*?"<>|'
            new_filename = "".join(char for char in new_filename if char not in invalid_chars)

            # 构造新的文件路径
            new_file_path = os.path.join(directory, new_filename)

            # 重命名文件
            os.rename(old_file_path, new_file_path)
            print(f"文件 {filename} 已重命名为 {new_filename}")

    if save_settings:
        with open(SAVED_SETTINGS_FILE, "w") as f:
            json.dump({"last_path": directory, "last_template": template}, f)


def load_last_settings():
    """
    加载上次保存的设置（文件夹路径和文件名模板）
    :return: 字典，包含上次保存的路径和模板
    """
    if os.path.exists(SAVED_SETTINGS_FILE):
        with open(SAVED_SETTINGS_FILE, "r") as f:
            return json.load(f)
    return {"last_path": "", "last_template": ""}


class PDFRenamerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("PDF 文件批量重命名工具")
        self.setGeometry(100, 100, 550, 400)

        # 主窗口的中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(15)

        # 文件夹路径输入框
        folder_layout = QHBoxLayout()
        folder_layout.setSpacing(10)
        folder_label = QLabel("文件夹路径：")
        self.folder_entry = QLineEdit()
        self.folder_entry.setMinimumWidth(400)
        folder_layout.addWidget(folder_label)
        folder_layout.addWidget(self.folder_entry)
        folder_layout.addStretch(1)

        # 浏览按钮
        browse_button = QPushButton("浏览")
        browse_button.clicked.connect(self.select_folder)
        folder_layout.addWidget(browse_button)
        layout.addLayout(folder_layout)

        # 文件名模板输入框
        template_layout = QHBoxLayout()
        template_layout.setSpacing(10)  # 增加子布局之间的间距
        template_label = QLabel("文件名模板：")
        self.template_entry = QLineEdit()
        self.template_entry.setMinimumWidth(400)  # 设置输入框的最小宽度
        self.template_entry.setPlaceholderText("申请号或专利号-通知书类型-发明创造名称-申请人或专利权人")  # 设置默认模板
        template_layout.addWidget(template_label)
        template_layout.addWidget(self.template_entry)
        template_layout.addStretch(1)
        layout.addLayout(template_layout)

        # 文件名模板占位符按钮
        placeholder_layout = QHBoxLayout()
        placeholder_layout.setSpacing(10)  # 增加子布局之间的间距
        placeholder_buttons = [
            QPushButton("申请号或专利号"),
            QPushButton("通知书类型"),
            QPushButton("发明创造名称"),
            QPushButton("申请人或专利权人"),
            QPushButton("发文序号")
        ]
        for button in placeholder_buttons:
            button.clicked.connect(self.create_placeholder_insert_function("{" + button.text() + "}"))
            placeholder_layout.addWidget(button)
        layout.addLayout(placeholder_layout)

        # 批量重命名按钮
        rename_button = QPushButton("开始批量重命名")
        rename_button.clicked.connect(self.run_batch_rename)
        layout.addWidget(rename_button)

        # 日志区域
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setPlaceholderText("操作日志将显示在这里...")
        layout.addWidget(self.log_text)

        # 添加说明文字
        description_label = QLabel(
            "说明：\n"
            "1. 选择包含PDF文件的文件夹。\n"
            "2. 输入文件名模板，支持以下占位符：\n"
            "   - 申请号或专利号\n"
            "   - 通知书类型\n"
            "   - 发明创造名称\n"
            "   - 申请人或专利权人\n"
            "   - 发文序号\n"
            "3. 点击按钮插入占位符。\n"
            "4. 点击“开始批量重命名”按钮执行操作。\n"
            "5. 设置将自动保存。"
        )
        description_label.setWordWrap(True)  # 自动换行
        layout.addWidget(description_label)

        # 加载上次保存的设置
        last_settings = load_last_settings()
        self.folder_entry.setText(last_settings.get("last_path", ""))
        self.template_entry.setText(last_settings.get("last_template", ""))

    def select_folder(self):
        """
        打开文件夹选择对话框，并将路径填入输入框
        """
        folder_path = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder_path:
            self.folder_entry.setText(folder_path)

    def create_placeholder_insert_function(self, placeholder):
        """
        创建一个插入占位符的函数
        """
        def insert_placeholder():
            current_text = self.template_entry.text()
            cursor_position = self.template_entry.cursorPosition()
            new_text = current_text[:cursor_position] + placeholder + current_text[cursor_position:]
            self.template_entry.setText(new_text)
            self.template_entry.setCursorPosition(cursor_position + len(placeholder))
        return insert_placeholder

    def run_batch_rename(self):
        """
        运行批量重命名
        """
        directory = self.folder_entry.text()
        template = self.template_entry.text()

        if not directory:
            QMessageBox.warning(self, "警告", "请选择文件夹路径！")
            return
        if not template:
            QMessageBox.warning(self, "警告", "请输入文件名模板！")
            return

        try:
            # 运行批量重命名逻辑
            batch_rename_files(directory, template, save_settings=True)
            self.log_text.append("批量重命名完成！")
            QMessageBox.information(self, "成功", "批量重命名完成！")
        except Exception as e:
            self.log_text.append(f"发生错误：{str(e)}")
            QMessageBox.critical(self, "错误", f"发生错误：{str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PDFRenamerApp()
    window.show()
    sys.exit(app.exec())  # 修改：exec_() → exec()



