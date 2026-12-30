# 常见结构坑

校验失败时按 error 的 `hint` / `doc` 回读。本页只列高频坑。

1. 不要写 `@type` 或内部类名（如 `ActionTypeClickImage`）。
2. `onSuccess` / `onFail` 必须是对象；跳转用 `{ "type":"goto", "target":"act_x" }`。
3. 顶层用 `items`，组内用 `actions`。组内可以再套 group。
4. 分组只有 `itemType=group`。合并进组或增量修改时保留原子节点 id。
5. 未知字段会被 validate 拒绝（例如 `similarity`、`imgPath`、`axisX`）。
6. `validate` 出现 error 禁止交付 zip。
7. `clickNode` 写作时不要只写文字；`extract.mode=node` 建议带稳定 `nodeId`。字段必须来自 dump。原生编辑分别只强制类名，以及包名加类名。
8. dump 为空不要硬写节点动作。
9. 字符串插值写 `@{变量名}`，不要写 `@{var_xxx}`，除非变量 `name` 就是这个 id。
10. `openWeb.url` 和 `extract.mode=fixed` 不会替换插值。要用变量打开网页，写 `openWeb.varId`。
11. 条件省略 `checkCount` 只查 1 次。生成时要写入 `checkCount` / `checkIntervalMs`。
12. 找图类动作的公开协议不带间隔。`duration` 建议 `80`，不要用默认 100 ms 去卡导出值。
13. 用户没写匹配度、按下时长、检查次数这类 App 默认值时，要按 [constraints.md](constraints.md) 写入，不要留给导入再猜。`when.color` 默认 `0.85`，`clickColor` 默认 `0.95`。
14. 「拖到某处」不要写成两个估测坐标的 `swipe`。先按定位页分别找起点和终点，再写 `slide`。
15. 页面输入走 `inputText`；运行前让用户填变量，用 `dialogTip`。
16. 任务全程要盯随机弹窗时，开 `globalMonitor`，不要只靠开头一次 `when`。
