# -*- coding: utf-8 -*-
"""
内容1：小型人工智能问答系统（20 分）

(1) 核心功能
    1) 构建知识库：预设 18 条人工智能基础概念及对应答案，以「问题」为键、「答案」为值
       存入字典；提取全部问题的关键词并存入集合（去重），建立「关键词 -> 问题列表」
       倒排索引，将问题按关键词分类以优化查询与匹配速度。（5 分）
    2) 用户交互：提供可视化交互界面，支持多轮对话，直至用户输入「退出」为止，
       将用户所有提问记录存入列表并保存。（5 分）
    3) 问答匹配：提取用户问题关键词转为集合，与知识库问题核心关键词求交集，
       交集元素数量最多的问题为匹配度最高的问题并返回对应答案；
       未匹配则返回「抱歉，未找到相关问题，请尝试其他问题。」（5 分）
(2) 版本管理：采用 Git 进行版本管理，提交至 GitHub / Gitee。（5 分）

运行方式（本地 cmd）：
    python qa_system.py --step kb
    python qa_system.py --step match
    python qa_system.py --step history
    python qa_system.py --step gui
"""

import argparse
import json
import os
import re
import sys
import time
import tkinter as tk
from tkinter import scrolledtext, ttk

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
HISTORY_TXT = os.path.join(DATA_DIR, "history.txt")
HISTORY_JSON = os.path.join(DATA_DIR, "history.json")
NO_MATCH = "抱歉，未找到相关问题，请尝试其他问题。"

# ============================================================
# 一、知识库：问题 -> 答案（字典，18 条人工智能基础概念）
# ============================================================

KNOWLEDGE_BASE = {
    "什么是人工智能？":
        "人工智能（AI）是让机器模拟人类感知、推理、学习、决策与语言理解等智能行为的技术体系，"
        "涵盖机器学习、自然语言处理、计算机视觉等分支，目标是让计算机在复杂任务中表现出类似人类的能力。",
    "Python在人工智能中的应用？":
        "Python 是 AI 开发的主流语言，凭借简洁语法与丰富生态被广泛用于数据预处理、模型训练与部署；"
        "常用库包括 NumPy、Pandas、Scikit-learn、PyTorch 和 TensorFlow，可快速完成从实验到原型验证的全流程。",
    "机器学习与深度学习的区别？":
        "机器学习是从数据中自动学习规律并做预测的方法总称，常需人工设计特征；"
        "深度学习是机器学习的子集，基于多层神经网络自动提取层次化特征，在图像、语音和文本等大规模数据上表现更突出。",
    "什么是机器学习？":
        "机器学习是人工智能的核心分支，通过让算法从训练数据中学习参数与规律，"
        "而非显式编写每条规则，从而对新样本进行分类、回归、聚类或预测。",
    "什么是深度学习？":
        "深度学习使用包含多个隐藏层的神经网络学习数据的多层表示，"
        "借助反向传播与梯度下降优化海量参数，典型结构包括卷积神经网络、循环神经网络和 Transformer。",
    "什么是神经网络？":
        "人工神经网络由多层神经元（节点）组成，每层对输入做加权求和并通过激活函数非线性变换，"
        "层间连接权重在训练中不断调整，从而拟合复杂的输入—输出映射关系。",
    "监督学习和无监督学习有什么区别？":
        "监督学习使用带有标签的训练样本，学习输入到标签的映射，用于分类与回归；"
        "无监督学习只有无标签数据，通过发现数据内在结构完成聚类、降维或异常检测。",
    "什么是强化学习？":
        "强化学习让智能体在环境中通过试错行动获得奖励或惩罚，"
        "以最大化长期累积回报为目标学习最优策略，常用于游戏博弈、机器人控制与资源调度。",
    "什么是自然语言处理？":
        "自然语言处理（NLP）研究计算机理解、生成和处理人类语言的方法，"
        "包括分词、语义理解、机器翻译、情感分析、问答系统与文本生成等任务。",
    "什么是计算机视觉？":
        "计算机视觉（CV）使计算机能够理解与解析图像和视频内容，"
        "典型任务包括图像分类、目标检测、语义分割、人脸识别和光学字符识别。",
    "什么是过拟合？如何避免？":
        "过拟合指模型在训练集上表现很好但在新数据上泛化能力差，原因是记住了训练噪声；"
        "常用避免手段包括增加数据、正则化、Dropout、早停、交叉验证与简化模型容量。",
    "什么是梯度下降？":
        "梯度下降是最常用的参数优化算法，沿损失函数梯度反方向按学习率逐步更新参数，"
        "使损失不断减小；常见变体有批量梯度下降、随机梯度下降（SGD）和 Adam。",
    "什么是卷积神经网络？":
        "卷积神经网络（CNN）通过局部感受野、权值共享和池化操作高效提取图像空间特征，"
        "大幅减少参数量，是图像分类与目标检测等计算机视觉任务的基础架构。",
    "什么是Transformer架构？":
        "Transformer 是基于自注意力机制的神经网络架构，可并行建模序列中任意位置间的依赖关系，"
        "克服了循环网络难以并行的问题，是 BERT、GPT 等大语言模型的核心基础。",
    "什么是大语言模型？":
        "大语言模型（LLM）是在海量文本上预训练的超大规模 Transformer 模型，"
        "具备语言理解、推理、代码生成与多轮对话能力，可通过提示工程或微调适配具体任务。",
    "什么是生成式人工智能？":
        "生成式人工智能指能够生成文本、图像、音频、视频或代码等新内容的模型，"
        "如大语言模型与扩散模型，区别于只做判别或分类的传统判别式模型。",
    "训练数据集和测试数据集有什么区别？":
        "训练数据集用于拟合模型参数与学习规律，测试数据集仅在模型训练完成后用于独立评估泛化性能；"
        "两者必须严格分离，以避免数据泄露导致评估结果虚高。",
    "什么是准确率和召回率？":
        "准确率衡量预测为正的样本中真正为正的比例，关注预测结果的可靠性；"
        "召回率衡量所有真实正样本中被正确找出的比例，关注漏检程度，二者常以 F1 值综合权衡。",
}

