# 拖拽与合成拖拽

坐标、区域一律采集分辨率像素。起点、终点按 [choose-locator.md](playbooks/choose-locator.md) 分别定位。两个固定坐标之间的普通滑动用 `swipe`，见 [01-touch-actions.md](01-touch-actions.md)。

样例：[slide-drag](../examples/slide-drag/)。

## 点对象（slide / mergeSlide 共用）

拖拽的起点、途经点、终点、合成目标都写成「点对象」，用 `type` 区分定位方式：

| `type` | 字段 | 说明 |
|--------|------|------|
| `fixed` | `x` `y` | 固定坐标 |
| `var` | `varId` | `position` 变量 |
| `move` | `dx` `dy` | 相对上一个点移动的像素，可为负。只能用在 `via` / `end`，不能当起点 |
| `image` | `imagePath` 或 `varId`、`threshold`、`searchRegion` / `searchRegionVar` | 找图，取匹配中心。`varId` 必须是 `picture` |
| `text` | `text` 或 `varId`、`matchMode`、`matchIndex`、`ocrMode`、`searchRegion` / `searchRegionVar` | OCR 找字 |
| `color` | `color`、`threshold`、`x`+`y` 或 `searchRegion` | 找色 |
| `node` | `packageName` `nodeClass` `nodeId` `nodeText` `textMatch` `nodeDesc` `nodeDepth` `nodeIndex` | 控件中心；字段从 `dump-ui --query` 抄 |

所有点（`move` 除外）还可写：`holdMs` 在该点按住多久（毫秒或 `[min,max]`，默认 `80`）；`offsetX` / `offsetY` 在定位结果上再偏移的像素。

## slide（拖拽）

```json
{ "id": "act_drag", "actionType": "slide",
  "start": { "type": "image", "imagePath": "images/card.png", "searchRegion": [0,1200,1080,2400] },
  "via": [ { "type": "move", "dx": 0, "dy": -300 } ],
  "end": { "type": "text", "text": "回收站", "ocrMode": "A" },
  "duration": [600, 900], "checkCount": 3, "checkIntervalMs": 800, "onFail": { "type": "next" } }
```

| 字段 | 说明 |
|------|------|
| `start` / `end` | 必填，点对象 |
| `via` | 可选，途经点数组，按顺序经过 |
| `duration` | 拖动耗时，毫秒或 `[min,max]`，默认 `800` |
| `checkCount` / `checkIntervalMs` | 找不到点时重试次数 / 间隔，默认 `1` / `500` |

## mergeSlide（合成拖拽）

在画面上找到同一目标的两个实例，把第一个拖到第二个上（合成类游戏）。`target` 只能是 `image` / `text` / `node` 点对象。另有 `duration`（默认 `800`）、`startHoldMs` / `endHoldMs`（默认 `80`）、`checkCount`、`checkIntervalMs`。
