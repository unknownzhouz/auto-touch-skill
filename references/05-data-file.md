# 变量动作、提取、HTTP、脚本

本页只写数据动作。先声明 `var_*`，再写这些动作。文本组文件缺失时，补 `files/` 下对应 txt。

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

四则运算只用于 `number`。`text` 的 `judge` 只用 `eq` / `ne`。

## extract

| 字段 | 必填 | 说明 |
|------|------|------|
| `mode` | 是 | `ocr` \| `node` \| `fixed` |
| `saveTo` | 是 | 已声明变量。`text` `number` `time` `timeNow` `textArray` `numberArray` |
| `searchRegion` / `searchRegionVar` | 否 | `ocr` 时限制区域，二者只写一种。变量必须是 `area` |
| `arrayIndex` / `arrayIndexVar` | 保存到数组时 | 写入第几个元素。省略按 `1` |
| `timeFormat` | 否 | 保存到时间变量时的解析格式 |
| `ocrMode` | 否 | 仅 `mode=ocr`。省略按原生默认 `A`。建议显式写 `A` `B` `C` `D`。`C` 需要本机已下载模型 C，否则运行会失败 |
| `text` | `mode=fixed` 必填 | 写入固定文字。这里不会替换 `@{变量名}` |
| `packageName` `nodeClass` | `mode=node` 必填 | 原生提取编辑和运行时都要求这两项。先 dump |
| `nodeId` `nodeDepth` | 建议 | 从 dump 抄。原生提取编辑允许为空。不能写 `nodeText` / `nodeDesc` |
| `nodeIndex` | 否 | 省略或 `0` 表示第一个；`-1` 最后一个；`≥ 1` 第 N 个。也可写整数 number 变量 `"var_*"` |

## http

| 字段 | 必填 | 说明 |
|------|------|------|
| `method` | 是 | `get` \| `post` |
| `url` | 是 | 不能为空；可以变量开头 |
| `headers` | 否 | 对象；值只能是字符串、数字或布尔 |
| `body` | 否 | 仅 POST 正文：对象或字符串。GET 不能写 `body`。`contentType=json` 时，字符串按原文发送；对象按字段编码。`form` 时请写对象 |
| `contentType` | 否 | `json` \| `form` |
| `params` | 否 | GET 查询参数。POST 且 `body` 为对象时可与 `body` 一起编码；`body` 为字符串时不要再写 `params` |
| `saveTo` | 否 | 把响应正文写入变量 |
| `timeoutMs` | 否 | 用户没写时写入 `0`，走原生默认；填写时 `1 ~ 50000` |
| `parses` | 否 | 从 JSON 响应取值写入变量，见下表。可与 `saveTo` 同时写 |
| `retryCount` | 否 | 失败重试次数，整数 `≥ 0`。省略按 App 默认 `1` |
| `raw` | 否 | `true` 时保存完整响应：状态码、响应头和响应正文。对应 App「直接返回raw 数据」。省略按 `false`，只保存正文 |

`parses[]` 每项：

| 字段 | 必填 | 说明 |
|------|------|------|
| `path` | 是 | JSON 路径，如 `data.list[0].name`；`""` 表示整个响应 |
| `saveTo` | 是 | 变量 id；`text` `number` 或数组 |
| `mode` | 否 | `replace`（默认）\| `append` |
| `urlDecode` | 否 | `true` 时先做 URL 解码 |

不要把密钥写进公开 bundle，除非用户明确要求且仅本地使用。

## script

| 字段 | 必填 | 说明 |
|------|------|------|
| `code` | 与 `scriptPath` 二选一 | 内联脚本，不超过 32KB |
| `scriptPath` | 与 `code` 二选一 | `files/xxx.js`；文件内容不超过 32KB |
| `timeoutMs` | 否 | 用户没写时写入 App 默认 `30000`，须 `>= 1` |

脚本按变量名读写：`auto.getVar("标题")`、`auto.setVar("标题", "ok")`。名字必须是本包声明的 `name`。日志用 `auto.log(...)`。
复杂逻辑优先可视化节点；不要用 script 绕过 closed 动作。
