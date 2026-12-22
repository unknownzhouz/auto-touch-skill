# Playbook：截区域做点击图片模板

定位选择见 [choose-locator.md](choose-locator.md)。字段见 [02-vision-actions.md](../02-vision-actions.md) 的 clickImage 节。边界见 [constraints.md](../constraints.md)。命令见 [tool.md](../tool.md)。

## 目标

用户指定屏幕某一范围 → 裁剪为匹配模板 → 生成含 `clickImage` 的 `task_bundle`。

## 步骤

1. `tool.py devices`，必要时在子命令前加 `--serial`。
2. `tool.py info`，再 `init`（已有 bundle 则跳过）。
3. `tool.py capture -o ./task_bundle/.capture/screen.png`，确认截图像素等于 resolution。
4. 向用户确认矩形，或根据截图给出建议框。
5. `tool.py crop -i ./task_bundle/.capture/screen.png -o ./task_bundle/images/act_<slug>.png --left --top --right --bottom`  
   框要贴图标，留白少。把返回的 `imagePath` 和 `searchRegion` 写入动作。
6. 在 `script.json` 增加或修改动作：

```json
{
  "itemType": "action",
  "id": "act_target",
  "actionType": "clickImage",
  "name": "点击目标",
  "imagePath": "images/act_target.png",
  "searchRegion": [200, 800, 360, 920],
  "threshold": 0.85,
  "checkCount": 5,
  "checkIntervalMs": 400,
  "delayMs": 800,
  "onSuccess": { "type": "next" },
  "onFail": { "type": "stop" }
}
```

`searchRegion` 用 crop 返回值，或略放大。页面可能晚出现时加大 `checkCount`。

7. `tool.py validate` → `pack`。
8. 提示用户：换肤/夜间模式可能导致找图失败，需人工复查。

## 不要做

- 不要把整屏存进 `images/` 当模板。
- 不要在 dump 已有稳定节点时坚持只用找图；先走定位选择。
- 不要使用 [closed-actions.md](../closed-actions.md) 里的 `clickFeature` 凑合。颜色目标改用已开放的 `clickColor`。
