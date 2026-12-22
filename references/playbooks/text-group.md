# Playbook：文本组批量话术

字段见 [05-data-file.md](../05-data-file.md)。边界见 [constraints.md](../constraints.md)。协议必须 `"1.1"`。聚焦输入框见 [form-input.md](form-input.md)。

1. 把用户给的多条文案写成 `./task_bundle/files/reply_texts.txt`，UTF-8，一行一条。
2. 在 `script.json` 顶层声明：

```json
"textGroups": [
  { "id": "tg_reply", "name": "回复", "file": "files/reply_texts.txt" }
]
```

3. 输入动作：

```json
{ "id": "act_type", "actionType": "inputText", "textGroup": "tg_reply", "replace": true }
```

4. 需要循环取下一条时，把输入放进 `group` 并设 `loop.count`。见 [group-loop.md](group-loop.md)。
5. `validate` → `pack`。
