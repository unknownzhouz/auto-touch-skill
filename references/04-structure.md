# 结构、循环与简单条件

## group / loop

分组用 `itemType: "group"`，子节点放在 `actions`。原生允许组内再套 group，导出任务可能带多层分组。  
`loop` 可写在分组或动作上。三种次数写法见 [playbooks/group-loop.md](playbooks/group-loop.md)；省略 `loop` 时按 1 次。

## empty

无载荷。常配合 `when` 做判断占位。

## when（简单条件，无公式）

当前步是否执行，取决于画面上有没有某图 / 某字 / 某色 / 某节点。条件失败则该节点失败，走 `onFail`。

1. 节点条件先 dump，找图先 crop，找色先 `color`。
2. 只判断、不点击：用 `empty` + `when`。
3. 判断通过才点击：把 `when` 写在该动作上。
4. `match` 只用 `all` 或 `any`。不要写 `1|(2&3)`。写作至少 1 条；原生条件列表可保存空数组。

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

| 字段 | 说明 |
|------|------|
| `match` | `all` \| `any`。用户没写时写入 `all`。不要写公式 |
| `items[].type` | `image` \| `text` \| `color` \| `node` |
| `invert` | 可选，`true` 表示取反 |
| `checkCount` | 四类条件都可写。用户没写时写入 `1`。等页面出现时建议 `3 ~ 5` |
| `checkIntervalMs` | 四类条件都可写。用户没写时写入 `500` |
| `matchIndex` | 仅 `image` / `text`。用户没写时写入 `0`。`0` 或 `1` 第一个，`≥ 2` 第 N 个。文字 `-1` 表示最后一个。图条件也可写 `-1`，与原生条件编辑一致。也可写整数 number 变量 `"var_*"` |
| `imagePath` / `varId` | `when.image` 二选一。`varId` 必须是 `picture` |
| `searchRegion` / `searchRegionVar` | 四类条件都可写，二者只写一种。`searchRegionVar` 必须是 `area` |
| `text` / `varId` | `when.text` 二选一。`varId` 可以是 `text` `number` 或数组；仍走 OCR，建议写 `ocrMode`，不要写 `source: node` |
| `ocrMode` | `text` 且走 OCR 时可写，包括写了 `varId`。省略按原生默认 `A`。建议显式写 `A` `B` `D`。`source: "node"` 不要写 |
| `nodeIndex` | 仅 `node`。用户没写时写入 `1`；`0` 也是第一个，`-1` 最后一个。也可写整数 number 变量 `"var_*"` |
| `threshold` | `image` 用户没写时写入 `0.85`；`color` 用户没写时写入 `0.85` |

`node` 条件原生编辑强制 `packageName` + `nodeClass`。写作时仍从 dump 抄 `nodeDepth` 和定位字段。可选 `nodeIndex`、`searchRegion`。`when.color` 的 App 默认匹配度是 `0.85`，和 `clickColor` 的 `0.95` 不同。找色条件同样要写限制区域或指定点。

条件形状示例：

```json
"when": {
  "match": "all",
  "items": [
    { "type": "image", "imagePath": "images/act_ready.png", "threshold": 0.85 },
    { "type": "text", "text": "签到", "source": "ocr", "ocrMode": "A", "matchMode": "contains", "checkCount": 5 },
    { "type": "color", "color": "#22AA66", "x": 120, "y": 340 },
    {
      "type": "node",
      "packageName": "com.example.app",
      "nodeClass": "android.widget.TextView",
      "nodeText": "已签到",
      "textMatch": "exact",
      "nodeDepth": 8,
      "checkCount": 5
    }
  ]
}
```

`nodeDepth: 8` 只是形状示例，真实任务必须抄本次 dump。
