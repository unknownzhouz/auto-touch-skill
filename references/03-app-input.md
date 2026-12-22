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
| `text` | 与 `textGroup` / `varId` 三选一 | 固定文案；可写 `@{变量名}` |
| `textGroup` | 与 `text` / `varId` 三选一 | 已在 `script.textGroups` 声明的 `tg_*` |
| `varId` | 与 `text` / `textGroup` 三选一 | 已声明的 `text` `number` `textArray` `numberArray`。导入后走变量输入，不再插值 |
| `arrayIndex` / `arrayIndexVar` | 数组时 | 取第几个元素。二者只写一种。省略 `arrayIndex` 按 `1` |
| `replace` | 否 | 默认覆盖；`false` 追加 |

## key

`keyCode`：`back` `home` `recents` `notifications` `quickSettings` `screenshot` `lock` `powerDialog`

## toast

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 是 | 提示文案；可写 `@{变量名}` |
| `durationMs` | 否 | 显示时长 |
| `waitFinish` | 否 | 等提示消失再继续 |

## openWeb

| 字段 | 必填 | 说明 |
|------|------|------|
| `url` | 与 `varId` 二选一 | 必须以 `http://` 或 `https://` 开头。这里不会替换 `@{变量名}` |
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
| `durationMs` | 否 | `50 ~ 30000` |
| `count` | 否 | `1 ~ 100` |
| `intervalMs` | 否 | `1 ~ 60000` |
