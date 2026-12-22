# 常见结构坑

边界数字以 [constraints.md](constraints.md) 为准。节点步骤见 [playbooks/node-click-flow.md](playbooks/node-click-flow.md)。

1. 不要写 `@type` 或内部类名（如 `ActionTypeClickImage`）。
2. `onSuccess` / `onFail` 必须是对象；跳转用 `{ "type":"goto", "target":"act_x" }`。
3. 顶层用 `items`，组内用 `actions`。组内不能再套 group。
4. `delayMs` 是执行前等待。固定数字、随机区间、变量 id 只能写一种。
5. 找图用小图；全屏截图放 `.capture/`。
6. 分辨率必须写入；像素坐标相对采集分辨率。
7. closed 动作禁止写入，名单见 [closed-actions.md](closed-actions.md)。
8. 分组只有 `itemType=group`。分组 id 用 `grp_*`，动作 id 用 `act_*`。
9. 合并进组或增量修改时保留原子节点 id。
10. 未知字段会被 validate 拒绝（例如 `similarity`、`imgPath`、`axisX`）。
11. `validate` 出现 error 禁止交付 zip。按报错的 `hint` / `doc` 修。
12. 多设备时必须指定 serial，且 `--serial` 放在子命令前。
13. `clickNode` 不能只写文字；`extract.mode=node` 必须有稳定 `nodeId`。字段必须来自 dump。缺 `.capture/nodes.json` 或字段对不上 dump 都是 error。
14. dump 为空不要硬写节点动作。
15. `protocolVersion` 固定 `"1.1"`，manifest 与 script 必须一致。
16. `inputText` 的 `text`、`textGroup`、`varId` 只能三选一。`clickText` / `when.text` 的 `text` 与 `varId`、`openWeb` 的 `url` 与 `varId`、`scrollRow` 的 `row` 与 `varId`、`click` 的坐标与 `varId`、`clickImage` 的 `imagePath` 与 `varId`、`searchRegion` 与 `searchRegionVar` 也都只能写一种。
17. `when` 只用 `all` / `any`。条件省略 `checkCount` 只查 1 次；图条件 `matchIndex` 不要写 `-1`。
22. OCR 路径必须显式写 `ocrMode`。`clickText` / `when.text` 写 `A` `B` `D`；只有 `extract.mode=ocr` 可写 `C`。节点文字不要写 `ocrMode`。
23. 变量默认是任务变量。用户没说全局时不要写 `scope: global`。
25. 新建变量按用途选类型。延时、循环、序号、滚动行必须建整数 `number`，不能建 `text`。点坐标建 `position`，搜索区建 `area`，模板图建 `picture`，数组和下标按用途建。
24. 字符串插值写 `@{变量名}`，不要写 `@{var_xxx}`，除非变量 `name` 就是这个 id。`openWeb.url` 和 `extract.mode=fixed` 不会替换插值。要用变量打开网页，写 `openWeb.varId`。
18. 写入前先读 [constraints.md](constraints.md)。
19. 模板必须是真实 PNG；假 png、超过 8MB 或边长超过 4096 会被拒绝。
20. `taskName` 不要写路径分隔符。
21. 找图类动作如果写了 `duration`，必须小于 100。
