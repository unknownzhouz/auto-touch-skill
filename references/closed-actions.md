# 未开放动作

未出现在 `SKILL.md`「开放枚举」中的类型一律 closed。禁止写入 bundle。用已开放动作改写，或请用户稍后在 App 内编辑。

- `matchSlide` 旧版匹配拖拽，已被 `slide` 取代：起点 / 终点写 `type: image` 或 `type: text` 的点对象
- `timer` 定时任务包：不是动作，定时请用户在 App 里设置
- `remote` 远程任务包：不是动作
- `subJob` 子任务包：公开包不能引用别的任务
- `clickImageGroup` 图片组：改写成 `multiJump`，每个分支一张图
- `numberVar` 点类型：点对象只用 `fixed` `variable` `move` `image` `text` `color` `node`
- 把解析结果写入文件 / 文本组 / 剪贴板：`http.parses` / `ai.parses` 只写变量

以下旧名已有公开写法：

| 旧名 | 公开写法 |
|------|----------|
| `deepSeek` | `ai` |
| `api` | `http`（`parses` `retryCount` `raw`） |
| `global` | `key`（`count` `intervalMs`） |
| `whenExpr` / 条件公式 | `when.match: "expr"` + `when.expr` |
| `matchPoint` | 点对象 `type: image` / `text` / `color` / `node` |
