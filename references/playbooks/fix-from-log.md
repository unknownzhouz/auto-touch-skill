# Playbook：按失败现象改脚本

改已有 `script.json`，保留原 id。先补现场，再改字段。点控件时再走 [choose-locator.md](choose-locator.md)。

## 先收集现场

请用户提供失败步骤 id、现象、当时截图或日志。然后尽量自己补：

1. `info`：resolution / 方向是否已变
2. `current-app`：是否还在目标 App
3. `capture` 到 `.capture/screen.png`
4. 涉及节点或列表时重新 `dump-ui --query "<目标>" -o ./task_bundle/.capture/nodes.json`，只根据 stdout 匹配节点改字段
5. 对照当前 `script.json` 的对应 id

没有现场时，只改用户明确指出的字段，不要整份重写。

## 对照改法

| 现象 | 优先改法 |
|------|----------|
| 找图失败 | 重裁模板、放宽 `searchRegion`、略降 `threshold`、加大 `checkCount` |
| 找字失败 | 改 `matchMode`、换 `source`（ocr↔node）、换 `ocrMode`、加大重试 |
| 找不到节点 | 重新 dump；补 `nodeId` / `nodeDepth`；或按定位页降级 |
| 点了没反应 | `clickMode` 在 `gesture` / `node` 间切换；或改定位方式 |
| 坐标偏移 | 核对 `resolution` 是否仍是采集分辨率；方向变化则重采 |
| 条件拦住 | 检查 `when`，必要时 `invert` 或删掉过严条件 |
| 拖拽找不到起点或终点 | 按 [choose-locator.md](choose-locator.md) 重采；核对点对象 `type` 和 `searchRegion` |
| 随机弹窗打断后续步骤 | 开 `globalMonitor`，不要只在开头关一次 |
| 等通知超时 | 加大 `timeoutSec`，核对通知文字，并确认 App 有通知读取权限 |
| 变量未声明 | 在顶层 `variables` 补 `var_*` |
| validate 失败 | 按报错的 `hint` 和 `doc` 改，不要猜 |

改完 `validate` → `pack`。
