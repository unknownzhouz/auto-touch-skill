# 变量、提取、文本组、HTTP、脚本

公共字段见 [ir-schema.md](ir-schema.md)。边界见 [constraints.md](constraints.md)。  
文本组步骤见 [playbooks/text-group.md](playbooks/text-group.md)。协议必须 `"1.1"`。  
只开放常用子集。变量类型仅 `text` / `number`。`number` 的 `value` 必须是 JSON 数字；`text` 的 `value` 必须是字符串。

变量默认关联当前任务。用户没说全局时，不要写 `scope`，或写 `"scope": "job"`。只有用户明确要求全局变量时，才写 `"scope": "global"`。同一任务包内 `name` 不要重复。省略 `name` 时，运行时名字就是 `var_*` id。

动作里引用变量有三种写法，按字段类型选，不要混写：

1. 结构绑定写公开 id：`varId` / `saveTo` 填本包声明过的 `var_*`。
2. 同一字段若支持多种取值类型，用字段形态区分：固定数字、随机区间、或 `"var_*"` / `{ "varId": "var_*" }`。导入时按写出的类型填对应运行时字段。
3. 字符串插值写名字：`@{变量名}`。运行时按 `name` 查找当前任务变量或全局变量。名字必须是本包刚声明的变量。

| 写法 | 可用位置 |
|------|----------|
| `@{变量名}` | `inputText.text`、`toast.text`、`clickText.text`、`when.text.text`、`clickNode` / `extract.mode=node` / `when.node` 的 `packageName` `nodeClass` `nodeId` `nodeText` `nodeDepth`、`http.url` `headers` `params` `body`、`variable` 且 `op=set` 的 text `value` |
| 按 id 取值 | `delayMs`、`loop.varId`、`matchIndex` / `nodeIndex`、`inputText.varId`、`clickText.varId`、`when.text.varId`、`openWeb.varId`、`scrollRow.varId`、`variable.varId`、`extract.saveTo` |
| 按名字读写 | `script` 里 `getVar("变量名")` / `setVar("变量名", 值)` |

有多种类型的字段必须互斥：

| 字段 | 固定 | 随机 | 变量 |
|------|------|------|------|
| `delayMs` | `800` | `[500,1200]` | `"var_wait"`，整数 number |
| `loop` | `{ "count": 3 }` | `{ "min": 2, "max": 5 }` | `{ "varId": "var_times" }`，整数 number |
| `matchIndex` / `nodeIndex` | 整数 | 无 | `"var_idx"`，整数 number |
| `inputText` | `text` | 无；文本组用 `textGroup` | `varId`，text 或 number |
| `clickText` / `when.text` | `text` | 无 | `varId`；仍走 OCR，必须写 `ocrMode`，不要写 `source: node` |
| `openWeb` | `url` | 无 | `varId`，必须是 text |
| `scrollRow` 且 `scrollType=row` | `row` 目标行 | 无 | `varId`，整数 number。运行时把变量值当当前位置，再按方向加减 `scrollInterval` 后滚动并写回 |

延时、循环、序号、滚动行如果用变量，`value` 必须是整数，不要写成 `1.5`。

下面这些字段运行时不会替换 `@{变量名}`，不要这样写：`openWeb.url`、`extract.mode=fixed` 的 `text`、`nodeDesc`、`scrollRow` 的定位字段、`variable` 的 number 运算和 `judge`、text `judge` 的 `value`。要用变量打开网页，写 `openWeb.varId`。

## 顶层声明

```json
"variables": [
  { "id": "var_count", "name": "次数", "type": "number", "value": 0 },
  { "id": "var_title", "name": "标题", "type": "text", "value": "" },
  { "id": "var_token", "name": "口令", "type": "text", "value": "", "scope": "global" }
],
"textGroups": [
  { "id": "tg_reply", "name": "回复话术", "file": "files/reply_texts.txt" }
]
```

文本组文件：UTF-8，一行一条。单文件不超过 1MB、5000 行。`inputText.textGroup` 引用 `tg_*`。
`type=number` 时 `value` 必须是 JSON 数字，不要写成 `"0"` 这种字符串。  
`scope` 可选：`job`（默认，只给当前任务用）\| `global`（全局变量，其它任务也能用）。

## variable

| 字段 | 必填 | 说明 |
|------|------|------|
| `varId` | 是 | 已声明的 `var_*` |
| `op` | 是 | `set` `add` `sub` `mul` `div` `judge`。`add`/`sub`/`mul`/`div` 只用于 `number` |
| `value` | 是 | `number` 的 `set` 和四则运算必须是 JSON 数字；`text` 的 `set` 必须是字符串，可写 `@{变量名}`。`div` 不能为 0。`judge` 的 `value` 仍是固定值 |
| `judge` | `op=judge` 时必填 | `number` 可用 `eq` `ne` `gt` `gte` `lt` `lte`；`text` 只用 `eq` `ne` |

## extract

| 字段 | 必填 | 说明 |
|------|------|------|
| `mode` | 是 | `ocr` \| `node` \| `fixed` |
| `saveTo` | 是 | 已声明变量 |
| `searchRegion` | 否 | `ocr` 时限制区域 |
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
