# 触控动作

坐标均为采集分辨率下的像素。能识别就不要先估坐标。

## click

| 字段 | 必填 | 说明 |
|------|------|------|
| `x`, `y` | 与 `varId` 二选一 | 像素 |
| `varId` | 与 `x`,`y` 二选一 | 已声明的 `position` 变量。导入后走坐标变量模式 |
| `duration` | 否 | 按下 ms；number 或 `[min,max]`。用户没写时写入 App 默认 `80`。`>500` 可表示长按 |

## clickContinue

| 字段 | 必填 | 说明 |
|------|------|------|
| `x`, `y` | 与 `varId` 二选一 | 像素 |
| `varId` | 与 `x`,`y` 二选一 | 已声明的 `position` 变量 |
| `clickCount` | 是 | 连续次数 `>= 1` |
| `intervalMs` | 否 | 两次点击间隔 `>= 1`。用户没写时写入 `100` |
| `duration` | 否 | 单次按下时长；**不能大于**间隔。用户没写时写入 `80`。App 导入仍收下超限值，运行时再提示 |

## clickArea

覆盖点击：在矩形内按网格依次点。

| 字段 | 必填 | 说明 |
|------|------|------|
| `region` | 是 | `[left,top,right,bottom]` 像素；右下允许等于分辨率边 |
| `stepX`, `stepY` | 是 | 网格间距像素，均 `≥ 1` |
| `intervalMs` | 否 | 点与点间隔 `>= 1`。用户没写时写入 `100` |
| `duration` | 否 | 按下时长；不能大于间隔。用户没写时写入 `80`。App 导入仍收下超限值，运行时再提示 |

## clickAreaRandom

| 字段 | 必填 | 说明 |
|------|------|------|
| `region` | 与 `varId` 二选一 | `[left,top,right,bottom]` |
| `varId` | 与 `region` 二选一 | 已声明的 `area` 变量。导入后 `areaMode` 走变量 |
| `clickCount` | 是 | 随机点击次数 `>= 1` |
| `intervalMs` / `duration` | 否 | 间隔 / 按下时长；按下不能大于间隔。用户没写时分别写入 `100` / `80` |

## swipe

| 字段 | 必填 | 说明 |
|------|------|------|
| `startX`, `startY` | 与 `startVarId` 二选一 | 起点像素 |
| `startVarId` | 与起点坐标二选一 | 已声明的 `position` 变量 |
| `endX`, `endY` | 与 `endVarId` 二选一 | 终点像素 |
| `endVarId` | 与终点坐标二选一 | 已声明的 `position` 变量 |
| `duration` | 否 | 滑动过程时长 ms。用户没写时写入 App 默认 `1000`。原生编辑器只要求填写；运行时 `<=0` 改 `1000`、超过 `60000` 会夹紧 |
| `startHoldMs` / `endHoldMs` | 否 | 起点/终点按住。用户没写时写入 `0` |

## gesture

| 字段 | 必填 | 说明 |
|------|------|------|
| `points` | 是 | 写作至少 2 个 `{x,y,durationMs?}`；各点 `durationMs` 之和 ≤ 60000。只有 1 个点时 App 仍可导入，运行会失败 |
| `duration` | 否 | 总时长。用户没写且各点也没写 `durationMs` 时写入 `400` |
| `reverse` | 否 | 反向回放。只用于独立 `gesture` 动作。用户没写时写入 `false` |

第一个点的 `durationMs` 导入后会被置 `0`，时长从第二个点开始累计。用 `tool.py gesture --points "x,y;x,y"` 生成点列。

## gestureMulti

至少 1 根手指。每根手指一个对象：

| `type` | 载荷 |
|--------|------|
| `click` | `x,y` + 可选 `duration` `delayMs` |
| `swipe` | `startX,startY,endX,endY` + 可选 `duration` `delayMs` |
| `gesture` | `points` + 可选 `duration` `delayMs`。多指轨迹没有 `reverse` |
| `clickContinue` | `x,y,clickCount` + 可选 `intervalMs` `duration` `delayMs` |

`delayMs` 控制该手指起步时机，用户没写时写入 `0`。手指 `duration` 省略时：点击 / 连点写 `80`，滑动写 `1000`，轨迹写 `400`。双指缩放：两根 `swipe` 同时从中心向外或向内。
