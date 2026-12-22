# 变量、提取、文本组、HTTP、脚本

公共字段见 [ir-schema.md](ir-schema.md)。边界见 [constraints.md](constraints.md)。  
文本组步骤见 [playbooks/text-group.md](playbooks/text-group.md)。协议必须 `"1.1"`。  
只开放常用子集。变量类型仅 `text` / `number`。`number` 的 `value` 必须是 JSON 数字；`text` 的 `value` 必须是字符串。

## 顶层声明

```json
"variables": [
  { "id": "var_count", "name": "次数", "type": "number", "value": 0 },
  { "id": "var_title", "name": "标题", "type": "text", "value": "" }
],
"textGroups": [
  { "id": "tg_reply", "name": "回复话术", "file": "files/reply_texts.txt" }
]
```

文本组文件：UTF-8，一行一条。单文件不超过 1MB、5000 行。`inputText.textGroup` 引用 `tg_*`。
`type=number` 时 `value` 必须是 JSON 数字，不要写成 `"0"` 这种字符串。

## variable

| 字段 | 必填 | 说明 |
|------|------|------|
| `varId` | 是 | 已声明的 `var_*` |
| `op` | 是 | `set` `add` `sub` `mul` `div` `judge`。`add`/`sub`/`mul`/`div` 只用于 `number` |
| `value` | 是 | 固定值。`number` 的 `set` 和四则运算必须是 JSON 数字；`text` 的 `set` 必须是字符串。`div` 不能为 0 |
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
| `nodeIndex` | 否 | 省略或 `0` 表示第一个；`-1` 最后一个；`≥ 1` 第 N 个 |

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

复杂逻辑优先可视化节点；不要用 script 绕过 closed 动作。
