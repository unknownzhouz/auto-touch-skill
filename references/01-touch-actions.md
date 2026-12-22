# 触控动作

公共字段见 [ir-schema.md](ir-schema.md)。坐标均为采集分辨率下的像素。边界见 [constraints.md](constraints.md)。  
点哪里之前先走 [playbooks/choose-locator.md](playbooks/choose-locator.md)。能识别就不要先估坐标。

## click

| 字段 | 必填 | 说明 |
|------|------|------|
| `x`, `y` | 与 `varId` 二选一 | 像素 |
| `varId` | 与 `x`,`y` 二选一 | 已声明的 `position` 变量。导入后走坐标变量模式 |
| `duration` | 否 | 按下 ms；number 或 `[min,max]`。`>500` 可表示长按 |

## clickContinue

| 字段 | 必填 | 说明 |
|------|------|------|
| `x`, `y` | 与 `varId` 二选一 | 像素 |
| `varId` | 与 `x`,`y` 二选一 | 已声明的 `position` 变量 |
| `clickCount` | 是 | 连续次数 `1 ~ 1000` |
| `intervalMs` | 否 | 两次点击间隔 `1 ~ 60000`；默认按 100 理解 |
| `duration` | 否 | 单次按下时长；**必须小于**间隔，建议 `80` |

## clickArea

覆盖点击：在矩形内按网格依次点。

| 字段 | 必填 | 说明 |
|------|------|------|
| `region` | 是 | `[left,top,right,bottom]` |
| `stepX`, `stepY` | 是 | 网格间距像素，均 `≥ 8`；过小会点数爆炸 |
| `intervalMs` | 否 | 点与点间隔 `1 ~ 60000`；默认按 100 理解 |
| `duration` | 否 | 按下时长；必须小于间隔 |

## clickAreaRandom

| 字段 | 必填 | 说明 |
|------|------|------|
| `region` | 与 `varId` 二选一 | `[left,top,right,bottom]` |
| `varId` | 与 `region` 二选一 | 已声明的 `area` 变量。导入后 `areaMode` 走变量 |
| `clickCount` | 是 | 随机点击次数 `1 ~ 1000` |
| `intervalMs` / `duration` | 否 | 间隔 / 按下时长；按下必须小于间隔 |

## swipe

| 字段 | 必填 | 说明 |
|------|------|------|
| `startX`, `startY` | 与 `startVarId` 二选一 | 起点像素 |
| `startVarId` | 与起点坐标二选一 | 已声明的 `position` 变量 |
| `endX`, `endY` | 与 `endVarId` 二选一 | 终点像素 |
| `endVarId` | 与终点坐标二选一 | 已声明的 `position` 变量 |
| `duration` | 否 | 滑动过程时长 ms，`1 ~ 60000`；起点终点不能相同 |
| `startHoldMs` / `endHoldMs` | 否 | 起点/终点按住 |

## gesture

| 字段 | 必填 | 说明 |
|------|------|------|
| `points` | 是 | ≥2 个 `{x,y,durationMs?}`；各点 `durationMs` 之和 ≤ 60000 |
| `duration` | 否 | 总时长 |
| `reverse` | 否 | 反向回放 |

第一个点的 `durationMs` 导入后会被置 `0`，时长从第二个点开始累计。用 `tool.py gesture --points "x,y;x,y"` 生成点列。

## gestureMulti

至少 2 根手指。每根手指一个对象：

| `type` | 载荷 |
|--------|------|
| `click` | `x,y` + 可选 `duration` `delayMs` |
| `swipe` | `startX,startY,endX,endY` + 可选 `duration` `delayMs` |
| `gesture` | `points` + 可选 `duration` `delayMs` |
| `clickContinue` | `x,y,clickCount` + 可选 `intervalMs` `duration` `delayMs` |

`delayMs` 控制该手指起步时机。双指缩放：两根 `swipe` 同时从中心向外或向内。
