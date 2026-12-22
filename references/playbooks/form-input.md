# Playbook：点击后输入文字

聚焦输入框前先走 [choose-locator.md](choose-locator.md)。字段见 [03-app-input.md](../03-app-input.md)。边界见 [constraints.md](../constraints.md)。多条话术见 [text-group.md](text-group.md)。

## 步骤

1. `openApp`（如需要）；包名用 `packages` 或 `current-app`。
2. 按定位页聚焦输入框：优先 dump 后的 `clickNode`，否则 `clickText` / `clickImage`，最后才坐标 `click`。
3. `inputText`：固定文案写 `text`；多条话术走 `textGroup`。二者只能写一个。默认覆盖输入；若要追加，设 `"replace": false`。
4. 提交按钮同样走定位页。`toast` 仅作提示。
5. `validate` → `pack`。

```json
"items": [
  { "itemType": "action", "id": "act_focus", "actionType": "clickText", "text": "请输入", "source": "ocr", "ocrMode": "A", "delayMs": 600 },
  { "itemType": "action", "id": "act_type", "actionType": "inputText", "text": "hello", "replace": true, "delayMs": 400 },
  { "itemType": "action", "id": "act_submit", "actionType": "clickText", "text": "提交", "source": "ocr", "ocrMode": "A" }
]
```

若系统需要先点键盘或权限，用额外定位点击或 `key`。dump 为空时不要硬写 `clickNode`。
