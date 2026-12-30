# Playbook：选择定位方式

用户说「点某个按钮 / 登录 / 签到 / 这一项」，或要把某个目标拖到另一处时，先走本页，再写具体 `actionType`。  
字段缺了再打开选中动作的分册。

## 步骤

1. 打开目标页。`tool.py current-app` 核对前台包名；需要时再 `packages`。
2. `tool.py capture -o ./task_bundle/.capture/screen.png`，确认截图像素与 `info` 的 resolution 一致。
3. `tool.py dump-ui --query "<目标文字或 id>" -o ./task_bundle/.capture/nodes.json`。
4. 按下面顺序选**第一种能用的**方式，定位一个目标：

| 顺序 | 条件 | 点击动作 | 拖拽点 `type` | 字段从哪来 |
|------|------|----------|---------------|------------|
| 1 | dump 有稳定节点，且有 `nodeId` 或文字/描述 | `clickNode` | `node` | dump 的 `clickNodeDraft`，或把 `depth` 写成 `nodeDepth` |
| 2 | 目标是可见文字，dump 空或节点不稳 | `clickText` | `text` | 用户文案或截图上的字；游戏/WebView 用 `source: ocr`，并建议写 `ocrMode` |
| 3 | 目标是稳定小图标 | `clickImage` | `image` | [crop-click-image.md](crop-click-image.md)：crop 返回的 `imagePath` + `searchRegion` |
| 4 | 图标会缩放或轻微变形 | `clickFeature` | `image` | 同样先 crop；字段同 `clickImage`，见 [02-vision-actions.md](../02-vision-actions.md) |
| 5 | 目标是单色块/状态色 | `clickColor` | `color` | `tool.py color` 的 `#RRGGBB` |
| 6 | 以上都不可用，且用户接受坐标 | `click` | `fixed` | 截图上的像素，必须落在 resolution 内 |

5. 只是点击：写上表的点击动作。要把 A 拖到 B：分别定位起点和终点，写成 `slide` 的点对象，见 [06-slide.md](../06-slide.md)。两个固定坐标之间滑动，用 `swipe`。同一目标出现两份、要把一份拖到另一份上，用 `mergeSlide`。
6. 字段缺了再打开对应分册：`click` / `swipe` 看 [01-touch-actions.md](../01-touch-actions.md)，识别和节点看 [02-vision-actions.md](../02-vision-actions.md)，拖拽看 [06-slide.md](../06-slide.md)。
7. `validate` → `pack`。

## 降级

| 现象 | 改用 |
|------|------|
| dump `count=0`，或游戏 / 多数 WebView | `clickText` / `clickImage`，拖拽则用 `text` / `image` 点 |
| 节点只有 class，没有 id/文字/描述 | 不要写 `clickNode`，也不要写 `type: node` |
| 找图怕换肤 | 能 dump 就回到节点；否则提示用户复查 |
| 图标大小会变 | `clickFeature`，或拖拽点 `type: image` |
| 列表项在屏外 | 先 [scroll-list.md](scroll-list.md)，再回到本页 |

## 不要做

- 不要凭截图猜 `packageName` / `nodeClass` / `nodeDepth`。
- 不要在 dump 可用时直接估坐标。
- 不要用 closed 类型凑合。
- 不要把「拖到某处」写成两个固定坐标的 `swipe`，除非用户明确只要坐标滑动。
