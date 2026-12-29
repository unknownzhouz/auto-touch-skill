# 样例任务包

按需打开一个目录，不要把全部样例读进对话，也不要把样例里的估测坐标或 depth 抄进真实任务。真实字段来自 `info` / `capture` / `crop` / `dump-ui --query` / `color`。

| 目录 | 用途 |
|------|------|
| [minimal-click](minimal-click/) | 打开 App + 坐标点击 |
| [click-image-template](click-image-template/) | `clickImage` + 模板图 |
| [group-loop-swipe](group-loop-swipe/) | 分组循环滑动 |
| [click-node](click-node/) | `clickNode`，字段对照该目录的 `script.json` |
| [click-text](click-text/) | `clickText` OCR，建议写 `ocrMode` |
| [click-color](click-color/) | `clickColor` |
| [scroll-row](scroll-row/) | `scrollRow` |
| [when-check](when-check/) | `empty` + `when` |
| [area-continue](area-continue/) | 连点 / 区域点击 / 多指 |
| [data-vars](data-vars/) | 变量 + 文本组 |
| [http-extract](http-extract/) | `http` 写入变量 |
| [extract-node](extract-node/) | `extract.mode=node`，建议带 dump 的 `nodeId` |
| [extract-ocr](extract-ocr/) | `extract.mode=ocr`，建议写 `ocrMode` |
| [device-ops](device-ops/) | `toast` `openWeb` `volume` `vibrate` `script` 等设备动作 |
| [ext-actions](ext-actions/) | 06 分册全部动作：拖拽、手势组、分流、全局监听、表单、Excel、邮件、AI 等 |

校验：`python3 scripts/tool.py validate examples/<name>`
