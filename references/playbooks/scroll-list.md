# Playbook：滚动列表

字段见 [02-vision-actions.md](../02-vision-actions.md) 的 scrollRow 节。边界见 [constraints.md](../constraints.md)。节点规则与 [node-click-flow.md](node-click-flow.md) 相同：先 dump。

## 步骤

1. 打开列表页，`dump-ui --query "<列表文字或类名>" -o ./task_bundle/.capture/nodes.json`，用 stdout 匹配结果找 `scrollable: true` 的节点。不要把完整 nodes.json 读进对话。
2. 写入 `scrollRow`：
   - 必填 `packageName` + `nodeClass` + 整数 `nodeDepth`（抄 dump 的 `depth`，不能写范围）
   - 有稳定 `nodeId` 就带上
   - `nodeIndex` 省略或写 `0`；不要写 `-1`
   - 默认 `scrollType: row`，并写目标 `row`
   - 不要写 `nodeText`
3. 滚完后再 [choose-locator.md](choose-locator.md) 点击目标项。
4. `scrollRow` 失败或 dump 无滚动控件：改 `swipe`，再重新 dump / 截图。
5. `validate` → `pack`。

```json
{
  "itemType": "action",
  "id": "act_scroll_list",
  "actionType": "scrollRow",
  "packageName": "com.example.app",
  "nodeClass": "androidx.recyclerview.widget.RecyclerView",
  "nodeId": "com.example.app:id/list",
  "nodeDepth": 2,
  "scrollType": "row",
  "row": 3,
  "direction": "down"
}
```

上面的包名、类名、depth、id 只是样例形状；真实任务必须换成**本次** dump 的值。
