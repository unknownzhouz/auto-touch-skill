# 分流、全局监听、倒计时、等通知

条件条目的 `image` `text` `color` `node` 写法与 `when.items` 相同，见 [04-structure.md](04-structure.md)。找图先 crop，找节点先 dump。

样例：[flow-watch](../examples/flow-watch/)。

## multiJump（分流跳转）

按画面分流：每个条件各带一个 `then`，命中哪个走哪个。都没命中（重试完）时整步失败，走 `onFail`。

```json
{ "id": "act_route", "actionType": "multiJump", "checkCount": 3, "checkIntervalMs": 1000,
  "items": [
    { "type": "text", "text": "登录", "ocrMode": "A", "then": { "type": "goto", "target": "act_login" } },
    { "type": "image", "imagePath": "images/home.png", "then": { "type": "next" } } ],
  "onFail": { "type": "stop" } }
```

`items[]` 另加必填 `then`：`next` `stop` `pause` `goto`。用户没写时写入 `checkCount: 1`、`checkIntervalMs: 500`。

## globalMonitor（全局监听）

开启后在后台持续检查画面，命中就执行对应流程，常用来关随机弹窗、处理掉线。当前页偶尔出现一次的弹窗，用带 `when` 的点击或 `onFail` 跳转即可，不必开监听。

```json
{ "id": "act_watch", "actionType": "globalMonitor", "mode": "start", "checkIntervalMs": 1500,
  "monitors": [
    { "name": "关广告", "match": "any",
      "items": [ { "type": "image", "imagePath": "images/ad_close.png", "searchRegion": [0,0,1080,600] } ],
      "then": { "type": "goto", "target": "act_close_ad" } } ] }
```

| 字段 | 说明 |
|------|------|
| `mode` | `start` 开始（默认）\| `stop` 结束监听。`stop` 只写这一项 |
| `sync` | `false` 并行判断：后台按间隔检查，不挡后续步骤（默认）；`true` 每执行一步前先检查一遍 |
| `checkIntervalMs` | 并行判断的检查间隔，默认 `1500` |
| `monitors[]` | `name`、`enabled`（默认 `true`）、`match` + `items` + 可选 `expr`（同 `when`）、必填 `then` |
| `then.type` | `next` `stop` `pause` `goto`，另可 `stopMonitor`（结束监听后继续） |

一个任务同时只有一个监听生效，后开启的会替换先前的。不再需要时放一个 `mode: "stop"` 的步骤。

## countdown（倒计时）

到点后执行 `then`，计时期间后续步骤照常运行。

| 字段 | 说明 |
|------|------|
| `durationMs` / `varId` | 二选一：固定毫秒，或 `time` 变量（倒数到那个时刻） |
| `then` | `pause`（默认）\| `stop` \| `goto` |
| `showUi` | 悬浮窗上显示倒计时，默认 `true` |

## listenNotify（等通知）

等系统通知栏出现指定文字，超时失败。需要 App 有通知读取权限。

| 字段 | 说明 |
|------|------|
| `text` / `varId` | 二选一；多个关键词用 `@@` 隔开，命中任一即可。`varId` 为 `text` / `number` |
| `source` | `text`（默认）\| `clipboard`（拿剪贴板内容去匹配，此时不写 `text` / `varId`） |
| `matchMode` | `contains`（默认）\| `exact` |
| `timeoutSec` | 最长等待秒数，默认 `180` |
| `clickNotify` | 命中后点开该通知，默认 `false` |
