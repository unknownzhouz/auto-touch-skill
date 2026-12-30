# Agent 写入约束

写 `script.json` 前先看本页。本页是 **Skill 写作** 的边界与默认值说明书。新建包或加了 `--strict` 时，越界值会被 `validate` 判为 error，禁止 pack。

App 导入更宽：手势不足 2 点、贴边坐标、阈值 100%、按下时长不小于间隔这类值，只要能落成原生任务就会导入；运行时再失败提示。导入真正要拦的是缺图、悬空引用、未知字段这类会丢数据的问题。

改 App 导出包（`taskId > 0`）且未加 `--strict` 时，`validate` 会把这类 App 能保存的原值降为 `APP_VALUE` warning，避免逼你改用户在 App 里手调的步骤。本页规则仍适用于你新写或改动的步骤。越界坐标会原样往返：App 导出不会夹紧到屏幕内。

## 写入前核对

1. 坐标是采集分辨率像素，满足 `0 ≤ x ≤ width`、`0 ≤ y ≤ height`。不要写百分比。原生坐标编辑允许 100%，对应 `x = width`。
2. 区域 `[left,top,right,bottom]` 必须 `left ≤ right`、`top ≤ bottom`。左上满足 `left ≥ 0`、`top ≥ 0`，右下允许贴边：`right ≤ width`、`bottom ≤ height`。满屏可写 `[0,0,width,height]`。
3. 手势时长：`1 ~ 60000` ms。滑动编辑器只要求填写时长，运行时 `<=0` 改 `1000`、`>=60000` 夹紧。点击按下时长上限 `60000`。`delayMs` 只能是固定数字、`[min,max]` 或整数 number 变量 `"var_*"`，三者只写一种。原生延时框可保存任意整数。
4. 循环固定次数 `>= 1`。随机循环 `min >= 0` 且 `min < max`。`loop` 只能是固定 `count`、随机 `min+max` 或整数 number 变量 `varId` 三者之一，变量按 id 关联。`checkCount` / `checkIntervalMs` 按原生检查对话框，写成整数 / 数字即可。
5. 连点 / 区域点击若写了 `intervalMs`，按原生编辑器比较 `duration`。找图 / 找字 / 找色 / 节点点击的公开协议不带间隔，不要用默认 100 ms 去卡 `duration`。多指连点的按下必须小于间隔。
6. 手势各点 `durationMs` 之和不能超过 60000。
7. `taskName` 不能包含 `/` 或 `\`。`protocolVersion` 固定 `"1.1"`，manifest 与 script 必须一致。`script.resolution` 必填，宽高都是 `1 ~ 9999`。`taskId` 可选，必须是 `>= 0` 的整数；新建写 `0`，从 App 导出的包保留原值。`launchType` 只能是 `immediate` 或 `homeFirst`：第一步是 `openApp`、或用户要求每次从桌面开始时写 `homeFirst`；用户要求从当前界面开始、或任务依赖当前页时写 `immediate`。用户没说且任务不依赖当前页时，也优先 `homeFirst`。`init` / `pack` 漏写时会补成 `immediate`，需要先回桌面时必须显式写出 `homeFirst`。改导出包时保留原值，除非用户要求改。
8. 改完必须 `validate`。有 error 禁止 pack。`APP_VALUE` warning 不阻止 pack。

## 触控边界

| 项 | 约束 | 原因 |
|----|------|------|
| `clickContinue` / 区域点击 | `duration` **不能大于** `intervalMs`；省略间隔时按默认 100 ms 比较 | 原生编辑器只拒绝按下时间大于间隔 |
| 找图 / 找字 / 找色 / 节点点击 | `duration` 建议 `80`；公开协议不写间隔，校验不按默认 100 ms 拒绝 | 原生间隔可在编辑器里改，导出不会带回 `intervalMs` |
| `clickArea` | **必填** `stepX`、`stepY`，且都 `≥ 1` | 运行时步长 `≤ 0` 直接失败 |
| `swipe` | 写作建议 `duration ≥ 1` | 原生滑动编辑器只要求填写执行时长，运行时再夹紧 |
| `gesture` | 点数至少 `2` | 少于 2 个点运行失败 |
| `gestureMulti` | 至少 1 根手指；每根手指的点也要在屏幕内 | 空手指列表无法执行 |
| 坐标 | 禁止 `0.5` 这种比例值，禁止内部字段 `axisX` | 公开协议只用像素 `x/y` |

长按：`duration > 500` 可表示长按，但仍不得超过 `60000`，连点场景还不能大于间隔。

## 识别与节点

| 项 | 约束 |
|----|------|
| `threshold` | `0.5 ~ 1.0`。用户没写时必须写入 App 默认值：找图 / `when.image` / `when.color` 为 `0.85`，`clickColor` 为 `0.95`。原生相似度滑条允许 100 |
| `clickText.matchIndex` | 默认 `1`。`0` 或 `1` 都是第一个，`-1` 最后一个，`≥ 2` 第 N 个。原生序号框可保存任意整数。也可写整数 number 变量 `"var_*"` |
| `when.text.matchIndex` | 省略按 `0`，同样是第一个。`-1` 最后一个，`≥ 2` 第 N 个。原生条件编辑可保存任意整数。也可写 `"var_*"` |
| `when.image.matchIndex` | 省略按 `0`。`0` / `1` 第一个，`≥ 2` 第 N 个。原生条件编辑可保存 `-1` 和其它整数。也可写 `"var_*"` |
| `clickNode.nodeIndex` / `when.node.nodeIndex` | 默认 `1`。`0` 也是第一个，`-1` 最后一个。也可写 `"var_*"` |
| `extract.nodeIndex` | 省略或 `0` 表示第一个，`-1` 最后一个，`≥ 1` 第 N 个。也可写 `"var_*"` |
| `scrollRow.nodeIndex` | 省略或 `0` 表示第一个，`≥ 1` 第 N 个。禁止 `-1` |
| `clickNode` | 原生节点编辑只强制 `nodeClass`。写作时仍应从 dump 抄 `packageName`、`nodeDepth` 和定位字段。优先粘贴 dump 的 `clickNodeDraft` |
| `extract.mode=node` | 原生提取编辑强制 `packageName` + `nodeClass`。运行时也要求这两项。`nodeId` / `nodeDepth` 建议从 dump 抄 |
| `nodeDepth` | 根为 `1`。原生深度框允许空、`0` 和 `"10-15"`。`scrollRow` 必须是整数 |
| `nodeText` / `nodeDesc` | 同时填写时运行时只认文字 |
| `textMatch` | 仅在有 `nodeText` 时有意义；默认全匹配 |
| `clickColor` / `when.color` | 必须写限制区域或指定点。`x` 与 `y` 必须成对出现 |
| `ocrMode` | 省略时按原生默认 `A`。建议显式写：`clickText` / `when.text` 用 `A` `B` `D`；`extract.mode=ocr` 用 `A` `B` `C` `D`。`source=node`、`extract.mode=node|fixed` 禁止写 |
| dump 为空 | 不要编造节点字段，改 `clickImage` / `clickText` |

包名写设备上的真实包名，先用 `tool.py packages` 核对，不要写应用显示名。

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
| `openWeb` / `http.url` | 不能为空。`http.url` 可以变量开头；`openWeb.url` 不会替换 `@{变量名}` |
| `volume.percent` | 整数 `0 ~ 100` |
| `vibrate` | 按原生编辑器，写成数字 / 整数即可；超出设备常用范围时运行时会夹紧 |
| `variable` | `add`/`sub`/`mul`/`div` 只用于 `number`；`text` 的 `judge` 只用 `eq`/`ne`。四则 `value` 必须是数字；`div` 禁止 `0` |
| `variables[].type` | 按用途创建：延时、循环、序号、滚动行、数组下标只能是整数 `number`；坐标/区域/图片/数组/时间按字段要求建对应类型。不要把延时变量建成 `text` |
| `variables[].scope` | 省略或 `job`：关联当前任务。只有用户明确要求全局变量时才写 `global`。同一包内 `name` 不能重复 |
| `@{变量名}` | 只能写在会插值的字符串字段；`name` 必须本包已声明。`openWeb.url`、`extract.mode=fixed` 的 `text` 不会替换插值 |
| `http` | GET 不能带 `body`。`headers` / `params` 的值只能是字符串、数字或布尔 |
| `http.timeoutMs` | 省略或 `0` 表示走原生默认；填写时须 `1 ~ 50000` |
| `script.timeoutMs` | `>= 1` |
| `script` | `code` 与 `scriptPath` 只能写一个；代码不超过 32KB，与 App 脚本编辑一致 |
| `when.items` | 写作至少 `1` 条；`match` 用 `all` / `any` / `expr`。`expr` 只含 1 起的序号、`&`、`\|`、括号，序号不超出 `items`。原生条件列表可保存空数组 |
| `when.*.checkCount` / `checkIntervalMs` | 与动作相同，写成整数 / 数字。条件省略时分别按 `1` 和 `500` |

HTTP 密钥、账号口令不要写进公开 bundle，除非用户明确要求且仅本地使用。

## 模板图

- 只放小图到 `images/`，路径 `images/<name>.png`
- 全屏截图放 `.capture/`
- 模板必须是真实 PNG
- 模板超过约 2MB 会 warning，通常说明裁得太大
- `files/` 下文本须为 UTF-8
- `protocolVersion` 固定 `"1.1"`，manifest 与 script 必须一致

## 用户没指定时写入的 App 默认值

用户没说具体数值时，不要省略这些字段，按 App 默认值写入。`pack` 也会补齐漏写项，但生成时就要写上，避免后续映射对不上。

| 动作 / 条件 | 用户没写时写入 |
|-------------|---------------|
| 公共 `delayMs` | `0`。公开包按 `0` 导入落地 |
| `click` / 识别点击 / 连点 / 区域点击 `duration` | `80` |
| `clickContinue` / `clickArea` / `clickAreaRandom` `intervalMs` | `100` |
| `swipe` `duration` | `1000`；`startHoldMs` / `endHoldMs` 写 `0` |
| `gesture` `duration` | `400`。各点都没写 `durationMs` 时用这个总时长 |
| `gesture` `reverse` | `false`。只写在独立 `gesture` 动作上 |
| `gestureMulti` 手指 `delayMs` | `0` |
| `gestureMulti` 点击 / 连点手指 `duration` | `80` |
| `gestureMulti` 滑动手指 `duration` | `1000` |
| `gestureMulti` 轨迹手指 `duration` | `400`。多指手指不要写 `reverse` |
| `clickImage` / `when.image` `threshold` | `0.85` |
| `clickColor` `threshold` | `0.95` |
| `when.color` `threshold` | `0.85` |
| 找图 / 找字 / 找色 / 节点 的 `checkCount` / `checkIntervalMs` | `1` / `500`。等页面出现时可改成 `3 ~ 5` |
| `when` 条件的 `checkCount` / `checkIntervalMs` | `1` / `500`。等页面出现时建议 `3 ~ 5` |
| `clickText.matchIndex` / `clickNode.nodeIndex` / `when.node.nodeIndex` | `1` |
| `when.image` / `when.text` `matchIndex` | `0` |
| `clickText` / `when.text` `source` / `matchMode` | `ocr` / `contains`。走 OCR 时建议显式写 `ocrMode`，省略按原生默认 `A` |
| `clickNode` / `when.node` `textMatch` / `clickMode` | 有 `nodeText` 时 `exact`；`clickMode` 为 `gesture` |
| `scrollRow` | `nodeIndex: 0`，`scrollType: row`，`direction: down`，`scrollInterval: 1` |
| `inputText.replace` | `true` |
| `toast.waitFinish` | `false` |
| `vibrate` | `durationMs: 1000`，`count: 1`，`intervalMs: 100` |
| `http.timeoutMs` | `0`，走原生默认 |
| `http.retryCount` | `1` |
| `script.timeoutMs` | `30000` |
| `when.match` | `all` |
| `slide` / `mergeSlide` `duration` | `800` |
| `slide` 点 `holdMs`；`mergeSlide` `startHoldMs` / `endHoldMs` | `80` |
| `clickFeature` `threshold` / `duration` | `0.85` / `80` |
| `gestureGroup.mode` | `sequence` |
| `globalMonitor` | `mode: start`，`sync: false`，`checkIntervalMs: 1500` |
| `listenNotify` | `matchMode: contains`，`timeoutSec: 180`，`clickNotify: false` |
| `countdown` | `then: pause`，`showUi: true` |
| `excelRead` / `excelWrite` | `format: xls`，`rowMode: fixed` |
| `email` | `smtpPort: 465`，`ssl: true` |
| `playSound` | `source: preset`，`sound: 1`，`count: 1`，`intervalMs: 500`，`waitFinish: true` |
| `ai` | `provider: deepseek`，`mode: text` |
| `launchType` | 第一步是 `openApp` 或要从桌面开始：`homeFirst`。从当前界面开始：`immediate`。`init` / `pack` 漏写时补 `immediate` |
