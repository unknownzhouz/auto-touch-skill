# Playbook：合并分组并循环

用户说「把前 N 个动作合成一组，循环 M 次」时按此执行。循环次数有三种写法，只选一种。

## 规则

1. 读取当前 `script.json` 的顶层 `items`。
2. 按顺序取出前 N 个节点（若用户点名了 id，按 id 取连续段）。
3. 新建：
   - `itemType`: `"group"`
   - `id`: 未指定则用尚未占用的 `grp_1`、`grp_2`…
   - `name`: 用户给了就用；否则 `分组1`、`分组2`…
   - `loop`: 按用户说的次数类型写，见下一节
4. 这 N 个节点移入 `actions`，**保留原 id**。
5. 其余顶层节点保持相对顺序，接在新分组后面。
6. 若有 `goto.target` 指向被移动的节点，id 不变则不用改 target。
7. `validate`。

## 循环次数

`loop` 只能写下面一种。固定次数 `>= 1`，随机 `min >= 0` 且 `min < max`。不要把 `count`、`min`/`max`、`varId` 写在同一个对象里。

| 用户说法 | 写法 | 说明 |
|----------|------|------|
| 循环 5 次、固定跑 3 遍 | `{ "count": 5 }` | 固定次数 |
| 随机循环 2 到 5 次 | `{ "min": 2, "max": 5 }` | `min`、`max` 都要写，且 `min < max` |
| 按变量决定次数 | `{ "varId": "var_times" }` | 必须是本包声明的整数 `number` 变量 id |

变量次数按 **id** 关联，写成 `var_*`。不要写变量名，不要写 `@{次数}`。新建次数变量时：

```json
{ "id": "var_times", "name": "次数", "type": "number", "value": 2 }
```

`type` 必须是 `number`，`value` 必须是整数。不要建成 `text`。用户没给初始次数时，先问一句，或按任务需要写入明确整数。

动作自己也可以写 `loop`，规则相同。分组循环控制整组重复；组内动作的 `loop` 只重复该动作。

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

随机 2 到 5 次：

```json
"loop": { "min": 2, "max": 5 }
```

按变量 `var_times` 循环：

```json
"variables": [
  { "id": "var_times", "name": "次数", "type": "number", "value": 2 }
],
"loop": { "varId": "var_times" }
```
