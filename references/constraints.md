# Agent 写入约束

写 `script.json` 前先看本页。本页是边界与默认值的唯一说明书。越界值会被 `validate` 判为 error。

## 写入前核对

1. 坐标是采集分辨率像素，满足 `0 ≤ x < width`、`0 ≤ y < height`。不要写 `x = width` 或百分比。
2. 区域 `[left,top,right,bottom]` 必须 `left < right`、`top < bottom`，宽高至少 2 px。左上满足 `left ≥ 0`、`top ≥ 0`，右下允许贴边：`right ≤ width`、`bottom ≤ height`。满屏可写 `[0,0,width,height]`。
3. 手势 / 按下 / 滑动时长：`1 ~ 60000` ms。`delayMs` 上限 `600000`。`delayMs` 只能是固定数字、`[min,max]` 或整数 number 变量 `"var_*"`，三者只写一种。
4. 循环次数 `1 ~ 10000`。`loop` 只能是固定 `count`、随机 `min+max` 或整数 number 变量 `varId` 三者之一，变量按 id 关联。`checkCount` `1 ~ 200`。`checkIntervalMs` `1 ~ 60000`。连点 / 区域随机次数 `1 ~ 1000`。
5. 连点 / 区域点击 `intervalMs` `1 ~ 60000`。找图 / 找字 / 节点点击若写了 `duration`，必须小于默认间隔 100 ms。
6. 手势各点 `durationMs` 之和不能超过 60000。全部节点（含组内）不超过 300。
7. `taskName` 不能包含 `/` 或 `\`。`protocolVersion` 固定 `"1.1"`，manifest 与 script 必须一致。`script.resolution` 必填，宽 `1 ~ 20000`，高 `1 ~ 9999`。`taskId` 可选，必须是 `>= 0` 的整数；新建写 `0`，从 App 导出的包保留原值。
8. 改完必须 `validate`。有 error 禁止 pack。

## 触控边界

| 项 | 约束 | 原因 |
|----|------|------|
| `clickContinue` / 区域点击 | `duration` **必须小于** `intervalMs`；省略间隔时按默认 100 ms 比较。`intervalMs` 上限 60000 | App 要求按下时间小于间隔，否则点击失败率很高 |
| 找图 / 找字 / 找色 / 节点点击 | 若写 `duration`，必须 `< 100`，建议 `80` | 导入校验按默认间隔 100 ms 比较 |
| `clickArea` | **必填** `stepX`、`stepY`，且都 `≥ 8` | 运行时步长 `≤ 0` 直接失败 |
| `clickArea` 网格点数 | `(宽/stepX+1) * (高/stepY+1) ≤ 2000` | 步长过小会点成千上万次 |
| `swipe` | 起点终点不能相同；`duration ≥ 1` | 零位移滑动无意义 |
| `gesture` | 点数 `2 ~ 120` | 点列过长难跑也难校验 |
| `gestureMulti` | 手指 `2 ~ 10`；每根手指的点也要在屏幕内 | 超出常见触控点数 |
| 坐标 | 禁止 `0.5` 这种比例值，禁止内部字段 `axisX` | Public Schema 只用像素 `x/y` |

长按：`duration > 500` 可表示长按，但仍不得超过 `60000`，连点场景还要小于间隔。

## 识别与节点

| 项 | 约束 |
|----|------|
| `threshold` | `0.5 ~ 0.99`。找图省略时按 `0.85`；`clickColor` / `when.color` 省略时按 `0.95` |
| `clickText.matchIndex` | 默认 `1`。`0` 或 `1` 都是第一个，`-1` 最后一个，`≥ 2` 第 N 个。禁止 `-2`。也可写整数 number 变量 `"var_*"` |
| `when.text.matchIndex` | 省略按 `0`，同样是第一个。`-1` 最后一个，`≥ 2` 第 N 个。禁止 `-2`。也可写 `"var_*"` |
| `when.image.matchIndex` | 省略按 `0`。`0` / `1` 第一个，`≥ 2` 第 N 个。禁止 `-1` 和 `-2`。也可写 `"var_*"` |
| `clickNode.nodeIndex` / `when.node.nodeIndex` | 默认 `1`。`0` 也是第一个，`-1` 最后一个。也可写 `"var_*"` |
| `extract.nodeIndex` | 省略或 `0` 表示第一个，`-1` 最后一个，`≥ 1` 第 N 个。也可写 `"var_*"` |
| `scrollRow.nodeIndex` | 省略或 `0` 表示第一个，`≥ 1` 第 N 个。禁止 `-1` |
| `clickNode` | 必填 `packageName` + `nodeClass` + `nodeDepth`，再加 `nodeId` / `nodeText` / `nodeDesc` 之一。优先粘贴 dump 的 `clickNodeDraft` |
| `extract.mode=node` | 必填 `packageName` + `nodeClass` + `nodeId` + `nodeDepth`。不能按文字或描述提取 |
| `nodeDepth` | 根为 `1`。`clickNode` / `when.node` / `extract` 可写 `"10-15"` 且左 ≤ 右。`scrollRow` 必须是整数。禁止 `0` |
| `nodeText` / `nodeDesc` | 同时填写时运行时只认文字 |
| `textMatch` | 仅在有 `nodeText` 时有意义；默认全匹配 |
| `clickColor` | `x` 与 `y` 必须成对出现 |
| `ocrMode` | OCR 路径必填。`clickText` / `when.text` 在 `source=ocr`（默认）或使用 `varId` 时必须写 `A` `B` `D`；`extract.mode=ocr` 必须写 `A` `B` `C` `D`。`source=node`、`extract.mode=node|fixed` 禁止写 |
| dump 为空 | 不要编造节点字段，改 `clickImage` / `clickText` |

包名必须像 `com.example.app`，先用 `tool.py packages` 核对，不要写应用显示名。

## 应用、设备、数据

| 项 | 约束 |
|----|------|
| `inputText` | `text`、`textGroup`、`varId` 只能写一个 |
| `clickText` / `when.text` | `text` 与 `varId` 只能写一个 |
| `openWeb` | `url` 与 `varId` 只能写一个；`varId` 必须是 `text` 或数组。数组再写 `arrayIndex` 或 `arrayIndexVar` |
| `click` / `clickContinue` | `x,y` 与 `varId` 只能写一种；`varId` 必须是 `position` |
| `swipe` | 起点 `startX,startY` 与 `startVarId`、终点 `endX,endY` 与 `endVarId` 各自只写一种 |
| `clickImage` / `when.image` | `imagePath` 与 `varId` 只能写一种；`varId` 必须是 `picture` |
| `searchRegion` / `searchRegionVar` | 只能写一种；变量必须是 `area` |
| `clickAreaRandom` | `region` 与 `varId` 只能写一种；`varId` 必须是 `area` |
| `scrollRow.row` / `varId` | `scrollType=row` 时二选一；`varId` 必须是整数 number |
| `toast.durationMs` | `1 ~ 60000` |
| `openWeb` / `http.url` | 必须以 `http://` 或 `https://` 开头 |
| `volume.percent` | 整数 `0 ~ 100` |
| `vibrate` | `durationMs 50~30000`，`count 1~100`，`intervalMs 1~60000` |
| `variable` | `add`/`sub`/`mul`/`div` 只用于 `number`；`text` 的 `judge` 只用 `eq`/`ne`。四则 `value` 必须是数字；`div` 禁止 `0` |
| `variables[].type` | 按用途创建：延时、循环、序号、滚动行、数组下标只能是整数 `number`；坐标/区域/图片/数组/时间按字段要求建对应类型。不要把延时变量建成 `text` |
| `variables[].scope` | 省略或 `job`：关联当前任务。只有用户明确要求全局变量时才写 `global`。同一包内 `name` 不能重复 |
| `@{变量名}` | 只能写在会插值的字符串字段；`name` 必须本包已声明。`openWeb.url`、`extract.mode=fixed` 的 `text` 不会替换插值 |
| `http` | GET 不能带 `body`。`headers` / `params` 的值只能是字符串、数字或布尔 |
| `http.timeoutMs` / `script.timeoutMs` | `1 ~ 60000` |
| `script` | `code` 与 `scriptPath` 只能写一个；内联代码 ≤ 20000 字 |
| `when.items` | `1 ~ 8` 条；只用 `all` / `any` |
| `when.*.checkCount` / `checkIntervalMs` | 与动作相同：`checkCount` `1 ~ 200`，间隔 `1 ~ 60000`。条件省略时分别按 `1` 和 `500` |
| 顶层 `items` / 全部节点 | `1 ~ 300`，含组内子节点 |

HTTP 密钥、账号口令不要写进公开 bundle，除非用户明确要求且仅本地使用。

## 模板图

- 只放小图到 `images/`，路径 `images/<name>.png`
- 全屏截图放 `.capture/`
- 模板必须是真实 PNG；超过 8MB 或边长超过 4096 是 error
- 模板超过约 2MB 会 warning，通常说明裁得太大
- `files/` 下文本须为 UTF-8，单文件不超过 1MB、5000 行
- `manifest.json` / `script.json` 各自不超过 2MB
- `protocolVersion` 固定 `"1.1"`，manifest 与 script 必须一致
- 打包条目不超过 256，解压后体积不超过 64MB

## 推荐默认值（用户没指定时）

| 字段 | 建议 |
|------|------|
| 点击 `duration` | `80` |
| 连点 `intervalMs` | `100`，且 `duration` 用 `80` |
| 滑动 `duration` | `300 ~ 500` |
| 找图 `threshold` | `0.85` |
| 找色 `threshold` | `0.95` |
| 找图 / 找字 / 节点 `checkCount` | `3 ~ 5` |
| 等页面出现的 `when` `checkCount` | `3 ~ 5`；间隔可省略，按 `500` |
| 节点 `clickMode` | `gesture` |
