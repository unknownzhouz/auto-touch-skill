# 变量、绑定与文本组

变量类型：`text` `number` `position` `area` `picture` `textArray` `numberArray` `time` `timeNow`。`number` 的 `value` 必须是 JSON 数字；`text` 的 `value` 必须是字符串。

变量默认关联当前任务。用户没说全局时，不要写 `scope`，或写 `"scope": "job"`。只有用户明确要求全局变量时，才写 `"scope": "global"`。同一任务包内 `name` 不要重复。省略 `name` 时，运行时名字就是 `var_*` id。

新建变量时按用途选 `type`，不要先建成一种再拿去给另一种字段用：

| 用途 | 必须创建的类型 |
|------|----------------|
| `delayMs`、`loop.varId`、`matchIndex` / `nodeIndex`、`scrollRow.varId`、`arrayIndexVar` | 整数 `number` |
| `click.varId`、`clickContinue.varId`、`swipe.startVarId` / `endVarId` | `position` |
| `clickAreaRandom.varId`、`searchRegionVar` | `area` |
| `clickImage.varId`、`clickFeature.varId`、`when.image.varId`、点对象 `type: image` 的 `varId`、`ai.images[]` | `picture` |
| `clickText.varId` | `text` 或 `number` |
| `listenNotify.varId`、`dialogTip` 输入/单选 `varId`、Excel 读 `saveTo` | `text` 或 `number` |
| `countdown.varId` | `time` |
| 点对象 `type: var` 的 `varId` | `position` |
| `inputText.varId`、`when.text.varId` | `text` `number` `textArray` `numberArray` |
| `openWeb.varId` | `text` `textArray` `numberArray` |
| `extract.saveTo` | `text` `number` `time` `timeNow` `textArray` `numberArray` |
| `http.saveTo` | `text` 或 `number` |
| 普通加减乘除、判断 | 与运算一致：数字运算用 `number`，文字比较用 `text` |

延时、循环这类字段绑到 `text` 变量时，validate 会拒绝。动作使用变量时必须切到对应运行时模式，公开协议用字段形态区分，不要混写。

动作里引用变量有三种写法，按字段类型选，不要混写：

1. 结构绑定写公开 id：`varId` / `saveTo` 填本包声明过的 `var_*`。
2. 同一字段若支持多种取值类型，用字段形态区分：固定数字、随机区间、或 `"var_*"` / `{ "varId": "var_*" }`。
3. 字符串插值写名字：`@{变量名}`。运行时按 `name` 查找当前任务变量或全局变量。名字必须是本包刚声明的变量。

| 写法 | 可用位置 |
|------|----------|
| `@{变量名}` | `inputText.text`、`toast.text`、`clickText.text`、`when.text.text`、点对象 `type: text` 的 `text`、`clickNode` / `extract.mode=node` / `when.node` 的 `packageName` `nodeClass` `nodeId` `nodeText` `nodeDepth`、`http.url` `headers` `params` `body`、`key.count`、`listenNotify.text`、`dialogTip.content`、`email.to` `subject` `content`、`playSound.url` `text`、`excelRead` / `excelWrite` / `shareFile` 的 `path`、Excel `row` / `col` / 写 `value`、`ai.question` `headers`、`variable` 且 `op=set` 的 text `value` |
| 按 id 取值 | `delayMs`、`loop.varId`、`matchIndex` / `nodeIndex`、`inputText.varId`、`clickText.varId`、`when.text.varId`、`openWeb.varId`、`scrollRow.varId`、`variable.varId`、`extract.saveTo`、`click.varId`、`clickContinue.varId`、`swipe.startVarId`/`endVarId`、`clickAreaRandom.varId`、`clickImage.varId`、`clickFeature.varId`、`when.image.varId`、`searchRegionVar`、`arrayIndexVar`、点对象 `varId`、`listenNotify.varId`、`countdown.varId`、`dialogTip` 字段 `varId`、Excel 读 `saveTo`、`http.saveTo` / `parses.saveTo`、`ai.saveTo` / `images` / `parses.saveTo` |
| 按名字读写 | `script` 里 `auto.getVar("变量名")` / `auto.setVar("变量名", 值)` |

有多种类型的字段必须互斥：