# 领域核心关键词表：用于从中文问题中稳定提取规范关键词
DOMAIN_TERMS = [
    "生成式人工智能", "大语言模型", "训练数据集", "测试数据集", "无监督学习",
    "监督学习", "卷积神经网络", "自然语言处理", "计算机视觉", "人工智能",
    "机器学习", "深度学习", "强化学习", "神经网络", "梯度下降", "过拟合",
    "准确率", "召回率", "Transformer", "Python", "区别", "应用", "避免",
    "关系", "架构", "典型",
]

# 英文关键词统一大小写；通用虚词不参与匹配
LATIN_STOPWORDS = {"the", "a", "an", "is", "what", "how", "of", "in", "to", "and", "or"}
CN_STOPWORDS = {"什么", "是", "的", "了", "吗", "呢", "请", "问", "一下", "如何", "怎么",
                "为什么", "哪些", "哪个", "与", "和", "在", "中", "有", "为", "？", "?", "，", "。"}

# ============================================================
# 二、关键词提取与倒排索引
# ============================================================

def extract_keywords(text):
    """提取问题中的核心关键词，返回去重集合。

    中文采用领域术语表精确匹配，英文采用正则提取并统一大小写；
    这样既无需外部分词依赖，又能保证同一概念在不同问法下关键词一致。
    """
    keywords = set()
    low = text.lower()
    for term in DOMAIN_TERMS:
        if term.lower() in low:
            keywords.add(term)
    for token in re.findall(r"[A-Za-z][A-Za-z0-9+#.-]*", text):
        if len(token) >= 2 and token.lower() not in LATIN_STOPWORDS:
            canonical = "Python" if token.lower() == "python" else token
            keywords.add(canonical)
    return keywords


