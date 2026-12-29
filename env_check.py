# -*- coding: utf-8 -*-
"""实验环境核对脚本：输出 Python 版本、解释器路径、GUI 库与操作系统信息。"""

import os
import platform
import sys
import tkinter

print("=" * 72)
print("实验环境核对（本地 Windows cmd.exe）")
print("=" * 72)
print("操作系统   :", platform.platform())
print("Python 版本:", sys.version.split()[0])
print("解释器路径 :", sys.executable)
print("tkinter    :", tkinter.TkVersion)
print("工作目录   :", os.getcwd())
print("编码设置   : chcp 65001 / PYTHONUTF8=1")