| 字段 | 固定 | 随机 | 变量 |
|------|------|------|------|
| `delayMs` | `800` | `[500,1200]` | `"var_wait"`，整数 number |
| `loop` | `{ "count": 3 }` | `{ "min": 2, "max": 5 }` | `{ "varId": "var_times" }`，整数 number |
| `matchIndex` / `nodeIndex` | 整数 | 无 | `"var_idx"`，整数 number |
| `inputText` | `text` | 无；文本组用 `textGroup` | `varId`，`text` `number` 或数组 |
| `clickText` / `when.text` | `text` | 无 | `varId`；仍走 OCR，建议写 `ocrMode`，省略按默认 `A`，不要写 `source: node` |
| `openWeb` | `url` | 无 | `varId`，`text` 或数组 |
| `scrollRow` 且 `scrollType=row` | `row` 目标行 | 无 | `varId`，整数 number。运行时把变量值当当前位置，再按方向加减 `scrollInterval` 后滚动并写回 |
| `click` / `clickContinue` | `x` + `y` | 无 | `varId`，必须是 `position` |
| `swipe` 起点 / 终点 | `startX`+`startY` / `endX`+`endY` | 无 | `startVarId` / `endVarId`，必须是 `position` |
| `clickImage` / `when.image` | `imagePath` | 无 | `varId`，必须是 `picture` |
| `searchRegion` | `[left,top,right,bottom]` | 无 | `searchRegionVar`，必须是 `area` |
| `clickAreaRandom` | `region` | 无 | `varId`，必须是 `area` |
| 数组取值位置 | `arrayIndex` | 无 | `arrayIndexVar`，整数 number |

延时、循环、序号、滚动行如果用变量，`value` 必须是整数，不要写成 `1.5`。

下面这些字段运行时不会替换 `@{变量名}`，不要这样写：`openWeb.url`、`extract.mode=fixed` 的 `text`、`nodeDesc`、`scrollRow` 的定位字段、`variable` 的 number 运算和 `judge`、text `judge` 的 `value`。要用变量打开网页，写 `openWeb.varId`。

## 顶层声明

```json
"variables": [
  { "id": "var_count", "name": "次数", "type": "number", "value": 0 },
  { "id": "var_title", "name": "标题", "type": "text", "value": "" },
  { "id": "var_token", "name": "口令", "type": "text", "value": "", "scope": "global" },
  { "id": "var_tap", "name": "点击点", "type": "position", "x": 540, "y": 1200 },
  { "id": "var_box", "name": "搜索区", "type": "area", "region": [0, 0, 1080, 800] },
  { "id": "var_tpl", "name": "模板", "type": "picture", "imagePath": "images/act_target.png" },
  { "id": "var_words", "name": "词表", "type": "textArray", "items": ["登录", "签到"] },
  { "id": "var_due", "name": "截止", "type": "time", "value": "2026-12-22 09:00:00" },
  { "id": "var_now", "name": "现在", "type": "timeNow" }
],
"textGroups": [
  { "id": "tg_reply", "name": "回复话术", "file": "files/reply_texts.txt" }
]
```

`type=number` 时 `value` 必须是 JSON 数字，不要写成 `"0"` 这种字符串。  
`position` 写像素 `x`+`y`，或写 `region` 表示区域内随机点；二者只写一种。  
`area` 必填像素 `region`。`picture` 可选 `imagePath`。`textArray` / `numberArray` 的 `items` 可省略，按空数组理解。  
`time` 的 `value` 只能是 `yyyy-MM-dd HH:mm:ss`、`yyyy-MM-dd` 或 `HH:mm:ss`。`timeNow` 不要写 `value`。  
`scope` 可选：`job`（默认，只给当前任务用）\| `global`（全局变量，其它任务也能用）。

## 文本组

1. 把多条文案写成 `./task_bundle/files/reply_texts.txt`，UTF-8，一行一条。
2. 顶层声明 `textGroups`，`inputText.textGroup` 引用 `tg_*`。
3. 需要循环取下一条时，把输入放进 `group`，次数按分组循环页写。

```json
{ "id": "act_type", "actionType": "inputText", "textGroup": "tg_reply", "replace": true }
```
