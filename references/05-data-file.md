# 变量、提取、文本组、HTTP、脚本

公共字段见 [ir-schema.md](ir-schema.md)。边界见 [constraints.md](constraints.md)。  
文本组步骤见 [playbooks/text-group.md](playbooks/text-group.md)。协议必须 `"1.1"`。  
只开放常用子集。变量类型：`text` `number` `position` `area` `picture` `textArray` `numberArray` `time` `timeNow`。`number` 的 `value` 必须是 JSON 数字；`text` 的 `value` 必须是字符串。

变量默认关联当前任务。用户没说全局时，不要写 `scope`，或写 `"scope": "job"`。只有用户明确要求全局变量时，才写 `"scope": "global"`。同一任务包内 `name` 不要重复。省略 `name` 时，运行时名字就是 `var_*` id。

新建变量时按用途选 `type`，不要先建成一种再拿去给另一种字段用：

| 用途 | 必须创建的类型 |
|------|----------------|
| `delayMs`、`loop.varId`、`matchIndex` / `nodeIndex`、`scrollRow.varId`、`arrayIndexVar` | 整数 `number` |
| `click.varId`、`clickContinue.varId`、`swipe.startVarId` / `endVarId` | `position` |
| `clickAreaRandom.varId`、`searchRegionVar` | `area` |
| `clickImage.varId`、`when.image.varId` | `picture` |
| `clickText.varId` | `text` 或 `number` |
| `inputText.varId`、`when.text.varId` | `text` `number` `textArray` `numberArray` |
| `openWeb.varId` | `text` `textArray` `numberArray` |
| `extract.saveTo` | `text` `number` `time` `timeNow` `textArray` `numberArray` |
| `http.saveTo` | `text` 或 `number` |
| 普通加减乘除、判断 | 与运算一致：数字运算用 `number`，文字比较用 `text` |

延时、循环这类字段绑到 `text` 变量时，validate 会拒绝。导入到 App 时，这些整数 number 会建成数值整型。动作使用变量时必须切到对应运行时模式，公开协议用字段形态区分，不要混写。

动作里引用变量有三种写法，按字段类型选，不要混写：

1. 结构绑定写公开 id：`varId` / `saveTo` 填本包声明过的 `var_*`。
2. 同一字段若支持多种取值类型，用字段形态区分：固定数字、随机区间、或 `"var_*"` / `{ "varId": "var_*" }`。导入时按写出的类型填对应运行时字段。
3. 字符串插值写名字：`@{变量名}`。运行时按 `name` 查找当前任务变量或全局变量。名字必须是本包刚声明的变量。

| 写法 | 可用位置 |
|------|----------|
| `@{变量名}` | `inputText.text`、`toast.text`、`clickText.text`、`when.text.text`、`clickNode` / `extract.mode=node` / `when.node` 的 `packageName` `nodeClass` `nodeId` `nodeText` `nodeDepth`、`http.url` `headers` `params` `body`、`variable` 且 `op=set` 的 text `value` |
| 按 id 取值 | `delayMs`、`loop.varId`、`matchIndex` / `nodeIndex`、`inputText.varId`、`clickText.varId`、`when.text.varId`、`openWeb.varId`、`scrollRow.varId`、`variable.varId`、`extract.saveTo`、`click.varId`、`clickContinue.varId`、`swipe.startVarId`/`endVarId`、`clickAreaRandom.varId`、`clickImage.varId`、`when.image.varId`、`searchRegionVar`、`arrayIndexVar` |
| 按名字读写 | `script` 里 `getVar("变量名")` / `setVar("变量名", 值)` |

有多种类型的字段必须互斥：

| 字段 | 固定 | 随机 | 变量 |
|------|------|------|------|
| `delayMs` | `800` | `[500,1200]` | `"var_wait"`，整数 number |
| `loop` | `{ "count": 3 }` | `{ "min": 2, "max": 5 }` | `{ "varId": "var_times" }`，整数 number |
| `matchIndex` / `nodeIndex` | 整数 | 无 | `"var_idx"`，整数 number |
| `inputText` | `text` | 无；文本组用 `textGroup` | `varId`，`text` `number` 或数组 |
| `clickText` / `when.text` | `text` | 无 | `varId`；仍走 OCR，必须写 `ocrMode`，不要写 `source: node` |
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

文本组文件：UTF-8，一行一条。单文件不超过 1MB、5000 行。`inputText.textGroup` 引用 `tg_*`。
`type=number` 时 `value` 必须是 JSON 数字，不要写成 `"0"` 这种字符串。  
`position` 写像素 `x`+`y`，或写 `region` 表示区域内随机点；二者只写一种。  
`area` 必填像素 `region`。`picture` 可选 `imagePath`。`textArray` / `numberArray` 的 `items` 可省略，按空数组理解。  
`time` 的 `value` 只能是 `yyyy-MM-dd HH:mm:ss`、`yyyy-MM-dd` 或 `HH:mm:ss`。`timeNow` 不要写 `value`。  
`scope` 可选：`job`（默认，只给当前任务用）\| `global`（全局变量，其它任务也能用）。

