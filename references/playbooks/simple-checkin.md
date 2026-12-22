# Playbook：简单签到 / 浏览

点哪里之前先走 [choose-locator.md](choose-locator.md)。关弹窗、签到按钮都按定位页选择，不要默认估坐标。  
触控见 [01-touch-actions.md](../01-touch-actions.md)，识别见 [02-vision-actions.md](../02-vision-actions.md)，输入见 [03-app-input.md](../03-app-input.md)。边界见 [constraints.md](../constraints.md)。

## 典型结构

`openApp` → 关弹窗 → 签到点击 → 可选 `group` + `swipe` 循环浏览 → `key` back/home

## 步骤

1. `devices` → `info` → `init` → `packages <关键字>` 或 `current-app`，写入 `openApp.packageName`。
2. 打开目标页后 `capture` + `dump-ui --query "<目标文字>" -o ./task_bundle/.capture/nodes.json`。关弹窗和签到都按 choose-locator 选动作。不要把完整 nodes.json 读进对话。
3. 需要重复滑动：建 `grp_*`，`loop.count` = N，内放 `swipe`。详见 [group-loop.md](group-loop.md)。
4. 弹窗关不掉时：`onFail` 用 goto 跳到下一步 id，或先 [when-flow.md](when-flow.md) 判断弹窗文字。
5. 找图 / 找字 / 节点建议 `checkCount` ≥ 3。
6. `validate` → `pack`；复查：登录态、权限弹窗、验证码。

## 最小 items 骨架

```json
"items": [
  { "itemType": "action", "id": "act_open", "actionType": "openApp", "packageName": "com.example.app", "delayMs": 1500 },
  { "itemType": "action", "id": "act_close_popup", "actionType": "clickText", "text": "关闭", "source": "ocr", "ocrMode": "A", "onFail": { "type": "goto", "target": "act_sign" } },
  { "itemType": "action", "id": "act_sign", "actionType": "clickImage", "imagePath": "images/act_sign.png", "threshold": 0.85, "checkCount": 5 },
  {
    "itemType": "group",
    "id": "grp_feed",
    "name": "分组1",
    "loop": { "count": 5 },
    "actions": [
      { "id": "act_swipe", "actionType": "swipe", "startX": 540, "startY": 1600, "endX": 540, "endY": 600, "duration": 400, "delayMs": 800 }
    ]
  }
]
```

骨架里的包名、文字、坐标、模板路径必须换成采集结果。
