"""zh-style-mcp: 中文文案 AI 痕迹 / 文风扫描（MCP stdio server）。"""
from __future__ import annotations

try:  # mcp 2.x
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server

from .scanner import rules_summary, scan_text

mcp = _Server("zh-style-mcp")


@mcp.tool()
def scan_zh(text: str, drop_sources: bool = True) -> str:
    """扫描一段中文文案的 AI 痕迹 / 文风。

    输入：中文 Markdown 或纯文本（可带 ## 小标题，会逐节统计）。
    返回：逐节命中（含例证）、命中合计、句长分布、数字密度、标点与高频词统计。
    说明：命中只是线索不是判定 —— 回到上下文看是真空泛还是内容需要（术语/数据/引文）。
    drop_sources=True 时会跳过「## 资料来源 / ## 参考 / ## Sources / ## 来源」之后的内容。
    """
    if not text or not text.strip():
        return "输入为空。请把要检查的中文文案贴在 text 里（≤10 万字符）。"
    if len(text) > 100_000:
        text = text[:100_000]
    try:
        return scan_text(text, drop_sources=drop_sources)
    except Exception as e:  # 不把栈甩给调用方
        return f"扫描失败：{type(e).__name__}: {e}。请确认输入是文本字符串；可减少长度后重试。"


@mcp.tool()
def list_style_rules() -> str:
    """列出这个扫描器实际在查的检测点（十组词表 + 六类正则），便于判断命中含义。"""
    return rules_summary()


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
