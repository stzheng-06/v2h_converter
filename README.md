# V2H Converter (矩阵工)

<div align="center">

![Logo](v2h_logo.png)

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/yourusername/v2h-converter)](https://github.com/yourusername/v2h-converter/stargazers)
[![GitHub downloads](https://img.shields.io/github/downloads/yourusername/v2h-converter/total)](https://github.com/yourusername/v2h-converter/releases)

</div>

## 简介

V2H Converter (矩阵工) - 竖版转横版目录转换器

将竖版 Excel 报价单转换为横板格式的桌面工具，适用于目录、产品清单等数据格式转换。

## 功能特点

- 支持批量添加字母标签
- 自定义前缀（如 `=` 、`#`）
- 可设置行数、列数、表头行数
- 支持间隔行和分隔列
- 实时预览
- 一键复制到剪贴板
- 导出 CSV 文件

## 下载

### Windows (推荐)

下载打包好的应用程序：

- [v2h_converter.exe (Windows 64位)](https://github.com/yourusername/v2h-converter/releases/latest/download/v2h_converter.zip)

### 源码运行

需要 Python 环境：

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/v2h-converter.git
cd v2h-converter

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行
python catalog_matrix.py
```

## 使用方法

### 1. 添加字母

在左侧输入框输入字母（如 `d`），按回车或点击 `+` 添加。

### 2. 设置参数

- **行数**: 数据总行数 (1-10000)
- **列数**: 每组列数 (1-100)
- **表头**: Excel 表头行数，无表头填 0
- **前缀**: 添加到字母前的字符（可为空）
- **间隔行**: 每组数据之后的空行数
- **分隔列**: 在每列数据后添加空列

### 3. 生成预览

点击「生成」按钮，预览转换结果。

### 4. 导出

- 点击「复制」复制到剪贴板
- 点击「导出」保存为 CSV 文件

## 示例

**输入：**
- 字母: d, c, b
- 行数: 3610
- 列数: 8

**输出：**
```
=d1 =d2 =d3 =d4 =d5 =d6 =d7 =d8
=c1 =c2 =c3 =c4 =c5 =c6 =c7 =c8
=b1 =b2 =b3 =b4 =b5 =b6 =b7 =b8

=d9 =d10 =d11...
...
```

## 项目结构

```
v2h-converter/
├── catalog_matrix.py       # 主程序 (PyQt6)
├── catalog_matrix_tkinter.py  # 备用版本 (tkinter)
├── v2h_logo.png         # 应用图标
├── requirements.txt     # Python 依赖
├── README.md          # 说明文档
├── LICENSE           # MIT 许可证
└── dist/             # 打包应用
    └── v2h_converter/
        └── v2h_converter.exe
```

## 技术栈

- Python 3.x
- PyQt6 (GUI 框架)
- PyInstaller (打包工具)

## 打包

```bash
pip install pyinstaller

pyinstaller catalog_matrix.py \
    --name v2h_converter \
    --distpath dist \
    --noconfirm \
    --onedir \
    --windowed \
    --icon v2h_logo.png
```

## 常见问题

### 1. 运行报错缺少 DLL

请安装 Visual C++ Redistributable：
[下载链接](https://aka.ms/vs/17/release/vc_redist.x64.exe)

### 2. 杀毒软件报毒

这是正常现象，PyInstaller 打包的程序可能被误报。
可将 exe 添加到信任区，或提交给杀毒软件厂商。

### 3. 无法运行

确保 Windows 10/11 64位系统，32位不支持。

## 更新日志

### v1.0.0 (2024-04-06)
- 初始版本发布
- 支持 PyQt6 现代界面
- 支持字母标签批量添加
- 支持预览、复制、导出

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License - see [LICENSE](LICENSE)

---

<div align="center">

Made with ❤️

</div>