def build_keyword_index(kb):
    """构建关键词集合（去重）与「关键词 -> 问题列表」倒排索引。

    倒排索引先把问题按关键词分类，查询时仅遍历包含用户关键词的候选问题，
    无需扫描全部知识库，从而优化查询与匹配速度。
    """
    all_keywords = set()
    question_keywords = {}
    keyword_to_questions = {}
    for q in kb:
        kws = extract_keywords(q)
        question_keywords[q] = kws
        all_keywords |= kws
        for kw in kws:
            keyword_to_questions.setdefault(kw, []).append(q)
    return {
        "all_keywords": all_keywords,
        "question_keywords": question_keywords,
        "keyword_to_questions": keyword_to_questions,
    }


def match_answer(user_question, kb, index):
    """关键词交集匹配算法：交集元素最多的问题匹配度最高。

    返回 (answer, best_question, intersection, score, candidate_count)。
    无公共关键词时返回指定兜底回复。
    """
    user_kws = extract_keywords(user_question)
    candidates = set()
    for kw in user_kws:
        candidates.update(index["keyword_to_questions"].get(kw, []))

    best_q, best_inter, best_score = None, set(), 0
    for q in kb:                    # 保持字典插入顺序，便于同分时稳定取先者
        if q not in candidates:
            continue
        inter = user_kws & index["question_keywords"][q]
        if len(inter) > best_score:
            best_score, best_q, best_inter = len(inter), q, inter

    if best_score == 0:
        return NO_MATCH, None, user_kws, 0, len(candidates)
    return kb[best_q], best_q, best_inter, best_score, len(candidates)


# ============================================================
# 三、会话管理：提问记录列表与持久化
# ============================================================

class QASession:
    def __init__(self, kb=KNOWLEDGE_BASE):
        self.kb = kb
        self.index = build_keyword_index(kb)
        self.questions = []          # 用户所有提问记录（列表）
        self.records = []            # 完整问答记录（含匹配信息）

    def ask(self, question):
        """处理一次提问，记录问题并返回 (答案, 匹配详情)。"""
        q = question.strip()
        answer, best_q, inter, score, cand = match_answer(q, self.kb, self.index)
        self.questions.append(q)
        self.records.append({
            "轮次": len(self.questions),
            "用户问题": q,
            "用户关键词": sorted(inter) if score == 0 else sorted(inter),
            "匹配问题": best_q or "（无）",
            "交集关键词": sorted(inter),
            "匹配度": score,
            "候选问题数": cand,
            "系统回答": answer,
        })
        return answer, self.records[-1]

    def save_history(self, txt_path=HISTORY_TXT, json_path=HISTORY_JSON):
        os.makedirs(os.path.dirname(txt_path), exist_ok=True)
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("小型人工智能问答系统 —— 用户提问记录\n")
            f.write(f"共 {len(self.questions)} 条提问\n")
            f.write("=" * 60 + "\n")
            for i, q in enumerate(self.questions, 1):
                f.write(f"{i:2d}. {q}\n")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({"提问列表": self.questions, "问答记录": self.records},
                      f, ensure_ascii=False, indent=2)
        return txt_path, json_path


DEMO_QUESTIONS = [
    "什么是人工智能？",
    "Python在人工智能中的应用？",
    "机器学习与深度学习的区别？",
    "如何避免模型过拟合？",
    "今天天气怎么样？",
    "退出",
]


# ============================================================
# 四、命令行演示步骤
# ============================================================

def step_kb():
    s = QASession()
    print("=" * 72)
    print("内容1-(1)-1：构建知识库与关键词倒排索引（5 分）")
    print("=" * 72)
    print(f"知识库规模：{len(s.kb)} 条（问题->答案 字典，满足 15~20 条要求）")
    print("【知识库问题清单】")
    for i, q in enumerate(s.kb, 1):
        print(f"  {i:2d}. {q}")
    print(f"\n【关键词集合（去重）】共 {len(s.index['all_keywords'])} 个：")
    print("  " + "、".join(sorted(s.index["all_keywords"])))
    print("\n【按关键词分类的倒排索引（示例）】")
    for kw in ["人工智能", "Python", "机器学习", "深度学习", "区别", "过拟合"]:
        print(f"  {kw:10s} -> {s.index['keyword_to_questions'].get(kw, [])}")
    print(f"\n共 {len(s.index['keyword_to_questions'])} 个关键词分类，"
          f"查询时仅扫描候选问题，避免全库遍历。", flush=True)


