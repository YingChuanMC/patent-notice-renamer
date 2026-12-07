import os
import zipfile
import xml.etree.ElementTree as ET
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import fitz  # PyMuPDF
import re

# 定义信息提取函数
def extract_info_from_xml(xml_content, pdf_content):
    root = ET.fromstring(xml_content)
    info = {
        "申请号": root.find('.//SHENQINGH').text if root.find('.//SHENQINGH') is not None else "未知",
        "证书类型": root.find('.//TONGZHISMC').text if root.find('.//TONGZHISMC') is not None else "未知",
        "专利名称": root.find('.//FAMINGMC').text if root.find('.//FAMINGMC') is not None else "未知",
        "发文日期": root.find('.//FAWENR').text if root.find('.//FAWENR') is not None else "未知",
        "申请日期": root.find('.//SHENQINGR').text if root.find('.//SHENQINGR') is not None else "未知",
        "专利权人": extract_patent_holder(pdf_content)
    }
    return info

# 从PDF内容中提取“专利权人”信息
def extract_patent_holder(pdf_content):
    try:
        doc = fitz.open(stream=pdf_content)
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            # 使用正则表达式匹配“专利权人”信息
            match = re.search(r"专利权人：\s*(.*)", text)
            if match:
                return match.group(1).strip()
    except Exception as e:
        print(f"提取专利权人信息时发生错误：{e}")
    return "未知"

# 定义处理压缩包的函数
def process_zip_files(folder_path, output_dir, filename_template):
    log_text.insert(tk.END, "开始处理...\n")
    if not os.path.exists(folder_path):
        log_text.insert(tk.END, f"错误：指定的文件夹路径不存在：{folder_path}\n")
        return

    os.makedirs(output_dir, exist_ok=True)
    processed_count = 0

    for file_name in os.listdir(folder_path):
        file_path = os.path.join(folder_path, file_name)
        if os.path.isfile(file_path) and file_path.lower().endswith('.zip'):
            try:
                with zipfile.ZipFile(file_path, 'r') as zip_file:
                    file_list = zip_file.namelist()
                    xml_files = [f for f in file_list if f.endswith('.xml')]
                    pdf_files = [f for f in file_list if f.endswith('.pdf')]

                    if not xml_files or not pdf_files:
                        log_text.insert(tk.END, f"跳过 {file_name}：未找到XML文件或PDF文件\n")
                        continue

                    xml_content = zip_file.read(xml_files[0])
                    pdf_content = zip_file.read(pdf_files[0])
                    info = extract_info_from_xml(xml_content, pdf_content)

                    new_pdf_name = filename_template.format(**info) + ".pdf"
                    final_pdf_path = os.path.join(output_dir, new_pdf_name)
                    with open(final_pdf_path, 'wb') as f:
                        f.write(pdf_content)

                    processed_count += 1
                    log_text.insert(tk.END, f"处理完成：{file_name} -> {new_pdf_name}\n")
            except Exception as e:
                log_text.insert(tk.END, f"处理 {file_name} 时发生错误：{e}\n")

    log_text.insert(tk.END, f"处理完成，共处理 {processed_count} 个文件。\n")

# 定义选择文件夹的函数
def select_folder():
    folder_path = filedialog.askdirectory()
    folder_entry.delete(0, tk.END)
    folder_entry.insert(0, folder_path)

# 定义启动处理的函数
def start_processing():
    folder_path = folder_entry.get()
    output_dir = folder_path  # 输出目录与输入目录相同
    filename_template = template_entry.get()
    if not folder_path:
        messagebox.showwarning("警告", "请选择文件夹路径！")
        return
    if not filename_template:
        messagebox.showwarning("警告", "请输入文件名模板！")
        return
    process_zip_files(folder_path, output_dir, filename_template)
    # 自动保存设置
    save_settings()

# 定义保存设置的函数
def save_settings():
    settings = {
        "folder_path": folder_entry.get(),
        "filename_template": template_entry.get()
    }
    with open("settings.txt", "w") as f:
        for key, value in settings.items():
            f.write(f"{key}:{value}\n")

