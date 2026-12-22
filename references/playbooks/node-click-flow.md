# Playbook：点击节点 / 控件

先读 [choose-locator.md](choose-locator.md)。`clickNode` 字段必须来自 dump，不能看截图猜。  
字段见 [02-vision-actions.md](../02-vision-actions.md)。边界见 [constraints.md](../constraints.md)。命令见 [tool.md](../tool.md)。

## 何时用

- 标准 App 按钮、输入框、列表项，dump 能看到 text / resource-id
- 游戏、纯 OpenGL、多数 WebView、dump 为空 → 改 `clickImage` / `clickText`

## 步骤

1. `devices`，打开目标页，`current-app` 核对包名。
2. `dump-ui --query "登录" -o ./task_bundle/.capture/nodes.json`  
   `-o` 会落盘完整树给 `validate`。对话里只使用 stdout 的匹配节点，不要 Read 整份 `nodes.json`。
3. 从 stdout 匹配结果里选**一个**节点。优先直接粘贴该节点的 `clickNodeDraft`，再补 `id` / `name` / 流字段。没有 draft 时原样抄：
   - `packageName`、`nodeClass`、`nodeDepth`（dump 的 `depth`，根为 1）
   - `nodeId`（非空且不像动态哈希时优先）
   - `nodeText` / `nodeDesc`
   - `bounds` 可转成略大的 `searchRegion`
4. 选择匹配策略：
   - 有稳定 `nodeId`：`packageName + nodeClass + nodeId`
   - 无 id：`packageName + nodeClass + nodeText`；文字是片段则 `"textMatch":"contains"`
   - 无文字的图标按钮：用 `nodeDesc`，且不要填 `nodeText`
   - 多个相同节点：设 `nodeIndex` 或 `searchRegion`
5. `checkCount` 建议 ≥ 3。默认 `clickMode: "gesture"`。
6. 同时 `capture`，确认 dump 节点和画面位置一致。
7. `validate`。缺 `nodeDepth`、缺包名/类名、或只有包名+类名，都是 **error**，必须补字段。

## 降级

| 现象 | 处理 |
|------|------|
| dump count=0 或命令失败 | 改 clickImage / clickText |
| 只有 class、没有 id/文字 | 不要生成 clickNode |
| App 更新后失效 | 重新 dump，不要复用旧 depth/id |
| 滚动列表 | 见 [scroll-list.md](scroll-list.md) |

## 示例形状

```json
{
  "itemType": "action",
  "id": "act_click_login",
  "actionType": "clickNode",
  "name": "点击登录",
  "packageName": "com.example.app",
  "nodeClass": "android.widget.Button",
  "nodeId": "com.example.app:id/login",
  "nodeText": "登录",
  "textMatch": "exact",
  "nodeDepth": 2,
  "nodeIndex": 1,
  "checkCount": 5,
  "onFail": { "type": "goto", "target": "act_fallback_ocr" }
}
```

`nodeDepth: 2` 只对应样例 dump。真实任务必须抄本次 dump。
