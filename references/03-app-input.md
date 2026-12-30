# 应用、输入与设备

包名用 `tool.py packages` 或 `tool.py current-app`。

## openApp / closeApp

| 字段 | 必填 | 说明 |
|------|------|------|
| `packageName` | 是 | 如 `com.example.app` |
| `appName` | 否 | 显示用 |

## inputText

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 与 `textGroup` / `varId` 三选一 | 固定文案；可写 `@{变量名}` |
| `textGroup` | 与 `text` / `varId` 三选一 | 已在 `script.textGroups` 声明的 `tg_*` |
| `varId` | 与 `text` / `textGroup` 三选一 | 已声明的 `text` `number` `textArray` `numberArray`。导入后走变量输入，不再插值 |
| `arrayIndex` / `arrayIndexVar` | 数组时 | 取第几个元素。二者只写一种。省略 `arrayIndex` 按 `1` |
| `replace` | 否 | 用户没写时写入 `true` 覆盖；`false` 追加 |

## key

`keyCode`：`back` `home` `recents` `notifications` `quickSettings` `screenshot` `lock` `powerDialog`

| 字段 | 必填 | 说明 |
|------|------|------|
| `count` | 否 | 连按次数，整数 `≥ 1`，或 `@{变量名}`。省略按 1 次 |
| `intervalMs` | 否 | 每次之间的间隔毫秒，`≥ 0` |

## toast

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 是 | 提示文案；可写 `@{变量名}` |
| `durationMs` | 否 | 显示时长。不写则走系统短/长提示 |
| `waitFinish` | 否 | 等提示消失再继续。用户没写时写入 `false` |

## openWeb

| 字段 | 必填 | 说明 |
|------|------|------|
| `url` | 与 `varId` 二选一 | 不能为空。这里不会替换 `@{变量名}` |
| `varId` | 与 `url` 二选一 | 已声明的 `text` 或数组变量。数组时再写 `arrayIndex` 或 `arrayIndexVar`。导入后按变量打开网页 |

## openWeMiniApp

| 字段 | 必填 | 说明 |
|------|------|------|
| `appId` | 是 | 小程序 appId |
| `appName` | 否 | 显示用 |

## volume

| 字段 | 必填 | 说明 |
|------|------|------|
| `mode` | 是 | `mute` \| `set` |
| `percent` | `mode=set` 时必填 | `0`~`100` |

## vibrate

| 字段 | 必填 | 说明 |
|------|------|------|
| `durationMs` | 否 | 用户没写时写入 App 默认 `1000`；运行时会夹到设备常用范围 |
| `count` | 否 | 用户没写时写入 `1` |
| `intervalMs` | 否 | 用户没写时写入 `100` |

## playSound

| 字段 | 说明 |
|------|------|
| `source` | `preset` 预设提示音（默认）\| `url` 网络音频 \| `tts` 朗读文字 |
| `sound` | `preset` 时 `1~5` |
| `url` / `text` | `url` / `tts` 时必填，可写 `@{变量名}` |
| `count` / `intervalMs` | 播放次数（默认 `1`）/ 每次间隔（默认 `500`） |
| `waitFinish` | 播完再进下一步，默认 `true` |
