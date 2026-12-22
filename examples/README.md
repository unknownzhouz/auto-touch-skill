# 样例 bundle

按需打开一个目录，不要把样例里的估测坐标或 depth 抄进真实任务。真实字段来自 `info` / `capture` / `crop` / `dump-ui` / `color`。

| 目录 | 协议 | 用途 |
|------|------|------|
| [minimal-click](minimal-click/) | 1.0 兼容 | 打开 App + 坐标点击 |
| [click-image-template](click-image-template/) | 1.0 兼容 | `clickImage` + 模板图 |
| [group-loop-swipe](group-loop-swipe/) | 1.0 兼容 | 分组循环滑动 |
| [click-node](click-node/) | 1.1 | `clickNode`，字段对照 [`.capture/nodes.json`](click-node/.capture/nodes.json) |
| [click-text](click-text/) | 1.1 | `clickText` OCR |
| [click-color](click-color/) | 1.1 | `clickColor` |
| [scroll-row](scroll-row/) | 1.1 | `scrollRow` |
| [when-check](when-check/) | 1.1 | `empty` + `when` |
| [area-continue](area-continue/) | 1.1 | 连点 / 区域点击 / 多指 |
| [data-vars](data-vars/) | 1.1 | 变量 + 文本组 |
| [http-extract](http-extract/) | 1.1 | `http` 写入变量 |

校验：`python scripts/tool.py validate examples/<name>`
