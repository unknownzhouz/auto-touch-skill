# Playbook：选择点击定位方式

用户说「点某个按钮 / 登录 / 签到 / 这一项」时，先走本页，再写具体 `actionType`。  
公共字段见 [ir-schema.md](../ir-schema.md)。边界见 [constraints.md](../constraints.md)。命令见 [tool.md](../tool.md)。

## 步骤

1. 打开目标页。`tool.py current-app` 核对前台包名；需要时再 `packages`。
2. `tool.py capture -o ./task_bundle/.capture/screen.png`，确认截图像素与 `info` 的 resolution 一致。
3. `tool.py dump-ui --query "<目标文字或 id>" -o ./task_bundle/.capture/nodes.json`。
4. 按下面顺序选**第一种能用的**方式：

| 顺序 | 条件 | 动作 | 字段从哪来 |
|------|------|------|------------|
| 1 | dump 有稳定节点，且有 `nodeId` 或文字/描述 | `clickNode` | dump 的 `clickNodeDraft`，或把 `depth` 写成 `nodeDepth` |
| 2 | 目标是可见文字，dump 空或节点不稳 | `clickText` | 用户文案或截图上的字；游戏/WebView 用 `source: ocr`，并必须写 `ocrMode` |
| 3 | 目标是稳定小图标 | `clickImage` | [crop-click-image.md](crop-click-image.md)：crop 返回的 `imagePath` + `searchRegion` |
| 4 | 目标是单色块/状态色 | `clickColor` | `tool.py color` 的 `#RRGGBB` |
| 5 | 以上都不可用，且用户接受坐标 | `click` | 截图上的像素，必须落在 resolution 内 |

5. 读对应分册节：[02-vision-actions.md](../02-vision-actions.md) 或 [01-touch-actions.md](../01-touch-actions.md)。
6. `validate` → `pack`。

## 降级

| 现象 | 改用 |
|------|------|
| dump `count=0`，或游戏 / 多数 WebView | `clickText` 或 `clickImage` |
| 节点只有 class，没有 id/文字/描述 | 不要写 `clickNode` |
| 找图怕换肤 | 能 dump 就回到 `clickNode`；否则提示用户复查 |
| 列表项在屏外 | 先 [scroll-list.md](scroll-list.md)，再回到本页 |

## 不要做

- 不要凭截图猜 `packageName` / `nodeClass` / `nodeDepth`。
- 不要在 dump 可用时直接估坐标。
- 不要使用 [closed-actions.md](../closed-actions.md) 里的类型凑合。
