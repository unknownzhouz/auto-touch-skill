# 表格、分享与邮件

样例：[files-mail](../examples/files-mail/)。`path`、Excel 的 `row` / `col` / 写 `value`、邮件的 `to` `subject` `content` 可写 `@{变量名}`。

## excelRead / excelWrite

| 字段 | 说明 |
|------|------|
| `path` | 必填，相对手机存储根目录，例如 `Download/data.xlsx`；不能以 `/` 开头 |
| `format` | `xls`（默认）\| `xlsx`，与文件实际格式一致 |
| `rowMode` | 读：`fixed` 固定行（默认）\| `increment` 从 `row` 起每执行一次下移一行。写：`fixed` \| `append` 追加到末尾 |
| `row` | 第几行，从 `1` 开始；负数从末尾数；也可 `"@{变量名}"`。`append` 时不写 |
| `cols[]` | 读：`{ "col": 1, "saveTo": "var_x" }`；写：`{ "col": 1, "value": "@{昵称}" }`。`col` 从 `1` 开始，也可 `"@{变量名}"` |

循环读表：`excelRead` 用 `increment` 放在分组里，读到空行后可用 `variable` 的 `judge` 判断结束。读出的 `saveTo` 必须是已声明的 `text` 或 `number`。

## shareFile（分享文件）

`path` 写法同上。调起系统分享面板，后续一般还要点选目标 App。

## email（发邮件）

| 字段 | 说明 |
|------|------|
| `from` / `smtpHost` / `smtpPort` / `ssl` | 发件邮箱与 SMTP 服务器，例如 `smtp.qq.com`、`465`、`true`。用户没写时写入 `smtpPort: 465`、`ssl: true` |
| `authCode` | SMTP 授权码（不是登录密码）。用户没给就留空，导入后在 App 里补 |
| `to` | 收件人，多个用逗号或分号隔开 |
| `subject` / `content` | 主题 / 正文，可写 `@{变量名}` |

不要把授权码写进公开 bundle，除非用户明确要求且仅本地使用。
