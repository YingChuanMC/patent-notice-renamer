import os

from send2trash import send2trash

# 定义目标文件夹路径
folder_path = r"D:\下载"

# 遍历目标文件夹
for root, dirs, files in os.walk(folder_path):
    # 遍历文件
    for file in files:
        # 判断文件扩展名是否为.zip或.xml
        if file.endswith((".zip", ".xml")):
            file_path = os.path.join(root, file)
            send2trash(file_path)  # 将文件移动到回收站
            print(f"文件 {file_path} 已被移动到回收站")

    # 遍历文件夹
    for dir in dirs:
        # 判断文件夹名称是否为QIANMINGWJ
        if dir == "QIANMINGWJ":
            dir_path = os.path.join(root, dir)
            send2trash(dir_path)  # 将文件夹移动到回收站
            print(f"文件夹 {dir_path} 已被移动到回收站")
