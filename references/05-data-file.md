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
| `ocrMode` | `mode=ocr` 时必填 | 仅 `mode=ocr`。必须显式写 `A` `B` `C` `D`。`C` 需要本机已下载模型 C，否则运行会失败 |
| `text` | `mode=fixed` 必填 | 写入固定文字。这里不会替换 `@{变量名}` |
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
| `code` | 与 `scriptPath` 二选一 | 内联脚本，不超过 20000 字 |
| `scriptPath` | 与 `code` 二选一 | `files/xxx.js`；文件内容不超过 20000 字 |
| `timeoutMs` | 否 | 默认约 30000，上限 60000 |

脚本按变量名读写：`auto.getVar("标题")`、`auto.setVar("标题", "ok")`。名字必须是本包声明的 `name`。日志用 `auto.log(...)`。
复杂逻辑优先可视化节点；不要用 script 绕过 closed 动作。
