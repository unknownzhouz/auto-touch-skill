# 弹窗与运行前表单

本页写运行中的 `dialogTip`。打开目标应用页面后往输入框填字，走 [form-input.md](playbooks/form-input.md)。

样例：[dialog-form](../examples/dialog-form/)。变量类型见 [05-variables.md](05-variables.md)。

## dialogTip

二选一：`content` 纯文字提示（可写 `@{变量名}`），或 `tabs` 表单让用户填变量。`title` 标题，`autoCloseMs` 自动关闭毫秒（`0` 不自动关）。

```json
{ "id": "act_form", "actionType": "dialogTip", "title": "运行前设置",
  "tabs": [ { "name": "基础", "fields": [
    { "type": "input", "title": "昵称", "varId": "var_name", "showDefault": true },
    { "type": "single", "title": "城市", "varId": "var_city", "style": "dropdown",
      "options": [ { "title": "北京", "value": "北京", "selected": true }, { "title": "上海", "value": "上海" } ] },
    { "type": "multi", "title": "选项", "options": [ { "title": "同意协议", "varId": "var_agree", "value": "1" } ] },
    { "type": "text", "title": "说明文字" }, { "type": "line" } ] } ] }
```

| 字段 `type` | 说明 |
|-------------|------|
| `input` | 输入框写入 `varId`（`text` / `number`）。`showDefault` 先显示变量当前值。`singleLine` 默认 `true` |
| `single` | 单选写入 `varId` 选中项的 `value`；`style`：`tiled` 平铺（默认）\| `dropdown` 下拉。`singleLine` 默认 `true` |
| `multi` | 多选，每个选项绑自己的 `varId`，勾选写入 `value`（省略为 `1`） |
| `text` / `line` | 纯文字 / 分割线 |

只有一个页签时可省略 `name`。输入框和单选的 `varId` 必须先在顶层声明。
