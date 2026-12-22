# Playbook：条件 when

字段见 [04-structure.md](../04-structure.md)。边界见 [constraints.md](../constraints.md)。协议必须 `"1.1"`。

## 何时用

- 当前步是否执行，取决于画面上有没有某图 / 某字 / 某色 / 某节点
- 条件失败则该节点失败，走 `onFail`

## 步骤

1. 先 [choose-locator.md](choose-locator.md) 确认条件类型：节点先 dump，找图先 crop，找色先 `color`。
2. 只判断、不点击：用 `empty` + `when`。
3. 判断通过才点击：把 `when` 写在该动作上。
4. `match` 只用 `all` 或 `any`。不要写 `1|(2&3)`。
5. 条件最多 8 条。`invert: true` 表示取反。
6. 四类条件都可写 `checkCount` / `checkIntervalMs`。省略时分别按 `1` 和 `500`。等页面出现时建议 `checkCount: 3 ~ 5`。
7. 图、文条件可写 `matchIndex`：`0` / `1` 第一个，`≥ 2` 第 N 个。文字条件 `-1` 是最后一个。图条件先不要写 `-1`。
8. 文字条件在 `source: "ocr"`（默认）时必须写 `ocrMode`：`A` `B` `D`。`source: "node"` 不要写。
9. 节点条件同样要 `packageName` + `nodeClass` + `nodeDepth`。多个同类节点用 `nodeIndex`。
10. `validate` → `pack`。

```json
{
  "itemType": "action",
  "id": "act_if_signed",
  "actionType": "empty",
  "name": "已签到则跳过",
  "when": {
    "match": "all",
    "items": [
      { "type": "text", "text": "已签到", "source": "ocr", "ocrMode": "A", "matchMode": "contains", "checkCount": 5 }
    ]
  },
  "onSuccess": { "type": "goto", "target": "act_done" },
  "onFail": { "type": "next" }
}
```
