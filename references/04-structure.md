# 结构、循环与简单条件

公共字段与分组见 [ir-schema.md](ir-schema.md)。边界见 [constraints.md](constraints.md)。  
分组步骤见 [playbooks/group-loop.md](playbooks/group-loop.md)。条件流程见 [playbooks/when-flow.md](playbooks/when-flow.md)。

## empty

无载荷。常配合 `when` 做判断占位。

## when（简单条件，无公式）

写在节点公共字段上。条件失败则该节点失败，走 `onFail`。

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

| 字段 | 说明 |
|------|------|
| `match` | `all`（默认）\| `any`。不要写公式 |
| `items[].type` | `image` \| `text` \| `color` \| `node` |
| `invert` | 可选，`true` 表示取反 |
| `checkCount` | 四类条件都可写。省略按 `1`，范围 `1 ~ 200` |
| `checkIntervalMs` | 四类条件都可写。省略按 `500`，范围 `1 ~ 60000` |
| `matchIndex` | 仅 `image` / `text`。`0` 或 `1` 第一个，`≥ 2` 第 N 个。文字还可写 `-1` 表示最后一个。也可写整数 number 变量 `"var_*"` |
| `imagePath` / `varId` | `when.image` 二选一。`varId` 必须是 `picture` |
| `searchRegion` / `searchRegionVar` | 四类条件都可写，二者只写一种。`searchRegionVar` 必须是 `area` |
| `text` / `varId` | `when.text` 二选一。`varId` 可以是 `text` `number` 或数组；仍走 OCR，必须写 `ocrMode`，不要写 `source: node` |
| `ocrMode` | `text` 且走 OCR 时必填，包括写了 `varId`。必须显式写 `A` `B` `D`。`source: "node"` 不要写 |
| `nodeIndex` | 仅 `node`。省略按 `1`；`0` 也是第一个，`-1` 最后一个。也可写整数 number 变量 `"var_*"` |

`node` 条件必须带 `packageName` + `nodeClass` + `nodeDepth`，再加 `nodeId` / `nodeText` / `nodeDesc` 之一，先 dump。可选 `nodeIndex`、`searchRegion`。上面的 `nodeDepth: 8` 只是形状示例。`when.color` 省略 `threshold` 时按 `0.95`。

图条件目前把 `matchIndex` 的 `0` / `1` 都当成第一个，不要写 `-1`。页面可能晚出现时，条件上也建议写 `checkCount: 3 ~ 5`。
