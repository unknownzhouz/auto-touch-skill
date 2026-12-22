# 识别与节点动作

`clickNode` / `scrollRow` 必须先 `tool.py dump-ui --query`，只用 stdout 匹配节点。

## clickImage

| 字段 | 必填 | 说明 |
|------|------|------|
| `imagePath` | 与 `varId` 二选一 | `images/xxx.png` 小图模板；用 crop 返回值 |
| `varId` | 与 `imagePath` 二选一 | 已声明的 `picture` 变量。导入后 `imageType` 走变量 |
| `searchRegion` | 与 `searchRegionVar` 二选一 | `[left,top,right,bottom]`；优先用 crop 返回值 |
| `searchRegionVar` | 与 `searchRegion` 二选一 | 已声明的 `area` 变量 |
| `threshold` | 否 | `0.5`~`0.99`，建议 `0.85` |
| `checkCount` / `checkIntervalMs` | 否 | 重复检测 |
| `duration` | 否 | 找到后按下时长；若填写必须 `< 100`，建议 `80` |

## clickText

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 与 `varId` 二选一 | 目标文字；多关键词用 `@@`。可写 `@{变量名}` |
| `varId` | 与 `text` 二选一 | 已声明的 `text` 或 `number`。导入后按变量取值匹配；仍走 OCR，必须写 `ocrMode`，不要写 `source: node` |
| `source` | 否 | `ocr`（默认）或 `node`。写了 `varId` 时不要写 `node` |
| `matchMode` | 否 | `contains`（默认）\| `exact` \| `similar` |
| `matchIndex` | 否 | 第几个；默认 `1`。`0` 或 `1` 都是第一个，`-1` 最后一个，`≥ 2` 第 N 个。也可写整数 number 变量 `"var_*"` |
| `searchRegion` / `searchRegionVar` | 否 | 限制查找范围，二者只写一种。变量必须是 `area` |
| `ocrMode` | OCR 时必填 | 仅 `source: "ocr"`（默认）可写。必须显式写 `A` `B` `D`。`source: "node"` 不要写 |
| `checkCount` / `checkIntervalMs` / `duration` | 否 | 重试与按下 |

游戏 / WebView / dump 空：用 `source: "ocr"`，并按页面实测写 `ocrMode`。标准控件且 dump 有稳定文字：可先改走 `clickNode`，或试 `source: "node"`。`text` 用完整可见文案；必须整词相等才写 `exact`。

## clickColor

| 字段 | 必填 | 说明 |
|------|------|------|
| `color` | 是 | `#RRGGBB`，用 `tool.py color` 读取 |
| `threshold` | 否 | `0.5`~`0.99`；省略时导入按 `0.95` |
| `searchRegion` / `searchRegionVar` | 否 | 查找区域，二者只写一种。变量必须是 `area` |
| `x`, `y` | 否 | 指定点取色；必须成对出现 |
| `checkCount` / `checkIntervalMs` / `duration` | 否 | 重试与按下 |

## clickNode

运行时必须同时有 `packageName` 和 `nodeClass`。`nodeDepth` 必填，从 dump 的 `depth` 抄写。

先 `dump-ui --query`，从 stdout 选一个匹配节点。优先粘贴 `clickNodeDraft`，再补 `id` / `name` / 流字段。没有 draft 时原样抄 `packageName`、`nodeClass`、`nodeDepth`，以及稳定的 `nodeId` 或 `nodeText` / `nodeDesc`。有稳定 `nodeId` 就优先用 id；无文字的图标按钮用 `nodeDesc`，且不要填 `nodeText`。多个相同节点再写 `nodeIndex` 或 `searchRegion`。不要把完整 `nodes.json` 读进对话，也不要看截图猜这些字段。

| 字段 | 必填 | 说明 |
|------|------|------|
| `packageName` | 是 | dump 的 package |
| `nodeClass` | 是 | dump 的 class |
| `nodeDepth` | 是 | dump 的 depth；根节点为 **1**。可写 `10-15` |
| `nodeId` | 三选一 | resource-id；动态 id / 空 id 不要写 |
| `nodeText` | 三选一 | 控件文字；可写 `@{变量名}` |
| `nodeDesc` | 三选一 | content-desc。仅当 `nodeText` 为空时参与匹配 |
| `textMatch` | 否 | `exact`（默认）\| `contains` |
| `nodeIndex` | 否 | 第几个；默认 `1`。`0` 也是第一个，`-1` 最后一个。也可写整数 number 变量 `"var_*"` |
| `clickMode` | 否 | `gesture`（默认）\| `node` |
| `searchRegion` / `searchRegionVar` | 否 | 限制查找范围，二者只写一种。变量必须是 `area` |
| `checkCount` / `checkIntervalMs` / `duration` | 否 | 重试与按下 |

`nodeId` / `nodeText` / `nodeDesc` 至少填一个。优先粘贴 dump 输出的 `clickNodeDraft`。

```json
{
  "itemType": "action",
  "id": "act_login",
  "actionType": "clickNode",
  "packageName": "com.example.app",
  "nodeClass": "android.widget.Button",
  "nodeId": "com.example.app:id/btn_login",
  "nodeText": "登录",
  "textMatch": "exact",
  "nodeDepth": 12,
  "nodeIndex": 1,
  "clickMode": "gesture",
  "checkCount": 5,
  "checkIntervalMs": 400
}
```

## scrollRow

必须 `packageName` + `nodeClass` + `nodeDepth`。目标应是 dump 里 `scrollable: true` 的列表。不要写 `nodeText`。

| 字段 | 必填 | 说明 |
|------|------|------|
| `packageName`, `nodeClass` | 是 | 滚动控件 |
| `nodeDepth` | 是 | dump 的整数 depth，根节点为 1。不能写 `"10-15"` |
| `nodeId` | 否 | 稳定 resource-id |
| `nodeIndex` | 否 | 省略或 `0` 表示第一个匹配；`≥ 1` 第 N 个。不能写 `-1` |
| `scrollType` | 否 | `row`（默认）\| `page` |
| `row` | 与 `varId` 二选一 | `scrollType=row` 或省略时，固定目标行号 |
| `varId` | 与 `row` 二选一 | 整数 number 变量。导入后走变量控制：运行时把变量值当当前位置，再按方向加减 `scrollInterval` 后滚动并写回 |
| `scrollInterval` | 否 | 一次滚几行 |
| `direction` | 否 | `up` `down` `left` `right` |

失败时改用 `swipe`。