def step_match():
    s = QASession()
    print("=" * 72)
    print("内容1-(1)-3：关键词交集匹配算法测试（5 分）")
    print("=" * 72)
    tests = [
        "Python在人工智能中的应用？",
        "机器学习与深度学习的区别？",
        "什么是Transformer架构？",
        "如何避免过拟合？",
        "监督学习和无监督学习有什么区别？",
        "今天天气怎么样？",
    ]
    for q in tests:
        ans, best_q, inter, score, cand = match_answer(q, s.kb, s.index)
        print(f"用户问题：{q}")
        print(f"  用户关键词集合：{sorted(extract_keywords(q))}")
        print(f"  候选问题数：{cand}（由倒排索引快速定位）")
        print(f"  交集关键词：{sorted(inter)}，匹配度 = {score}")
        print(f"  命中知识库问题：{best_q or '（无）'}")
        print(f"  回答：{ans}\n")
    print("未匹配兜底文案校验：", NO_MATCH, flush=True)


def step_history():
    s = QASession()
    print("=" * 72)
    print("内容1-(1)-2：多轮对话提问记录与保存（5 分）")
    print("=" * 72)
    for q in DEMO_QUESTIONS:
        if q == "退出":
            print(">>> 用户输入「退出」，结束多轮对话")
            break
        ans, rec = s.ask(q)
        print(f"第 {rec['轮次']} 轮 用户：{q}")
        print(f"         匹配度 {rec['匹配度']} | 交集 {rec['交集关键词']} | "
              f"命中：{rec['匹配问题']}")
    print(f"\n【提问记录列表】共 {len(s.questions)} 条：")
    for i, q in enumerate(s.questions, 1):
        print(f"  {i}. {q}")
    txt, js = s.save_history()
    print(f"已保存：{txt}")
    print(f"已保存：{js}", flush=True)


# ============================================================
# 五、可视化多轮对话界面
# ============================================================

