# Playbook：简单签到 / 浏览

关弹窗、签到按钮都按 [choose-locator.md](choose-locator.md) 选择，不要默认估坐标。  
重复滑动的分组次数见 [group-loop.md](group-loop.md)；当前页偶尔出现一次的弹窗见 [04-structure.md](../04-structure.md)。任务跑着时随机弹出的广告、掉线提示，用 `globalMonitor`，见 [07-flow.md](../07-flow.md)。只在用到时打开。

## 典型结构

`openApp` → 关弹窗 → 签到点击 → 可选 `group` + `swipe` 循环浏览 → `key` back/home

## 步骤

1. `devices` → `info` → `init` → `packages <关键字>` 或 `current-app`，写入 `openApp.packageName`。任务从打开应用开始时，把 `launchType` 写成 `homeFirst`。
2. 打开目标页后 `capture` + `dump-ui --query "<目标文字>" -o ./task_bundle/.capture/nodes.json`。关弹窗和签到都按 choose-locator 选动作。不要把完整 nodes.json 读进对话。
3. 需要重复滑动：建 `grp_*`，内放 `swipe`。次数按 [group-loop.md](group-loop.md) 写。
4. 弹窗关不掉时：`onFail` 用 goto 跳到下一步 id，或先按 [04-structure.md](../04-structure.md) 判断弹窗文字。弹窗会在后续步骤里反复出现时，改开 `globalMonitor`。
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
