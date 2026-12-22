# Agent 写入约束

写 `script.json` 前先看本页。本页是边界与默认值的唯一说明书。越界值会被 `validate` 判为 error。  
协议见 [ir-schema.md](ir-schema.md)。点哪里见 [playbooks/choose-locator.md](playbooks/choose-locator.md)。

## 写入前核对

1. 坐标是采集分辨率像素，满足 `0 ≤ x < width`、`0 ≤ y < height`。不要写 `x = width` 或百分比。
2. 区域 `[left,top,right,bottom]` 必须 `left < right`、`top < bottom`，宽高至少 2 px，且不越界。
3. 手势 / 按下 / 滑动时长：`1 ~ 60000` ms。`delayMs` 上限 `600000`。
4. 循环次数 `1 ~ 10000`。`checkCount` `1 ~ 200`。连点 / 区域随机次数 `1 ~ 1000`。
5. 改完必须 `validate`。有 error 禁止 pack。

## 触控边界

| 项 | 约束 | 原因 |
|----|------|------|
| `clickContinue` / 区域点击 | `duration` **必须小于** `intervalMs`；省略间隔时按默认 100 ms 比较 | App 要求按下时间小于间隔，否则点击失败率很高 |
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
| `threshold` | `0.5 ~ 0.99`，找图建议 `0.85` |
| `matchIndex` / `nodeIndex` | `-1` 最后一个，`0` 全部，`≥ 1` 第几个。禁止 `-2` 这类值 |
| `clickNode` | 必填 `packageName` + `nodeClass` + `nodeDepth`，再加 `nodeId` / `nodeText` / `nodeDesc` 之一。优先粘贴 dump 的 `clickNodeDraft` |
| `nodeDepth` | 根为 `1`。范围写成 `"10-15"` 且左 ≤ 右。禁止 `0` |
| `nodeText` / `nodeDesc` | 同时填写时运行时只认文字 |
| `textMatch` | 仅在有 `nodeText` 时有意义；默认全匹配 |
| `clickColor` | `x` 与 `y` 必须成对出现 |
| dump 为空 | 不要编造节点字段，改 `clickImage` / `clickText` |

包名必须像 `com.example.app`，先用 `tool.py packages` 核对，不要写应用显示名。

## 应用、设备、数据

| 项 | 约束 |
|----|------|
| `inputText.text` | 非空；与 `textGroup` 只能写一个 |
| `toast.durationMs` | `1 ~ 60000` |
| `openWeb` / `http.url` | 必须以 `http://` 或 `https://` 开头 |
| `volume.percent` | 整数 `0 ~ 100` |
| `vibrate` | `durationMs 50~30000`，`count 1~100`，`intervalMs 1~60000` |
| `variable` 四则运算 | `value` 必须是数字；`div` 禁止 `0` |
| `http.timeoutMs` / `script.timeoutMs` | `1 ~ 60000` |
| `script` | `code` 与 `scriptPath` 只能写一个；内联代码 ≤ 20000 字 |
| `when.items` | `1 ~ 8` 条；只用 `all` / `any` |
| 顶层 `items` | `1 ~ 300` |

HTTP 密钥、账号口令不要写进公开 bundle，除非用户明确要求且仅本地使用。

## 模板图

- 只放小图到 `images/`，路径 `images/<name>.png`
- 全屏截图放 `.capture/`
- 模板超过约 2MB 会 warning，通常说明裁得太大

## 推荐默认值（用户没指定时）

| 字段 | 建议 |
|------|------|
| 点击 `duration` | `80` |
| 连点 `intervalMs` | `100`，且 `duration` 用 `80` |
| 滑动 `duration` | `300 ~ 500` |
| 找图 `threshold` | `0.85` |
| 找图 / 找字 / 节点 `checkCount` | `3 ~ 5` |
| 节点 `clickMode` | `gesture` |
