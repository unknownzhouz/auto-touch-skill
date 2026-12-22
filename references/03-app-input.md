# 应用、输入与设备

公共字段见 [ir-schema.md](ir-schema.md)。边界见 [constraints.md](constraints.md)。  
包名用 `tool.py packages` 或 `tool.py current-app`。输入前如何点中输入框见 [playbooks/form-input.md](playbooks/form-input.md)。

## openApp / closeApp

| 字段 | 必填 | 说明 |
|------|------|------|
| `packageName` | 是 | 如 `com.example.app` |
| `appName` | 否 | 显示用 |

## inputText

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 与 `textGroup` 二选一 | 固定文案 |
| `textGroup` | 与 `text` 二选一 | 已在 `script.textGroups` 声明的 `tg_*` |
| `replace` | 否 | 默认覆盖；`false` 追加 |

## key

`keyCode`：`back` `home` `recents` `notifications` `quickSettings` `screenshot` `lock` `powerDialog`（`powerLong` 为兼容别名）

## toast

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 是 | 提示文案 |
| `durationMs` | 否 | 显示时长 |
| `waitFinish` | 否 | 等提示消失再继续 |

## openWeb

| 字段 | 必填 | 说明 |
|------|------|------|
| `url` | 是 | 必须以 `http://` 或 `https://` 开头 |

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
| `durationMs` | 否 | `50 ~ 30000` |
| `count` | 否 | `1 ~ 100` |
| `intervalMs` | 否 | `1 ~ 60000` |
