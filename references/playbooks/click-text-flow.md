# Playbook：点击文字

定位选择见 [choose-locator.md](choose-locator.md)。字段见 [02-vision-actions.md](../02-vision-actions.md) 的 clickText 节。边界见 [constraints.md](../constraints.md)。

## 步骤

1. `capture` 确认目标文字在当前页。
2. 标准控件页可先 `dump-ui --query "<目标文字>"`：若节点稳定，改走 `clickNode`。
3. 写 `clickText`：
   - `text` 用完整可见文案；多关键词用 `@@`
   - 游戏 / WebView / dump 空：`"source": "ocr"`
   - 标准控件且 dump 有字：可试 `"source": "node"`
   - 默认 `matchMode: contains`；必须整词相等才写 `exact`
   - OCR 时必须按页面实测写 `ocrMode`：`A` `B` `D`。节点文字不要写 `ocrMode`
4. 页面可能晚出现时 `checkCount` ≥ 3。
5. 失败时加大 `checkCount`、改 `matchMode`，或降级 `clickImage` / `clickNode`。
6. `validate` → `pack`。

```json
{
  "itemType": "action",
  "id": "act_click_login",
  "actionType": "clickText",
  "text": "登录",
  "source": "ocr",
  "ocrMode": "A",
  "matchMode": "contains",
  "checkCount": 5,
  "onFail": { "type": "stop" }
}
```
