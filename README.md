# 小型人工智能问答系统

基于 Python 标准库实现的小型人工智能问答系统，包含 18 条人工智能基础概念知识库、关键词集合与倒排索引、关键词交集匹配算法、多轮对话可视化界面，以及提问记录持久化。

## 运行方式（本地 Windows cmd.exe）

```bat
chcp 65001
set PYTHONUTF8=1
set PATH=C:\Users\14755\AppData\Local\Python\bin;%PATH%

python qa_system.py --step kb        :: 构建知识库与关键词倒排索引
python qa_system.py --step match     :: 关键词交集匹配算法测试
python qa_system.py --step history   :: 多轮对话演示与提问记录保存
python qa_system.py --step gui       :: 启动可视化多轮对话界面（输入「退出」结束）
python main.py                       :: 菜单式运行入口
```

## 核心实现

- 知识库 `KNOWLEDGE_BASE`：18 条「问题 -> 答案」字典。
- 关键词提取 `extract_keywords`：领域术语表 + 英文正则，返回去重集合。
- 倒排索引 `build_keyword_index`：关键词集合（去重）与「关键词 -> 问题列表」分类索引，查询时仅扫描候选问题。
- 匹配算法 `match_answer`：用户关键词集合与知识库问题关键词集合求交集，交集数量最多者匹配度最高；无交集返回「抱歉，未找到相关问题，请尝试其他问题。」
- 会话类 `QASession`：用列表保存用户所有提问记录，并写入 `data/history.txt` 与 `data/history.json`。

## Git 版本管理与推送到 GitHub / Gitee

本地仓库已完成初始化与提交：

```bat
git status
git log --oneline --graph --decorate
```

如需推送至远程仓库（需要个人账户与令牌/SSH 密钥）：

```bat
git remote add origin https://github.com/<用户名>/<仓库名>.git
git branch -M main
git push -u origin main
```

Gitee 同理，将远程地址替换为 `https://gitee.com/<用户名>/<仓库名>.git`。