## variable

| 字段 | 必填 | 说明 |
|------|------|------|
| `varId` | 是 | 已声明的 `var_*`。按该变量 `type` 选 `op` |
| `op` | 是 | `text`/`number`：`set` `judge`；`number` 另可用 `add` `sub` `mul` `div`。`position`：`set` 写 `value:[x,y]`，`judge` 只写固定 `searchRegion`。`area`：`set` 写 `region`，`judge` 用 `left` `top` `right` `bottom` 加像素 `value`。`picture`：`capture` 截屏写入，可带搜索区。`time`：`set` 写时间字符串、`"now"` 或 `targetVarId`；`judge` 用 `eq` `gt` `lt`。`timeNow` 只能 `judge`。数组：`append`、带 `arrayIndex`/`arrayIndexVar` 的 `set`、`judge=contains` |
| `value` | 视类型 | `number` 的 `set` 和四则必须是 JSON 数字；`text` 的 `set` 必须是字符串，可写 `@{变量名}`。`div` 不能为 0。坐标 `set` 写 `[x,y]`。数组 `append`/`set`/`contains` 按元素类型写 |
| `judge` | `op=judge` 时 | `number`：`eq` `ne` `gt` `gte` `lt` `lte`；`text`：`eq` `ne`；`area`：`left` `top` `right` `bottom`；`time`/`timeNow`：`eq` `gt` `lt`；数组：`contains`。坐标判断看是否落在搜索区内，不要写 `judge` |
| `region` / `searchRegion` / `searchRegionVar` | 视类型 | 区域赋值写 `region`。坐标判断只写固定 `searchRegion`。图片截屏可写搜索区，固定矩形与 `searchRegionVar` 只写一种 |
| `targetVarId` | 否 | 时间 `set`/`judge` 对比另一个 `time` 或 `timeNow` |
| `arrayIndex` / `arrayIndexVar` | 数组 `set` 时 | 替换第几个元素。`0` 或 `1` 都是第一个，`-1` 最后一个 |

## extract

| 字段 | 必填 | 说明 |
|------|------|------|
| `mode` | 是 | `ocr` \| `node` \| `fixed` |
| `saveTo` | 是 | 已声明变量。`text` `number` `time` `timeNow` `textArray` `numberArray` |
| `searchRegion` / `searchRegionVar` | 否 | `ocr` 时限制区域，二者只写一种。变量必须是 `area` |
| `arrayIndex` / `arrayIndexVar` | 保存到数组时 | 写入第几个元素。省略按 `1` |
| `timeFormat` | 否 | 保存到时间变量时的解析格式 |
| `ocrMode` | `mode=ocr` 时必填 | 仅 `mode=ocr`。必须显式写 `A` `B` `C` `D`。`C` 需要本机已下载模型 C，否则运行会失败 |
| `text` | `mode=fixed` 必填 | 写入固定文字 |
| `packageName` `nodeClass` `nodeId` `nodeDepth` | `mode=node` 必填 | 先 dump。引擎只按包名、类名、深度、`nodeId` 提取，不能写 `nodeText` / `nodeDesc` |
| `nodeIndex` | 否 | 省略或 `0` 表示第一个；`-1` 最后一个；`≥ 1` 第 N 个。也可写整数 number 变量 `"var_*"` |

## http

| 字段 | 必填 | 说明 |
|------|------|------|
| `method` | 是 | `get` \| `post` |
| `url` | 是 | 必须以 `http://` 或 `https://` 开头 |
| `headers` / `params` | 否 | 对象；值只能是字符串、数字或布尔 |
| `body` | 否 | 仅 POST 正文。GET 不能写 `body`，查询参数放 `params` |
| `contentType` | 否 | `json` \| `form` |
| `saveTo` | 否 | 把响应正文写入变量 |
| `timeoutMs` | 否 | `1 ~ 60000` |

不要把密钥写进公开 bundle，除非用户明确要求且仅本地使用。

## script

| 字段 | 必填 | 说明 |
|------|------|------|
| `code` | 与 `scriptPath` 二选一 | 内联脚本 |
| `scriptPath` | 与 `code` 二选一 | `files/xxx.js`；文件内容不超过 20000 字 |
| `timeoutMs` | 否 | 默认约 30000 |

脚本按变量名读写：`getVar("标题")`、`setVar("标题", "ok")`。名字必须是本包声明的 `name`。  
复杂逻辑优先可视化节点；不要用 script 绕过 closed 动作。
