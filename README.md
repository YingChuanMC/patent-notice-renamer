# 专利通知书、证书与配套清理工具（1.0）

提供专利通知书、专利证书和配套清理三款工具，均包含 Python 源码与 Windows EXE 下载，发布版本统一为 **1.0**（见 [VERSION](VERSION)）。

| 工具 | 版本 | 输入文件 | 主要操作 | 源码 |
| --- | --- | --- | --- | --- |
| 通知书版 | 1.0 | 文件夹内的 PDF | 提取通知书信息，按模板重命名原 PDF | [patent_notice_renamer.py](patent_notice_renamer.py) |
| 证书版 | 1.0 | 内含 XML 和 PDF 的 ZIP | 提取证书信息，将 PDF 按模板另存到同一文件夹 | [patent_certificate_renamer.py](patent_certificate_renamer.py) |
| 配套清理工具 | 1.0 | 指定目录及其子目录 | 将小写 `.zip`、`.xml` 文件及 `QIANMINGWJ` 文件夹移入回收站 | [cleanup_patent_downloads.py](cleanup_patent_downloads.py) |

通知书版说明见下文；证书版的输入格式、占位符与操作步骤见 [证书版使用说明](docs/certificate-renamer.md)。清理脚本的目录设置与执行顺序见 [配套清理说明](docs/cleanup-patent-downloads.md)。

## Windows EXE 下载（1.0）

三款工具均已提供 **1.0** 版下载，发布标签为 `v1.0`：[Releases 下载页](https://github.com/YingChuanMC/patent-notice-renamer/releases/tag/v1.0)。

| 工具 | 版本 | 下载 | 文件大小 |
| --- | --- | --- | --- |
| 专利通知书批量重命名工具 | 1.0 | [通知书版 EXE](https://github.com/YingChuanMC/patent-notice-renamer/releases/download/v1.0/patent-notice-renamer-v1.0-windows.exe) | 87.46 MiB |
| 专利证书批量重命名工具 | 1.0 | [证书版 EXE](https://github.com/YingChuanMC/patent-notice-renamer/releases/download/v1.0/patent-certificate-renamer-v1.0-windows.exe) | 126.71 MiB |
| ZIP、XML 与签名文件夹清理工具 | 1.0 | [配套清理 EXE](https://github.com/YingChuanMC/patent-notice-renamer/releases/download/v1.0/cleanup-patent-downloads-v1.0-windows.exe) | 6.27 MiB |

三份附件均保留上传原件的文件内容，仅将发布版本和下载文件名统一标为 1.0；没有重新编译或修改 EXE 的内部版本信息。原始文件名和 SHA-256 校验值见发布说明。证书版用法见 [证书版使用说明](docs/certificate-renamer.md)，清理工具用法见 [配套清理说明](docs/cleanup-patent-downloads.md)。

## 通知书版功能

- 批量处理在专利局下载的压缩包文件内的 `.pdf` 文件。
- 提取申请号或专利号、通知书类型、发明创造名称、申请人或专利权人、发文序号。
- 自定义文件名中各字段的顺序和分隔符；点击界面按钮即可插入字段。
- 已配置受理、补正、审查意见、授权、缴费、无效宣告及专利证书等多种文书名称的匹配规则，具体识别结果取决于 PDF 文本格式。
- 过滤 Windows 文件名非法字符，并保存上次使用的路径和命名模板。

## 安装与启动

建议使用 Python 3.10 或更高版本，且运行环境能够显示桌面窗口。

安装两款工具及配套脚本使用的第三方依赖：

```bash
python -m pip install -r requirements.txt
```

启动通知书版：

```bash
python patent_notice_renamer.py
```

启动证书版：

```bash
python patent_certificate_renamer.py
```

证书版使用 Tkinter 图形界面和 PyMuPDF（源码中以 `fitz` 导入），运行环境需要包含 Tkinter 桌面支持。

## 通知书版使用方法

1. 将在专利局下载的压缩包解压缩得到pdf，然后待处理 PDF 复制到一个单独的空白文件夹。
2. 启动程序，点击“浏览”选择该文件夹。
3. 输入命名模板，也可以点击字段按钮组合模板。
4. 点击“开始批量重命名”，完成后检查结果。

例如：

```text
{申请号或专利号}-{通知书类型}-{发明创造名称}-{申请人或专利权人}
```

可使用的占位符：

| 占位符 | 内容 |
| --- | --- |
| `{申请号或专利号}` | PDF 中识别到的申请号或专利号 |
| `{通知书类型}` | 匹配到的文书名称 |
| `{发明创造名称}` | 发明、实用新型或外观设计名称 |
| `{申请人或专利权人}` | 申请人或专利权人名称 |
| `{发文序号}` | 发文序号 |

虚构数据示例：

```text
原文件：notice_001.pdf
新文件：2023200000001-专利申请受理通知书-示例装置-示例企业.pdf
```

当前代码会去除生成文件名中的所有英文句点，再添加 `.pdf` 后缀，因此申请号中的小数点也会被去除。

## 通知书版适用范围与当前限制

- 依赖 PDF 自带的文本层，不包含 OCR；纯扫描件、图片型 PDF 不适用。
- 只处理所选目录第一层、后缀为小写 `.pdf` 的文件，不递归处理子文件夹。
- 文书识别基于正则规则；版式、空格或字段写法变化可能导致漏识别。
- 直接重命名原文件，未实现自动备份、冲突改名和撤销功能。请先在副本目录小批量确认结果；可将发文序号加入模板，降低同名概率。
- 当前批次遇到异常会停止，已完成的重命名会保留。
- 设置保存在运行目录的 `saved_settings.json` 中。

## 配套清理工具（1.0，可选）

先完成证书 PDF 提取或通知书重命名，并核对输出，再按需运行清理脚本。证书版需要 ZIP 内的 XML 与 PDF，处理前不要先清理输入文件。

可从上方下载清理工具 EXE；本次未运行或核验其内置目录配置。需要自定义并确认清理目录时，可使用源码版，修改 `.py` 中的路径不会改变 EXE 的内置配置。

源码运行前，打开 `cleanup_patent_downloads.py`，将 `folder_path = r"D:\下载"` 改为实际需要清理的专利工作目录；脚本会递归处理该目录及其所有子目录，直接运行即开始清理。

```bash
python cleanup_patent_downloads.py
```

清理范围为后缀是小写 `.zip`、`.xml` 的文件，以及名称完全等于 `QIANMINGWJ` 的文件夹及其全部内容，使用 Send2Trash 移入系统回收站。详细行为见 [配套清理说明](docs/cleanup-patent-downloads.md)。

## 源码与验证情况

两款主程序均保留上传版本的代码内容，仅将文件名整理为便于运行的英文名。原始文件名：

- 通知书版：`6. 专利通知书批量重命名工具 来自：桜川川.py`
- 证书版：`5. 专利证书批量重命名工具 来自：桜川川.py`
- 配套清理脚本：`1. 将zip、xml、签名文件夹移动到回收站.py`（内容原样保留，仅整理文件名）

发布整理时已检查两款源码的 Python 语法。通知书版使用虚构文本核对了字段解析与命名示例；证书版使用虚构 ZIP、XML 和 PDF 验证了字段提取、PDF 命名另存、原 ZIP 保留及输出 PDF 内容一致。本次未实测桌面界面、真实业务文件和 Windows EXE。

配套清理脚本已通过 Python 语法检查，本次未实际执行回收站清理。

遇到无法识别的文书，可以提供去除个人及业务信息的字段写法或示例，便于后续调整匹配规则。