# 定义加载设置的函数
def load_settings():
    try:
        with open("settings.txt", "r") as f:
            for line in f:
                line = line.strip()
                if line:  # 确保不是空行
                    parts = line.split(":")
                    if len(parts) == 2:  # 确保每行只有两个部分
                        key, value = parts
                        if key == "folder_path":
                            folder_entry.delete(0, tk.END)
                            folder_entry.insert(0, value)
                        elif key == "filename_template":
                            template_entry.delete(0, tk.END)
                            template_entry.insert(0, value)
                    else:
                        print(f"警告：设置文件中格式错误的行：{line}")
    except FileNotFoundError:
        print("未找到设置文件，将使用默认设置。")
    except Exception as e:
        print(f"加载设置时发生错误：{e}")

# 创建主窗口
root = tk.Tk()
root.title("专利证书批量重命名工具 来自：桜川川")


# 文件夹路径输入
folder_label = tk.Label(root, text="文件夹路径：")
folder_label.grid(row=0, column=0, padx=10, pady=5, sticky="e")
folder_entry = tk.Entry(root, width=70)
folder_entry.grid(row=0, column=1, padx=10, pady=5)
folder_button = tk.Button(root, text="浏览", command=select_folder)
folder_button.grid(row=0, column=2, padx=10, pady=5)

# 文件名模板输入
template_label = tk.Label(root, text="文件名模板：")
template_label.grid(row=1, column=0, padx=10, pady=5, sticky="e")
template_entry = tk.Entry(root, width=70)
template_entry.grid(row=1, column=1, padx=10, pady=5)
template_entry.insert(0, "{申请号}-{证书类型}-{专利名称}-{专利权人}")

# 一键输入按钮
button_frame = tk.Frame(root)
button_frame.grid(row=2, column=1, padx=10, pady=5)

application_button = tk.Button(button_frame, text="申请号", command=lambda: template_entry.insert(tk.END, "{申请号}"))
application_button.pack(side=tk.LEFT, padx=2, pady=2)

certificate_button = tk.Button(button_frame, text="证书类型", command=lambda: template_entry.insert(tk.END, "{证书类型}"))
certificate_button.pack(side=tk.LEFT, padx=2, pady=2)

patent_button = tk.Button(button_frame, text="专利名称", command=lambda: template_entry.insert(tk.END, "{专利名称}"))
patent_button.pack(side=tk.LEFT, padx=2, pady=2)

authorization_button = tk.Button(button_frame, text="发文日期", command=lambda: template_entry.insert(tk.END, "{发文日期}"))
authorization_button.pack(side=tk.LEFT, padx=2, pady=2)

application_date_button = tk.Button(button_frame, text="申请日期", command=lambda: template_entry.insert(tk.END, "{申请日期}"))
application_date_button.pack(side=tk.LEFT, padx=2, pady=2)

holder_button = tk.Button(button_frame, text="专利权人", command=lambda: template_entry.insert(tk.END, "{专利权人}"))
holder_button.pack(side=tk.LEFT, padx=2, pady=2)

# 自动加载设置
load_settings()

# 启动按钮
start_button = tk.Button(root, text="开始重命名", command=start_processing, width=20)
start_button.grid(row=3, column=1, padx=10, pady=10)

# 日志显示区域
log_label = tk.Label(root, text="处理日志：")
log_label.grid(row=4, column=0, padx=10, pady=5, sticky="e")
log_text = scrolledtext.ScrolledText(root, width=70, height=10)
log_text.grid(row=4, column=1, padx=10, pady=5, columnspan=2)

# 简短说明
description_label = tk.Label(root, text="说明：\n"
                                        "1. 选择包含“pdf、xml”的ZIP文件下文件夹路径。\n"
                                        "2. 输入文件名模板，使用以下占位符：\n"
                                        "   - {申请号}\n"
                                        "   - {证书类型}\n"
                                        "   - {专利名称}\n"
                                        "   - {发文日期}\n"
                                        "   - {申请日期}\n"
                                        "   - {专利权人}\n"
                                        "3. 点击开始重命名按钮，执行批量重命名操作。\n"
                                        "4. 设置将自动保存，下次启动时会自动加载。")
description_label.grid(row=5, column=0, columnspan=3, padx=10, pady=5)

# 运行主循环
root.mainloop()

