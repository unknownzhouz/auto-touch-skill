# Playbook：合并分组并循环

分组结构见 [ir-schema.md](../ir-schema.md)。边界见 [constraints.md](../constraints.md)。已有脚本的增量改法见 [edit-existing.md](edit-existing.md)。

用户说「把前 N 个动作合成一组，循环 M 次」时按此执行。

## 规则

1. 读取当前 `script.json` 的顶层 `items`。
2. 按顺序取出前 N 个节点（若用户点名了 id，按 id 取连续段）。
3. 新建：
   - `itemType`: `"group"`
   - `id`: 未指定则用尚未占用的 `grp_1`、`grp_2`…
   - `name`: 用户给了就用；否则 `分组1`、`分组2`…
   - `loop.count`: M
4. 这 N 个节点移入 `actions`，**保留原 id**。
5. 其余顶层节点保持相对顺序，接在新分组后面。
6. 若有 `goto.target` 指向被移动的节点，id 不变则不用改 target。
7. `validate`。

## 示例

合并前：

```json
"items": [
  { "itemType": "action", "id": "act_a", "actionType": "click", "x": 10, "y": 20 },
  { "itemType": "action", "id": "act_b", "actionType": "swipe", "startX": 1, "startY": 2, "endX": 3, "endY": 4 },
  { "itemType": "action", "id": "act_c", "actionType": "key", "keyCode": "back" }
]
```

「前 2 个合成一组循环 5 次」之后：

```json
"items": [
  {
    "itemType": "group",
    "id": "grp_1",
    "name": "分组1",
    "loop": { "count": 5 },
    "actions": [
      { "id": "act_a", "actionType": "click", "x": 10, "y": 20 },
      { "id": "act_b", "actionType": "swipe", "startX": 1, "startY": 2, "endX": 3, "endY": 4 }
    ]
  },
  { "itemType": "action", "id": "act_c", "actionType": "key", "keyCode": "back" }
]
```
