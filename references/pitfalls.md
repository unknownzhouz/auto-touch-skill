# 常见结构坑

校验失败时按 error 的 `hint` / `doc` 回读。本页只列高频坑。

1. 不要写 `@type` 或内部类名（如 `ActionTypeClickImage`）。
2. `onSuccess` / `onFail` 必须是对象；跳转用 `{ "type":"goto", "target":"act_x" }`。
3. 顶层用 `items`，组内用 `actions`。组内不能再套 group。
4. 分组只有 `itemType=group`。合并进组或增量修改时保留原子节点 id。
5. 未知字段会被 validate 拒绝（例如 `similarity`、`imgPath`、`axisX`）。
6. `validate` 出现 error 禁止交付 zip。
7. `clickNode` 不能只写文字；`extract.mode=node` 必须有稳定 `nodeId`。字段必须来自 dump。
8. dump 为空不要硬写节点动作。
9. 字符串插值写 `@{变量名}`，不要写 `@{var_xxx}`，除非变量 `name` 就是这个 id。
10. `openWeb.url` 和 `extract.mode=fixed` 不会替换插值。要用变量打开网页，写 `openWeb.varId`。
11. 图条件 `matchIndex` 不要写 `-1`。条件省略 `checkCount` 只查 1 次。
12. 找图类动作如果写了 `duration`，必须小于 100。
