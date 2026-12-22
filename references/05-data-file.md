# 变量、提取、文本组、HTTP、脚本

公共字段见 [ir-schema.md](ir-schema.md)。边界见 [constraints.md](constraints.md)。  
文本组步骤见 [playbooks/text-group.md](playbooks/text-group.md)。协议必须 `"1.1"`。  
v2 只开放常用子集。变量类型仅 `text` / `number`。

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

文本组文件：UTF-8，一行一条。`inputText.textGroup` 引用 `tg_*`。

## variable

| 字段 | 必填 | 说明 |
|------|------|------|
| `varId` | 是 | 已声明的 `var_*` |
| `op` | 是 | `set` `add` `sub` `mul` `div` `judge` |
| `value` | 是 | 固定值；四则运算必须是数字，`div` 不能为 0 |
| `judge` | `op=judge` 时必填 | `eq` `ne` `gt` `gte` `lt` `lte` |

## extract

| 字段 | 必填 | 说明 |
|------|------|------|
| `mode` | 是 | `ocr` \| `node` \| `fixed` |
| `saveTo` | 是 | 已声明变量 |
| `searchRegion` | 否 | `ocr` 时限制区域 |
| `text` | `mode=fixed` 必填 | 写入固定文字 |
| 节点字段 | `mode=node` 必填 | 同 clickNode：`packageName` + `nodeClass` + `nodeDepth`，先 dump |

## http

| 字段 | 必填 | 说明 |
|------|------|------|
| `method` | 是 | `get` \| `post` |
| `url` | 是 | 必须以 `http://` 或 `https://` 开头 |
| `headers` / `params` | 否 | 对象 |
| `body` | 否 | POST 正文 |
| `contentType` | 否 | `json` \| `form` |
| `saveTo` | 否 | 把响应正文写入变量 |
| `timeoutMs` | 否 | `1 ~ 60000` |

不要把密钥写进公开 bundle，除非用户明确要求且仅本地使用。

## script

| 字段 | 必填 | 说明 |
|------|------|------|
| `code` | 与 `scriptPath` 二选一 | 内联脚本 |
| `scriptPath` | 与 `code` 二选一 | `files/xxx.js` |
| `timeoutMs` | 否 | 默认约 30000 |

复杂逻辑优先可视化节点；不要用 script 绕过 closed 动作。
