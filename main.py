# -*- coding: utf-8 -*-
"""小型人工智能问答系统 —— 本地实验总入口菜单。运行：python main.py"""

import subprocess
import sys

MENU = """
======================================================================
 小型人工智能问答系统 —— 本地实验菜单
======================================================================
 1  构建知识库与关键词倒排索引
 2  关键词交集匹配算法测试
 3  多轮对话提问记录与保存
 4  启动可视化多轮对话界面（GUI）
 0  退出
======================================================================
"""

CMDS = {
    "1": [sys.executable, "qa_system.py", "--step", "kb"],
    "2": [sys.executable, "qa_system.py", "--step", "match"],
    "3": [sys.executable, "qa_system.py", "--step", "history"],
    "4": [sys.executable, "qa_system.py", "--step", "gui", "--auto-demo"],
}


def main():
    while True:
        print(MENU)
        choice = input("请选择步骤编号（0 退出）：").strip()
        if choice == "0":
            print("实验结束。")
            break
        if choice in CMDS:
            subprocess.run(CMDS[choice], check=False)
        else:
            print("无效选择，请重新输入。")


if __name__ == "__main__":
    main()
