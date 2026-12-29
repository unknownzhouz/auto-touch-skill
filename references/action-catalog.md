# 动作字段总索引

按场景只读对应分册。每个动作只允许该分册字段 + 公共字段。

| 分册 | 开放 `actionType` |
|------|-------------------|
| [01-touch-actions.md](01-touch-actions.md) | `click` `clickContinue` `clickArea` `clickAreaRandom` `swipe` `gesture` `gestureMulti` |
| [02-vision-actions.md](02-vision-actions.md) | `clickImage` `clickText` `clickColor` `clickNode` `scrollRow` |
| [03-app-input.md](03-app-input.md) | `openApp` `closeApp` `inputText` `key` `toast` `openWeb` `openWeMiniApp` `volume` `vibrate` |
| [04-structure.md](04-structure.md) | `group` `empty` `when` |
| [05-variables.md](05-variables.md) | `variables` `textGroups`，以及各动作的变量绑定 |
| [05-data-file.md](05-data-file.md) | `variable` `extract` `http` `script` |
| [06-more-actions.md](06-more-actions.md) | `slide` `mergeSlide` `clickFeature` `gestureGroup` `multiJump` `globalMonitor` `countdown` `listenNotify` `dialogTip` `excelRead` `excelWrite` `email` `shareFile` `playSound` `ai` |

未列出的类型一律 closed，剩余名单见 [closed-actions.md](closed-actions.md)。