class QAGUI:
    """tkinter 可视化问答界面：输入框、发送按钮、对话显示区、回车发送与退出。"""

    BG = "#f4f6fb"
    CARD = "#ffffff"
    ACCENT = "#2563eb"
    GREEN = "#16a34a"
    RED = "#dc2626"
    MUTED = "#64748b"
    TEXT = "#1e293b"
    FONT = "Microsoft YaHei UI"

    def __init__(self, auto_close=0, auto_demo=False):
        self.session = QASession()
        self.root = tk.Tk()
        self.root.title("内容1-小型人工智能问答系统-多轮对话")
        self.root.geometry("860x680+980+30")
        self.root.configure(bg=self.BG)
        self.auto_close = auto_close
        if auto_close > 0:
            self.root.after(int(auto_close * 1000), self.root.quit)

        header = tk.Frame(self.root, bg=self.ACCENT, height=54)
        header.pack(fill="x")
        tk.Label(header, text="小型人工智能问答系统（关键词交集匹配）",
                 bg=self.ACCENT, fg="white",
                 font=(self.FONT, 14, "bold")).pack(side="left", padx=16, pady=10)
        tk.Label(header, text=f"知识库 {len(self.session.kb)} 条 | 关键词 {len(self.session.index['all_keywords'])} 个",
                 bg=self.ACCENT, fg="#dbeafe",
                 font=(self.FONT, 9)).pack(side="right", padx=16)

        body = tk.Frame(self.root, bg=self.BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)

        self.chat = scrolledtext.ScrolledText(
            body, bg=self.CARD, fg=self.TEXT, font=(self.FONT, 10),
            wrap="word", relief="solid", bd=1, state="disabled")
        self.chat.pack(fill="both", expand=True)
        self.chat.tag_config("user", foreground=self.ACCENT, font=(self.FONT, 10, "bold"))
        self.chat.tag_config("bot", foreground=self.GREEN, font=(self.FONT, 10))
        self.chat.tag_config("info", foreground=self.MUTED, font=(self.FONT, 9))
        self.chat.tag_config("warn", foreground=self.RED, font=(self.FONT, 10, "bold"))

        bar = tk.Frame(body, bg=self.BG)
        bar.pack(fill="x", pady=(10, 0))
        self.entry = tk.Entry(bar, font=(self.FONT, 11), relief="solid", bd=1)
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry.bind("<Return>", lambda e: self.send())
        tk.Button(bar, text="发送", command=self.send, bg=self.ACCENT, fg="white",
                  font=(self.FONT, 10, "bold"), width=8, relief="flat").pack(side="left", padx=6)
        tk.Button(bar, text="清空", command=self.clear, bg="#e2e8f0", fg=self.TEXT,
                  font=(self.FONT, 10), width=8, relief="flat").pack(side="left")

        self.status = tk.StringVar(
            value="请输入问题（回车或点击发送）；输入「退出」结束多轮对话")
        tk.Label(self.root, textvariable=self.status, bg=self.CARD, fg=self.TEXT,
                 font=(self.FONT, 9), anchor="w", relief="solid", bd=1).pack(
            fill="x", padx=12, pady=(0, 10), ipady=4)

        self._append("info", "系统：知识库与关键词倒排索引已就绪，开始多轮对话。\n"
                             "示例：什么是人工智能？ / Python在人工智能中的应用？ / 退出\n" + "-" * 60 + "\n")
        if auto_demo:
            self._schedule_demo()

    def _append(self, tag, text):
        self.chat.configure(state="normal")
        self.chat.insert("end", text, tag)
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def _set_status(self, text):
        self.status.set(text)
        print("  [界面] " + text, flush=True)

    def send(self, preset=None):
        text = preset if preset is not None else self.entry.get()
        text = text.strip()
        if not text:
            return
        if preset is None:
            self.entry.delete(0, "end")
        self._append("user", f"用户：{text}\n")
        if text == "退出":
            txt, _ = self.session.save_history()
            self._append("info", f"系统：对话结束，共记录 {len(self.session.questions)} 条提问，"
                                 f"已保存至 {os.path.basename(txt)}\n" + "-" * 60 + "\n")
            self._set_status(f"对话已结束 | 提问记录列表长度 = {len(self.session.questions)}")
            self.entry.configure(state="disabled")
            return
        ans, rec = self.session.ask(text)
        tag = "warn" if rec["匹配度"] == 0 else "bot"
        detail = (f"系统：{ans}\n"
                  f"      [匹配度 {rec['匹配度']} | 交集关键词 {rec['交集关键词']} | "
                  f"候选 {rec['候选问题数']} 条]\n" + "-" * 60 + "\n")
        self._append(tag, detail)
        self._set_status(f"已完成 {rec['轮次']} 轮对话 | 提问记录列表长度 = {len(self.session.questions)}")

    def clear(self):
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")

    def _schedule_demo(self):
        actions = [(i + 1) * 0.68 for i in range(len(DEMO_QUESTIONS))]
        def run(i):
            if i >= len(DEMO_QUESTIONS):
                return
            try:
                self.send(DEMO_QUESTIONS[i])
                self.root.after(int((actions[i] - (i * 0.68)) * 1000), lambda: run(i + 1))
            except tk.TclError:
                return
        self.root.after(400, lambda: run(0))

    def run(self):
        try:
            self.root.mainloop()
        except tk.TclError:
            pass


def main():
    ap = argparse.ArgumentParser(description="内容1：小型人工智能问答系统")
    ap.add_argument("--step", choices=["kb", "match", "history", "gui"], required=True)
    ap.add_argument("--auto-demo", action="store_true")
    ap.add_argument("--auto-close", type=int, default=12)
    args = ap.parse_args()

    if args.step == "kb":
        step_kb()
    elif args.step == "match":
        step_match()
    elif args.step == "history":
        step_history()
    else:
        print("=" * 72)
        print("内容1-(1)-2：可视化多轮对话界面（5 分）")
        print("=" * 72, flush=True)
        gui = QAGUI(auto_close=args.auto_close, auto_demo=args.auto_demo)
        gui.run()


if __name__ == "__main__":
    main()
