# 样例任务包

按需打开一个目录，不要把全部样例读进对话，也不要把样例里的估测坐标或 depth 抄进真实任务。真实字段来自 `info` / `capture` / `crop` / `dump-ui --query` / `color`。

| 目录 | 用途 |
|------|------|
| [minimal-click](minimal-click/) | 打开 App + 坐标点击 |
| [click-image-template](click-image-template/) | `clickImage` + 模板图 |
| [click-feature](click-feature/) | `clickFeature` 特征点图 |
| [slide-drag](slide-drag/) | `slide` 拖拽 + `mergeSlide` 合成 |
| [gesture-path](gesture-path/) | 独立 `gesture` 轨迹 |
| [gesture-group](gesture-group/) | `gestureGroup` 手势组 |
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
| [device-ops](device-ops/) | `toast` `openWeb` `closeApp` `playSound` `volume` `vibrate` `script` 等设备动作 |
| [flow-watch](flow-watch/) | `globalMonitor` `multiJump` `countdown` `listenNotify` |
| [dialog-form](dialog-form/) | 运行前 `dialogTip` 表单 |
| [files-mail](files-mail/) | Excel 读写、`shareFile`、`email` |
| [runtime-ai](runtime-ai/) | 截图后执行任务里的 `ai` |

`ext-actions/` 是测试用完整对照包，不要整份读进对话。

在用户工作区校验时：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" validate examples/<name>
```

若当前目录就是 Skill 根目录，把上面的路径换成该样例目录即可。
