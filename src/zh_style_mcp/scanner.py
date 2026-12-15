"""中文文案 AI 痕迹 / 文风扫描器（stdlib only）。

规则来自 zh-style-check 技能：十组词表 + 六条正则 + 句长/数字密度/记号统计。
命中只是线索，不是判定。
"""
from __future__ import annotations

import collections
import re

GROUPS = {
    "1 套话开场": ["随着", "在当今", "在数字化浪潮", "众所周知", "近年来", "在大数据", "新时代", "在……的背景下"],
    "1 套话收尾": ["综上所述", "总体而言", "总的来说", "由此可见", "不难看出", "具有重要意义", "提供了新的思路", "拭目以待", "一片光明", "必将", "前景无限", "值得期待", "新篇章", "里程碑", "标杆", "折射出", "象征着"],
    "2 序词脚手架": ["首先", "其次", "再次", "最后", "一方面", "另一方面", "第一，", "第二，", "第三，"],
    "3 书面填充": ["值得注意的是", "需要指出的是", "不难发现", "在一定程度上", "从某种意义上说", "换言之", "显而易见", "可以说", "据称"],
    "4 致命黑名单": ["此外", "至关重要", "不可或缺", "深入探讨", "赋能", "抓手", "闭环", "底层逻辑", "颗粒度", "全方位", "多维度", "深远影响", "广泛关注", "彰显", "标志着", "保驾护航", "量身打造", "举足轻重", "源源不断", "织锦", "挂毯"],
    "5 系词回避/悬挂分析": ["作为", "扮演着", "体现了", "发挥着", "起到", "从而", "进而", "由此"],
    "6 模糊归因": ["有研究表明", "学界普遍认为", "相关研究指出", "专家认为", "有观点认为", "业内普遍"],
    "7 公式化段落": ["尽管", "未来研究", "有待", "仍需", "局限性", "各个方面", "诸多方面", "多层次", "从宏观到微观", "从理论到实践"],
    "8 中文节奏": ["换句话说", "也就是说", "简而言之", "说白了", "归根结底", "——"],
    "9 句法痕迹(未验证)": ["进行", "给予", "作出", "一个", "被"],
}

REGEX_TELLS = {
    "不是A而是B": r"不是[^，。]{2,18}而是",
    "不仅…而且/更": r"不仅[^。]{0,20}(而且|更|还)",
    "设问自答": r"为什么[^。？]{0,20}？|答案是|你可能会问",
    "三层『的』定语": r"的[^，。、]{1,10}的[^，。、]{1,10}的",
    "客服腔": r"希望对你有帮助|让我们|下面我们|接下来我们",
    "首句宣告": r"本节|本文|这一节|下面介绍",
}

STOP_HIGH_FREQ = set("的了是在和与就也都很更把被为对从到有不这那我你他她它们")

SOURCE_MARKERS = ("## 资料来源", "## 参考", "## Sources", "## 来源")


def strip_ws(s: str) -> str:
    return re.sub(r"\s", "", s)


def split_sections(body: str):
    parts = re.split(r"(?m)^(#{1,3} .+)$", body)
    if len(parts) == 1:
        return [("(全文)", body)]
    out = [("(开头)", parts[0])]
    for i in range(1, len(parts) - 1, 2):
        out.append((parts[i].strip(), parts[i + 1]))
    return out


def scan_section(txt: str):
    hits, ex = collections.Counter(), {}
    for g, words in GROUPS.items():
        for w in words:
            c = txt.count(w)
            if c:
                k = f"{g} :: {w}"
                hits[k] += c
                i = txt.find(w)
                ex.setdefault(k, txt[max(0, i - 22): i + 26].replace("\n", " "))
    for name, pat in REGEX_TELLS.items():
        ms = re.findall(pat, txt)
        if ms:
            k = f"regex :: {name}"
            hits[k] += len(ms)
            m = re.search(pat, txt)
            ex.setdefault(k, m.group(0)[:48])
    return hits, ex


def scan_text(text: str, drop_sources: bool = True) -> str:
    """Return the full plain-text scan report."""
    if drop_sources:
        for marker in SOURCE_MARKERS:
            if marker in text:
                text = text.split(marker)[0]
                break
    secs = split_sections(text)
    out = []
    out.append("== 逐节命中 ==")
    total = 0
    for name, txt in secs:
        hits, ex = scan_section(txt)
        if not hits:
            out.append(f"\n▸ {name}  （{len(strip_ws(txt))} 字）  无命中")
            continue
        total += sum(hits.values())
        out.append(f"\n▸ {name}  （{len(strip_ws(txt))} 字）")
        for k, c in hits.most_common():
            out.append(f"   {c:>2}× {k}   …{ex[k]}…")
    out.append(f"\n命中合计：{total} 处（命中不是判定，回上下文判断）\n")
    body = strip_ws(text)
    out.append("== 句长 / 数字密度 ==")
    sents = [s for s in re.split(r"(?<=[。！？])", text) if len(strip_ws(s)) > 4]
    ls = [len(strip_ws(s)) for s in sents]
    if ls:
        mean = sum(ls) / len(ls)
        out.append(f"  句数 {len(ls)} | 平均句长 {mean:.1f} 字（白话参考 20–35）| 最短 {min(ls)} / 最长 {max(ls)}")
        over = [s for s in sents if len(strip_ws(s)) > 100]
        out.append(f"  >100 字的长句：{len(over)} 句 ({len(over)/len(ls)*100:.0f}%)")
        over.sort(key=lambda s: -len(strip_ws(s)))
        for s in over[:5]:
            out.append(f"    [{len(strip_ws(s))} 字] {s.strip()[:160]}")
    for name, txt in secs:
        n = len(strip_ws(txt))
        if not n:
            continue
        d = len(re.findall(r"\d", txt))
        flag = "  ← 偏密" if d / n * 100 > 10 else ""
        out.append(f"  数字密度 {name[:20]}: {d / n * 100:.1f} / 百字{flag}")
    emoji_n = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", body))
    half_n = len(re.findall(r"[\u4e00-\u9fa5],|[(][^)]*[\u4e00-\u9fa5]", body))
    out.append("\n== 其他记号 ==")
    out.append("  破折号 —— %d | 加粗 ** %d | 问号 %d | 感叹号 %d（连续 %d）| emoji %d | 半角逗号/括号混用 %d"
               % (body.count("——"), body.count("**") // 2, body.count("？"), body.count("！"),
                  len(re.findall(r"！{2,}", body)), emoji_n, half_n))
    out.append("\n== 高频重复词（专挑「同一说法反复出现」）==")
    c = collections.Counter(w for w in re.findall(r"[\u4e00-\u9fa5]{2,4}", body) if w not in STOP_HIGH_FREQ)
    out.append("  " + "  ".join(f"{w}×{n}" for w, n in c.most_common(20)))
    return "\n".join(out)


def rules_summary() -> str:
    lines = ["十组检测点："]
    for g, words in GROUPS.items():
        lines.append(f"- {g}：{'、'.join(words[:12])}{' …' if len(words) > 12 else ''}")
    lines.append("")
    lines.append("正则型：")
    for name in REGEX_TELLS:
        lines.append(f"- {name}")
    lines.append("")
    lines.append("命中只是线索，回到上下文判断；不保证过检测器，也不用于判断作者身份。")
    return "\n".join(lines)
