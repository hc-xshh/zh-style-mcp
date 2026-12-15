# zh-style-mcp

中文稿件的文风 / 「AI 味」线索扫描器，做成 MCP 服务（stdio）。给任何支持 MCP 的客户端用：把一个工具 `scan_zh` 贴进去，写完中文稿让它先扫一遍。

> 命中只是线索，不是判定。词表撞上了不代表句子有问题（术语、数据、引文本来就会命中），要回到上下文看。

## 工具

- `scan_zh(text, drop_sources=True)` — 逐节扫命中的词、句长分布、数字密度、标点与高频重复词。
- `list_style_rules()` — 列出实际在查的检测点（十组词表 + 六类正则）。

`drop_sources=True` 时，`## 资料来源 / ## 参考 / ## Sources / ## 来源` 之后的内容不参与扫描。

## 装法

本地（uv）：

```json
{
  "mcpServers": {
    "zh-style-mcp": {
      "command": "uvx",
      "args": ["zh-style-mcp"]
    }
  }
}
```

魔搭 MCP 广场托管（streamable HTTP，免费，不用自己部署）：

- 服务页：<https://modelscope.cn/mcp/servers/xiangshanhaha/zh-style-mcp>
- 接入地址：`https://mcp.api-inference.modelscope.net/7436fb6499e740/mcp`

```json
{
  "mcpServers": {
    "zh-style-mcp": {
      "type": "streamable_http",
      "url": "https://mcp.api-inference.modelscope.net/7436fb6499e740/mcp"
    }
  }
}
```

## 扫出来长什么样

```
== 逐节命中 ==

▸ ## 先把这门生意的结构说清楚  （312 字）
    2× 4 致命黑名单 :: 赋能   ………持续赋能……
    1× regex :: 不是A而是B   …不是……而是…

命中合计：3 处（命中不是判定，回上下文判断）

== 句长 / 数字密度 ==
  句数 18 | 平均句长 24.3 字（白话参考 20–35）| 最短 6 / 最长 58
```

检什么（十组）：

1. 套话开场 2. 套话收尾 3. 序词脚手架 4. 书面填充 5. 致命黑名单
6. 系词回避 7. 模糊归因 8. 公式化段落 9. 中文节奏 10. 句法痕迹（未验证）

正则型：不是A而是B / 不仅…而且 / 设问自答 / 三层「的」定语 / 客服腔 / 首句宣告。

## 不是什么

- 不是 AIGC 检测器，不保证过任何检测，也不用于判断作者身份。
- 不给你改稿；它只负责标出可疑处，改不改、怎么改由你（或你的写作模型）看上下文决定。

## 开发

```bash
uv build          # 出 dist/*.whl 与 *.tar.gz
uv run zh-style-mcp
python3 tests/smoke.py   # 无依赖的 stdio 握手 + scan_zh 调用自测
```

规则来源：zh-style-check 技能（blader/humanizer patterns.zh.md、Moonlit-Pages AIGC-Detector-Rewriter-Skill、sloptrim、op7418/Humanizer-zh 等整理）。

## License

MIT
