# 动作字段总索引

公共字段见 [ir-schema.md](ir-schema.md)。写入边界见 [constraints.md](constraints.md)。  
点哪里之前先走 [playbooks/choose-locator.md](playbooks/choose-locator.md)。按场景只读对应分册。

| 分册 | 开放 `actionType` |
|------|-------------------|
| [01-touch-actions.md](01-touch-actions.md) | `click` `clickContinue` `clickArea` `clickAreaRandom` `swipe` `gesture` `gestureMulti` |
| [02-vision-actions.md](02-vision-actions.md) | `clickImage` `clickText` `clickColor` `clickNode` `scrollRow` |
| [03-app-input.md](03-app-input.md) | `openApp` `closeApp` `inputText` `key` `toast` `openWeb` `openWeMiniApp` `volume` `vibrate` |
| [04-structure.md](04-structure.md) | `group` `empty` `when` |
| [05-data-file.md](05-data-file.md) | `variable` `extract` `http` `script` `textGroups` |

未列出的类型一律 closed，完整名单见 [closed-actions.md](closed-actions.md)。每个动作只允许该分册字段 + 公共字段。
